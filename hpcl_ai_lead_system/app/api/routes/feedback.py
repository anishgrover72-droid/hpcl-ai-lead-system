# app/api/routes/feedback.py

from fastapi import APIRouter
from app.models import FeedbackCreate
from app.feedback import record_feedback, feedback_summary
from app.sales_feedback import extract_signals_from_feedback

router = APIRouter(prefix="", tags=["feedback"])


@router.post("/feedback")
def post_feedback(feedback: FeedbackCreate):
    fid = record_feedback(feedback)
    signals = extract_signals_from_feedback(
        feedback.company_name, feedback.outcome, feedback.notes
    )
    return {
        "status": "recorded",
        "feedback_id": fid,
        "extracted_signals": [
            {"signal_type": s.signal_type, "insight": s.extracted_insight}
            for s in signals
        ],
    }


@router.get("/feedback/summary")
def get_feedback():
    return feedback_summary()
