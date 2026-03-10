from typing import List, Optional
from bson import ObjectId
from app.models import Question, UserSession
from app.database import questions_collection, sessions_collection
import math

# IRT constants
DISCRIMINATION = 1.0
LEARNING_RATE = 0.1

async def get_next_question(session: UserSession) -> Optional[Question]:
    """
    Selects the next most appropriate question based on the user's current ability score.
    Finds a question the user hasn't seen yet with a difficulty closest to their ability.
    """
    answered_ids = [ObjectId(qid) for qid in session.questions_answered]
    
    # Find questions not yet answered (mongomock does not fully support $nin)
    cursor = questions_collection.find({})
    all_questions = await cursor.to_list(100)
    
    # Filter out answered questions in memory
    available_questions = [q for q in all_questions if q["_id"] not in answered_ids]
    
    if not available_questions:
        return None  # No more questions available
        
    # Find the question with difficulty closest to current_ability_score
    target_difficulty = session.current_ability_score
    best_question_doc = getattr(min(
        (q for q in available_questions), 
        key=lambda q: abs(q["difficulty"] - target_difficulty)
    ), "copy", lambda: {})()
    
    # Add string ID back for Pydantic
    if best_question_doc:
         best_question_doc["_id"] = str(best_question_doc["_id"])
    return Question(**best_question_doc)

def calculate_new_ability(current_ability: float, question_difficulty: float, is_correct: bool) -> float:
    """
    Updates the ability score using a simplified Item Response Theory (IRT) approach.
    """
    # Probability of correct answer given current ability and question difficulty
    # Using the standard Rasch model (1PL IRT model)
    prob_correct = 1.0 / (1.0 + math.exp(-DISCRIMINATION * (current_ability - question_difficulty)))
    
    # Actual score is 1 for correct, 0 for incorrect
    actual_score = 1.0 if is_correct else 0.0
    
    # Update rule: Ability = Ability + LearningRate * (Actual - Expected)
    change = LEARNING_RATE * (actual_score - prob_correct)
    
    new_ability = current_ability + change
    
    # Bound the ability score between 0.0 and 1.0 roughly to map to question difficulty bounds
    return max(0.01, min(0.99, new_ability))

async def evaluate_answer_and_update_session(session_id: str, question_id: str, student_answer: str) -> dict:
    """
    Evaluates an answer, updates the session's ability score, and records performance.
    """
    session_doc = await sessions_collection.find_one({"_id": ObjectId(session_id)})
    if not session_doc:
        raise ValueError("Session not found")
        
    question_doc = await questions_collection.find_one({"_id": ObjectId(question_id)})
    if not question_doc:
        raise ValueError("Question not found")
        
    session_doc["_id"] = str(session_doc["_id"])
    question_doc["_id"] = str(question_doc["_id"])
    session = UserSession(**session_doc)
    question = Question(**question_doc)
    
    # Check correctness
    is_correct = (student_answer == question.correct_answer)
    
    # Calculate new ability
    new_ability = calculate_new_ability(session.current_ability_score, question.difficulty, is_correct)
    
    # Update performance data
    perf_data = session.performance_data
    if not is_correct:
        topic = question.topic
        missed = perf_data.get("topics_missed", {})
        missed[topic] = missed.get(topic, 0) + 1
        perf_data["topics_missed"] = missed
        
    # Prepare update payload
    update_data = {
        "$set": {
            "current_ability_score": new_ability,
            "performance_data": perf_data
        },
        "$push": {
            "questions_answered": str(question.id)
        }
    }
    
    await sessions_collection.update_one({"_id": ObjectId(session_id)}, update_data)
    
    return {
        "is_correct": is_correct,
        "correct_answer": question.correct_answer,
        "previous_ability": session.current_ability_score,
        "new_ability": new_ability
    }
