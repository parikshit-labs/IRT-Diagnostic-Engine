from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from bson import ObjectId

class PyObjectId(str):
    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type, _handler):
        from pydantic_core import core_schema
        return core_schema.str_schema()

class Question(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    text: str
    options: List[str]
    correct_answer: str
    difficulty: float
    topic: str
    tags: List[str]

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "text": "Solve for x: 2x + 3 = 7",
                "options": ["1", "2", "3", "4"],
                "correct_answer": "2",
                "difficulty": 0.4,
                "topic": "Algebra",
                "tags": ["math", "equations"]
            }
        }
    )

class UserSession(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    student_id: str
    current_ability_score: float = 0.5
    questions_answered: List[str] = []  # List of question ObjectIds as strings
    performance_data: Dict[str, Any] = {"topics_missed": {}}

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "student_id": "student123",
                "current_ability_score": 0.5,
                "questions_answered": ["60d5ec42d0b5e3c2b0c9e6c2"],
                "performance_data": {"topics_missed": {"Algebra": 1}}
            }
        }
    )
