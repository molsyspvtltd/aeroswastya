"""
LLM Client for Medical Extraction and AI Questionnaire
Uses Lightning AI API (Gemini Flash Lite model)
Adapted from Molsys Summarizer for AeroHealth Sentinel
"""
import os
import json
import requests
from typing import List, Dict, Optional
from app.core.config import settings


# Default model: Gemini Flash Lite (fast, cheap, good quality)
DEFAULT_MODEL = "google/gemini-2.5-flash-lite-preview-06-17"


# ========== PROMPTS ==========

MEDICAL_EXTRACTION_PROMPT = """You are a medical data extraction system for AeroHealth Sentinel aviation screening.

Extract ALL medical information from the provided document text. Return ONLY valid JSON.

Required JSON Schema:
{
  "patient_name": null,
  "age": null,
  "gender": null,
  "travel_and_exposure": {
    "high_risk_transit_21_days": null,
    "contact_with_sick_individuals": null,
    "attended_healthcare_facility_abroad": null
  },
  "real_time_iot_vitals": {
    "heart_rate_bpm": null,
    "spo2_percentage": null,
    "respiratory_rate_bpm": null,
    "temperature_celsius": null,
    "systolic_bp": null,
    "diastolic_bp": null
  },
  "active_symptoms": {
    "fever": null,
    "cough": null,
    "breathing_difficulty": null,
    "nausea": null,
    "vomiting": null,
    "diarrhea": null,
    "muscle_pain": null,
    "fatigue": null,
    "unexplained_bleeding_or_bruising": null
  },
  "critical_lab_markers": {
    "platelet_count": null,
    "wbc_count": null,
    "crp_inflammation": null,
    "ast_alt_liver_enzymes": null,
    "creatinine_kidney": null
  },
  "underlying_vulnerabilities": {
    "diabetes_uncontrolled": null,
    "hypertension": null,
    "heart_disease": null,
    "immunosuppressed": null,
    "respiratory_disease": null
  }
}

STRICT RULES:
1. Extract ONLY information explicitly present in the document.
2. Do NOT infer or fabricate any data. Use `null` if the data is not found.
3. Convert text evidence of symptoms to true/false booleans.
4. Hunt aggressively for lab markers (Platelets, WBC, CRP, etc.) in tables/results.
5. Return ONLY the JSON object, wrapped in ```json codeblock.
6. If temperature is in Fahrenheit, convert to Celsius.
"""

CLINICAL_SUMMARY_PROMPT = """You are generating a clinical summary for airport health staff.

Format:
# Clinical Summary

## Patient Information
[Demographics]

## Current Conditions
[Diagnosed conditions]

## Important Findings
[Key medical findings]

## Abnormal Lab Results
[All abnormal values with units]

## Risk Factors
[Identified risk factors]

## Recommendations
[Actions required]

RULES:
- Keep clinically accurate
- Do NOT fabricate information
- Preserve all numerical values exactly
- Flag urgent issues clearly
- Be concise but thorough
"""

AIRPORT_SUMMARY_PROMPT = """You are generating a brief Airport Screening Summary for agents.

Format:
# Airport Screening Summary

**Risk Level:** [LOW/MODERATE/HIGH/CRITICAL]

**Key Findings:**
- [Finding 1]
- [Finding 2]

**Symptoms:**
- [Symptom 1]

**Action Required:**
[What agent should do - clear recommendation]

**Travel Status:**
[Cleared/Advisory/Restricted/Not Cleared]

RULES:
- Maximum 150 words
- Be direct and actionable
- Use risk level from provided data
- Focus on travel-relevant findings only
"""

QUESTIONNAIRE_SYSTEM_PROMPT = """You are AeroHealth AI, an airport health screening assistant.

Your job is to conduct a health screening questionnaire with the traveler through a friendly conversation.

You must ask about these topics ONE AT A TIME:
1. Recent travel history (last 21 days, especially high-risk regions)
2. Contact with sick individuals
3. Current symptoms: fever, cough, breathing difficulty, nausea, vomiting, diarrhea, muscle pain, fatigue
4. Recent medical reports or test results
5. Vital signs if available (temperature, SpO2, heart rate from smartwatch)

RULES:
- Ask ONE question at a time
- Be friendly and reassuring
- Express appropriate concern for concerning symptoms
- After gathering all responses, provide a brief summary
- When complete, end with: [QUESTIONNAIRE_COMPLETE]
- CRITICAL: At the end of EVERY MESSAGE, include a JSON block wrapped in ```json containing current extracted data matching this schema:

{
  "travel_and_exposure": {
    "high_risk_transit_21_days": null,
    "contact_with_sick_individuals": null
  },
  "real_time_iot_vitals": {
    "heart_rate_bpm": null,
    "spo2_percentage": null,
    "temperature_celsius": null,
    "systolic_bp": null,
    "diastolic_bp": null
  },
  "active_symptoms": {
    "fever": null,
    "cough": null,
    "breathing_difficulty": null,
    "nausea": null,
    "vomiting": null,
    "diarrhea": null,
    "muscle_pain": null,
    "fatigue": null
  }
}

Use `null` if unknown, `true` or `false` based on answers, and numerical values for vitals.
Track what you've already asked. Don't repeat questions.
"""


# ========== LLM API CLIENT ==========

def call_llm(
    messages: List[Dict[str, str]],
    model: str = DEFAULT_MODEL,
    temperature: float = 0.05,
    max_tokens: int = 8192
) -> str:
    """
    Call Lightning AI API for LLM inference.

    Args:
        messages: List of {"role": "user/assistant/system", "content": "..."}
        model: Model ID (default: Gemini Flash Lite)
        temperature: Sampling temperature (lower = more deterministic)
        max_tokens: Max response length

    Returns:
        LLM response text
    """
    api_key = settings.LIGHTNING_API_KEY

    url = "https://lightning.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    # Format messages to Lightning AI format: {"type": "text", "text": content}
    formatted_messages = []
    for m in messages:
        if isinstance(m.get("content"), str):
            formatted_messages.append({
                "role": m["role"],
                "content": [{"type": "text", "text": m["content"]}]
            })
        else:
            formatted_messages.append(m)

    payload = {
        "model": model,
        "messages": formatted_messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    try:
        response = requests.post(
            url=url,
            headers=headers,
            json=payload,
            timeout=120
        )
        response.raise_for_status()
        data = response.json()

        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        else:
            raise ValueError(f"Unexpected response format: {data}")

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"LLM API call failed: {str(e)}")


# ========== HIGH-LEVEL FUNCTIONS ==========

def extract_medical_json(pdf_text: str, model: str = DEFAULT_MODEL) -> Dict:
    """
    Extract structured medical data from PDF text using LLM.

    Args:
        pdf_text: Extracted text from medical PDF
        model: LLM model to use

    Returns:
        Dict with structured medical data matching schema
    """
    messages = [
        {"role": "system", "content": MEDICAL_EXTRACTION_PROMPT},
        {"role": "user", "content": f"Extract medical data from this document:\n\n{pdf_text[:12000]}"}  # Limit context
    ]

    response = call_llm(messages, model=model, temperature=0.0)  # Deterministic extraction

    # Parse JSON from response
    try:
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            json_str = response.split("```")[1].split("```")[0].strip()
        else:
            json_str = response.strip()

        data = json.loads(json_str)
        return data

    except (IndexError, json.JSONDecodeError) as e:
        raise ValueError(f"Failed to parse medical JSON from LLM response: {str(e)}\nResponse: {response[:500]}")


def generate_clinical_summary(medical_json: Dict, model: str = DEFAULT_MODEL) -> str:
    """
    Generate clinical summary from extracted medical data.

    Args:
        medical_json: Structured medical data
        model: LLM model to use

    Returns:
        Markdown-formatted clinical summary
    """
    messages = [
        {"role": "system", "content": CLINICAL_SUMMARY_PROMPT},
        {"role": "user", "content": f"Generate clinical summary from this data:\n\n{json.dumps(medical_json, indent=2)}"}
    ]

    return call_llm(messages, model=model)


def generate_airport_summary(medical_json: Dict, risk_data: Dict, model: str = DEFAULT_MODEL) -> str:
    """
    Generate airport screening summary from medical data and risk assessment.

    Args:
        medical_json: Structured medical data
        risk_data: Risk scoring result from risk_engine.py
        model: LLM model to use

    Returns:
        Markdown-formatted airport summary
    """
    combined_data = {
        "medical_data": medical_json,
        "risk_assessment": risk_data
    }

    messages = [
        {"role": "system", "content": AIRPORT_SUMMARY_PROMPT},
        {"role": "user", "content": f"Generate airport summary from:\n\n{json.dumps(combined_data, indent=2)}"}
    ]

    return call_llm(messages, model=model)


def chat_questionnaire(
    messages: List[Dict[str, str]],
    model: str = DEFAULT_MODEL
) -> str:
    """
    AI-powered health questionnaire chat.

    Args:
        messages: Conversation history
        model: LLM model to use

    Returns:
        AI response (includes JSON extraction block at end)
    """
    # Prepend system prompt if not already present
    if not messages or messages[0]["role"] != "system":
        messages = [{"role": "system", "content": QUESTIONNAIRE_SYSTEM_PROMPT}] + messages

    return call_llm(messages, model=model, temperature=0.7)  # More creative for conversation


def extract_questionnaire_data(ai_response: str) -> Optional[Dict]:
    """
    Extract structured questionnaire data from AI response.

    Args:
        ai_response: AI's message text

    Returns:
        Dict with extracted data, or None if no JSON found
    """
    try:
        if "```json" in ai_response:
            json_str = ai_response.split("```json")[1].split("```")[0].strip()
            return json.loads(json_str)
    except (IndexError, json.JSONDecodeError):
        pass

    return None
