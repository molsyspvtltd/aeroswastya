"""
Questionnaire Chat Model
Stores AI-powered health screening conversations
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class QuestionnaireChat(Base):
    """
    AI-powered health screening questionnaire sessions.

    Workflow:
    1. Traveler starts self-assessment chat
    2. AI asks questions one-by-one
    3. Real-time extraction of medical data during conversation
    4. Risk score updated live
    5. Final summary provided to traveler
    6. Agent can view chat history + extracted data

    Benefits:
    - Pre-screens travelers before checkpoint
    - Saves agent time (high-risk only)
    - Conversational, less intimidating
    - Real-time risk assessment
    """
    __tablename__ = "questionnaire_chats"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Session Management
    chat_id = Column(String(255), unique=True, nullable=False, index=True)
    status = Column(
        String(50),
        default="active",
        nullable=False,
        index=True
    )  # active, completed, abandoned
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True))
    last_activity_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Conversation History
    messages = Column(JSON, nullable=False, default=list)
    # Format: [{"role": "user/assistant", "content": "...", "timestamp": "...", "message_index": 1}, ...]

    # Real-time Extracted Data (updated after each message)
    extracted_data = Column(JSON)  # Matches medical extraction schema
    extraction_history = Column(JSON, default=list)  # Track how data evolved during conversation

    # Risk Assessment (calculated in real-time)
    current_risk_score = Column(Integer)  # 0-100 (from rule engine)
    current_risk_level = Column(String(20))  # LOW/MODERATE/HIGH/CRITICAL
    risk_history = Column(JSON, default=list)  # Track how risk changed during chat
    # Format: [{"message_index": 3, "risk_score": 25, "risk_level": "LOW", "timestamp": "..."}, ...]

    # Completion Metadata
    total_messages = Column(Integer, default=0)
    questions_asked = Column(Integer, default=0)
    questions_answered = Column(Integer, default=0)
    completion_percentage = Column(Integer, default=0)  # 0-100

    # AI Model Info
    llm_model_used = Column(String(100))
    total_tokens_used = Column(Integer, default=0)

    # Follow-up Actions
    flagged_for_review = Column(Boolean, default=False)  # If high-risk detected
    agent_notified = Column(Boolean, default=False)
    reviewed_by_agent_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))

    # Relationships
    traveler = relationship("User", foreign_keys=[traveler_id], back_populates="questionnaire_chats")
    reviewing_agent = relationship("User", foreign_keys=[reviewed_by_agent_id])

    def __repr__(self):
        return f"<QuestionnaireChat(id={self.id}, traveler_id={self.traveler_id}, status={self.status}, risk={self.current_risk_level})>"
