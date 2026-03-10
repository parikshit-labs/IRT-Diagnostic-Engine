from fastapi import APIRouter, HTTPException
from app.models import UserSession
from app.database import sessions_collection
from app.services.llm_service import generate_study_plan
from bson.errors import InvalidId
from bson import ObjectId

router = APIRouter(
    prefix="/insights",
    tags=["Insights"]
)

@router.get("/study-plan/{session_id}")
async def get_study_plan(session_id: str):
    """
    Generates a personalized study plan for the given session.
    Requires at least 5 questions to be answered for a good estimate.
    """
    try:
        obj_id = ObjectId(session_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid session_id format")
        
    session_doc = await sessions_collection.find_one({"_id": obj_id})
    if not session_doc:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session_doc["_id"] = str(session_doc["_id"])
    session = UserSession(**session_doc)
    
    # Generate study plan based on currently answered questions
    plan_result = await generate_study_plan(session)
    return plan_result
