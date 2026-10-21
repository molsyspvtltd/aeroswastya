"""
Risk Breakdown Model
Stores dual risk scoring: ML model + Rule-based engine
"""
from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, JSON, String
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class RiskBreakdown(Base):
    """
    Dual risk assessment combining ML predictions with rule-based scoring.

    Purpose:
    - ML Model: Data-driven, learns patterns (black-box)
    - Rule Engine: Medical guidelines, explainable (white-box)
    - Final Score: Weighted combination with confidence metrics

    Benefits:
    - Explainability for medical staff
    - Confidence indicator (agreement = high confidence)
    - Catch edge cases ML might miss
    """
    __tablename__ = "risk_breakdowns"

    id = Column(Integer, primary_key=True, index=True)
    health_record_id = Column(
        Integer,
        ForeignKey("health_records.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )

    # ========== ML MODEL SCORE (Random Forest) ==========
    ml_risk_score = Column(Float, nullable=False)  # 0.0 - 1.0
    ml_confidence = Column(Float)  # Model confidence
    ml_risk_level = Column(String(20))  # LOW/MODERATE/HIGH/CRITICAL (ML interpretation)
    ml_breakdown = Column(JSON)  # Feature importances: {"temperature": 0.35, "spo2": 0.28, ...}

    # ========== RULE-BASED SCORE (Deterministic Engine) ==========
    rule_risk_score = Column(Integer, nullable=False)  # 0 - 100
    rule_risk_level = Column(String(20), nullable=False)  # LOW/MODERATE/HIGH/CRITICAL
    rule_color = Column(String(20))  # green/amber/red (for UI)
    rule_breakdown = Column(JSON, nullable=False)  # Points breakdown: [{"factor": "High fever", "points": 20, ...}]
    rule_recommendations = Column(JSON, nullable=False)  # Action items: ["Immediate attention required", ...]

    # ========== COMBINED FINAL SCORE ==========
    final_risk_score = Column(Float, nullable=False)  # Weighted combination
    final_risk_level = Column(String(20), nullable=False)  # Final decision
    final_color = Column(String(20))  # green/amber/red

    # ========== AGREEMENT METRICS ==========
    models_agree = Column(Integer)  # Boolean: 1 if both models agree on level, 0 if disagree
    confidence_level = Column(String(20))  # high/medium/low based on agreement
    score_difference = Column(Float)  # Absolute difference between normalized scores

    # ========== WEIGHTING STRATEGY ==========
    ml_weight = Column(Float, default=0.6)  # 60% ML
    rule_weight = Column(Float, default=0.4)  # 40% Rules

    # ========== METADATA ==========
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    calculation_duration_ms = Column(Integer)  # Performance tracking

    # Relationships
    health_record = relationship("HealthRecord", back_populates="risk_breakdown")

    def __repr__(self):
        return f"<RiskBreakdown(id={self.id}, final_level={self.final_risk_level}, agree={bool(self.models_agree)})>"
