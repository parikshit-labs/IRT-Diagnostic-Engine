from fastapi import APIRouter, HTTPException, Body
from app.models import UserSession, Question
from app.database import sessions_collection
from app.services.adaptive_engine import get_next_question, evaluate_answer_and_update_session
from typing import Dict, Any

router = APIRouter(
    prefix="/assessment",
    tags=["Assessment"]
)

@router.post("/start-session", response_model=UserSession)
async def start_session(student_id: str = Body(trim=True, min_length=1)):
    """
    Initializes a new assessment session for a student.
    Starting difficulty is 0.5.
    """
    new_session = UserSession(student_id=student_id)
    session_dict = new_session.model_dump(by_alias=True, exclude=["id"])
    result = await sessions_collection.insert_one(session_dict)
    
    # Return created session
    created_session = await sessions_collection.find_one({"_id": result.inserted_id})
    if created_session:
        # Convert _id to string for Pydantic response compatibility
        created_session["_id"] = str(created_session["_id"])
        return UserSession(**created_session)
    raise HTTPException(status_code=500, detail="Failed to create session")

@router.get("/next-question/{session_id}", response_model=Question)
async def next_question(session_id: str):
    """
    Fetches the next question based on the user's current ability score.
    Returns 404 if no matching session found or no more questions left.
    """
    from bson.errors import InvalidId
    from bson import ObjectId
    
    try:
        obj_id = ObjectId(session_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid session_id format")
        
    session_doc = await sessions_collection.find_one({"_id": obj_id})
    if not session_doc:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session_doc["_id"] = str(session_doc["_id"])
    session = UserSession(**session_doc)
    question = await get_next_question(session)
    
    if not question:
        raise HTTPException(status_code=404, detail="No more questions available")
        
    return question

@router.post("/submit-answer/{session_id}")
async def submit_answer(session_id: str, payload: Dict[str, str] = Body(...)):
    """
    Submits an answer to a question. Payload should have {"question_id": "...", "student_answer": "..."}
    Returns evaluation result and updated ability score.
    """
    question_id = payload.get("question_id")
    student_answer = payload.get("student_answer")
    
    if not question_id or not student_answer:
        raise HTTPException(status_code=400, detail="Missing question_id or student_answer")
        
    try:
        result = await evaluate_answer_and_update_session(session_id, question_id, student_answer)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
