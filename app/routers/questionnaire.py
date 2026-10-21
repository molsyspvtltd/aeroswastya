"""
AI Questionnaire API Router
Endpoints for conversational health screening
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import uuid
import logging

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.db_models import User, UserRole
from app.models.questionnaire_chat import QuestionnaireChat
from app.schemas.medical import (
    QuestionnaireStartResponse,
    QuestionnaireMessageRequest,
    QuestionnaireMessageResponse,
    QuestionnaireChatResponse
)
from app.ml.llm_client import chat_questionnaire, extract_questionnaire_data
from app.ml.risk_engine import calculate_risk
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/questionnaire", tags=["AI Questionnaire"])


@router.post("/start", response_model=QuestionnaireStartResponse)
async def start_questionnaire(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Start new AI health screening questionnaire.

    **Use case:**
    - Traveler opens "Self-Assessment" tab in mobile app
    - AI greets traveler and asks first question
    - Chat session created

    **Permissions:** TRAVELER only
    """
    # Authorization: Only travelers can start questionnaire
    if current_user.role != UserRole.TRAVELER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only travelers can use the questionnaire"
        )

    # Check if traveler has an active questionnaire
    result = await db.execute(
        select(QuestionnaireChat)
        .where(QuestionnaireChat.traveler_id == current_user.id)
        .where(QuestionnaireChat.status == "active")
        .order_by(QuestionnaireChat.started_at.desc())
        .limit(1)
    )
    existing = result.scalar_one_or_none()

    if existing:
        # Return existing active chat
        return {
            "chat_id": existing.chat_id,
            "message": "You have an active health screening in progress. Continuing...",
            "status": "active"
        }

    # Create new chat session
    chat_id = str(uuid.uuid4())

    # Get first AI message
    ai_response = chat_questionnaire(
        messages=[{"role": "user", "content": "Start the health screening questionnaire."}],
        model=settings.DEFAULT_LLM_MODEL
    )

    # Extract initial data (likely all null)
    extracted_data = extract_questionnaire_data(ai_response)

    # Clean AI response (remove JSON block for display)
    display_message = ai_response
    if "```json" in display_message:
        parts = display_message.split("```json")
        display_message = parts[0].strip()
        if "```" in parts[1]:
            after_json = parts[1].split("```", 1)[1]
            display_message = (display_message + "\n\n" + after_json).strip()

    # Create chat record
    chat = QuestionnaireChat(
        traveler_id=current_user.id,
        chat_id=chat_id,
        status="active",
        messages=[
            {"role": "assistant", "content": ai_response, "timestamp": datetime.utcnow().isoformat(), "message_index": 1}
        ],
        extracted_data=extracted_data,
        total_messages=1,
        questions_asked=1,
        llm_model_used=settings.DEFAULT_LLM_MODEL
    )

    db.add(chat)
    await db.commit()

    logger.info(f"Questionnaire started: {chat_id} for traveler {current_user.id}")

    return {
        "chat_id": chat_id,
        "message": display_message,
        "status": "active"
    }


@router.post("/message", response_model=QuestionnaireMessageResponse)
async def send_message(
    request: QuestionnaireMessageRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send message in questionnaire chat.

    **Workflow:**
    1. Traveler types answer
    2. AI processes and asks next question
    3. Real-time extraction of medical data
    4. Risk score updated live
    5. When complete, AI says [QUESTIONNAIRE_COMPLETE]

    **Permissions:** TRAVELER only (owner of chat)
    """
    # Get chat session
    result = await db.execute(
        select(QuestionnaireChat).where(QuestionnaireChat.chat_id == request.chat_id)
    )
    chat = result.scalar_one_or_none()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    # Authorization: Only chat owner
    if chat.traveler_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own chats"
        )

    if chat.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Chat is {chat.status}, cannot send messages"
        )

    # Add user message to history
    message_index = len(chat.messages) + 1
    chat.messages.append({
        "role": "user",
        "content": request.message,
        "timestamp": datetime.utcnow().isoformat(),
        "message_index": message_index
    })
    chat.total_messages += 1
    chat.questions_answered += 1

    # Build conversation history for AI
    messages = []
    for msg in chat.messages:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    # Get AI response
    ai_response = chat_questionnaire(messages, model=chat.llm_model_used)

    # Check if questionnaire complete
    is_complete = "[QUESTIONNAIRE_COMPLETE]" in ai_response

    # Extract medical data
    extracted_data = extract_questionnaire_data(ai_response)

    # Update extracted data (merge with existing)
    if extracted_data:
        if not chat.extracted_data:
            chat.extracted_data = extracted_data
        else:
            # Merge new data with existing (overwrite non-null values)
            for key, value in extracted_data.items():
                if isinstance(value, dict):
                    if key not in chat.extracted_data:
                        chat.extracted_data[key] = {}
                    for subkey, subvalue in value.items():
                        if subvalue is not None:
                            chat.extracted_data[key][subkey] = subvalue
                elif value is not None:
                    chat.extracted_data[key] = value

        # Calculate risk score
        risk_data = calculate_risk(chat.extracted_data)
        chat.current_risk_score = risk_data['risk_score']
        chat.current_risk_level = risk_data['risk_level']

        # Track risk history
        if not chat.risk_history:
            chat.risk_history = []
        chat.risk_history.append({
            "message_index": message_index + 1,
            "risk_score": risk_data['risk_score'],
            "risk_level": risk_data['risk_level'],
            "timestamp": datetime.utcnow().isoformat()
        })

        # Flag high-risk cases
        if risk_data['risk_level'] in ["HIGH", "CRITICAL"]:
            chat.flagged_for_review = True

    # Clean AI response for display
    display_message = ai_response
    if "```json" in display_message:
        parts = display_message.split("```json")
        display_message = parts[0].strip()
        if "```" in parts[1]:
            after_json = parts[1].split("```", 1)[1]
            display_message = (display_message + "\n\n" + after_json).strip()

    # Remove [QUESTIONNAIRE_COMPLETE] marker
    display_message = display_message.replace("[QUESTIONNAIRE_COMPLETE]", "").strip()

    # Add AI response to history
    chat.messages.append({
        "role": "assistant",
        "content": ai_response,
        "timestamp": datetime.utcnow().isoformat(),
        "message_index": message_index + 1
    })
    chat.total_messages += 1
    chat.questions_asked += 1

    # Update completion status
    if is_complete:
        chat.status = "completed"
        chat.completed_at = datetime.utcnow()
        chat.completion_percentage = 100
        logger.info(f"Questionnaire completed: {chat.chat_id} for traveler {current_user.id}, Risk: {chat.current_risk_level}")
    else:
        # Estimate completion (rough heuristic: ~8-10 questions)
        chat.completion_percentage = min(int((chat.questions_answered / 10) * 100), 95)

    # Update last activity
    chat.last_activity_at = datetime.utcnow()

    await db.commit()

    return {
        "chat_id": chat.chat_id,
        "ai_response": display_message,
        "is_complete": is_complete,
        "extracted_data": chat.extracted_data,
        "current_risk_score": chat.current_risk_score,
        "current_risk_level": chat.current_risk_level
    }


@router.get("/{chat_id}", response_model=QuestionnaireChatResponse)
async def get_questionnaire_chat(
    chat_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get full questionnaire chat history.

    **Permissions:**
    - Traveler: Own chats only
    - Agent: Can view any chat (for review)
    """
    result = await db.execute(
        select(QuestionnaireChat).where(QuestionnaireChat.chat_id == chat_id)
    )
    chat = result.scalar_one_or_none()

    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )

    # Authorization
    if current_user.role == UserRole.TRAVELER and current_user.id != chat.traveler_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own chats"
        )

    return chat
