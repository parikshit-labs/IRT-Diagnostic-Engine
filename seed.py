import asyncio
from app.database import questions_collection, db
from app.models import Question

async def seed_db():
    # Clear existing questions
    await questions_collection.delete_many({})
    
    questions = [
        # Algebra - Easy (0.1 - 0.3)
        Question(text="Solve for x: 3x - 5 = 10", options=["3", "4", "5", "6"], correct_answer="5", difficulty=0.1, topic="Algebra", tags=["linear"]),
        Question(text="If y = 2x + 1 and x = 4, what is y?", options=["7", "8", "9", "10"], correct_answer="9", difficulty=0.2, topic="Algebra", tags=["substitution"]),
        Question(text="Simplify: 2(a + 3b) - 4b", options=["2a - b", "2a + 2b", "2a + 6b", "2a - 2b"], correct_answer="2a + 2b", difficulty=0.3, topic="Algebra", tags=["simplification"]),
        
        # Algebra - Medium (0.4 - 0.7)
        Question(text="Solve for x: x^2 - 5x + 6 = 0", options=["x=1, x=6", "x=2, x=3", "x=-2, x=-3", "x=3, x=4"], correct_answer="x=2, x=3", difficulty=0.5, topic="Algebra", tags=["quadratic"]),
        Question(text="If x/y = 3/4 and y = 12, what is x?", options=["6", "8", "9", "10"], correct_answer="9", difficulty=0.6, topic="Algebra", tags=["ratios"]),
        Question(text="Factor the expression: x^2 - 16", options=["(x-4)(x+4)", "(x-8)(x+2)", "(x-16)(x+1)", "(x-2)(x+8)"], correct_answer="(x-4)(x+4)", difficulty=0.5, topic="Algebra", tags=["factoring"]),
        Question(text="If 2^x = 32, what is x?", options=["3", "4", "5", "6"], correct_answer="5", difficulty=0.5, topic="Algebra", tags=["exponents"]),
        
        # Algebra - Hard (0.8 - 1.0)
        Question(text="Solve the system: 2x+y=10, 3x-2y=1", options=["x=3, y=4", "x=4, y=2", "x=2, y=6", "x=5, y=0"], correct_answer="x=3, y=4", difficulty=0.8, topic="Algebra", tags=["systems", "linear"]),
        Question(text="If f(x) = 2x^2 - x, find f(x+1)", options=["2x^2-1", "2x^2+3x+1", "2x^2+4x", "2x^2+2x+1"], correct_answer="2x^2+3x+1", difficulty=0.9, topic="Algebra", tags=["functions"]),
        Question(text="Simplify: (x^4 * x^-2) / x^3", options=["x", "1/x", "x^2", "1/x^2"], correct_answer="1/x", difficulty=0.8, topic="Algebra", tags=["exponents"]),

        # Vocabulary - Easy (0.1 - 0.3)
        Question(text="Which word is a synonym for 'happy'?", options=["Sad", "Joyful", "Angry", "Tired"], correct_answer="Joyful", difficulty=0.1, topic="Vocabulary", tags=["synonyms"]),
        Question(text="What is the antonym of 'start'?", options=["Begin", "Commence", "Finish", "Activate"], correct_answer="Finish", difficulty=0.2, topic="Vocabulary", tags=["antonyms"]),
        Question(text="Choose the correct spelling:", options=["Accommodate", "Acommodate", "Accomodate", "Acomodate"], correct_answer="Accommodate", difficulty=0.3, topic="Vocabulary", tags=["spelling"]),
        
        # Vocabulary - Medium (0.4 - 0.7)
        Question(text="Meaning of 'Obscure':", options=["Clear", "Hidden", "Loud", "Fast"], correct_answer="Hidden", difficulty=0.5, topic="Vocabulary", tags=["definitions"]),
        Question(text="Synonym for 'Meticulous':", options=["Careless", "Thorough", "Sloppy", "Hasty"], correct_answer="Thorough", difficulty=0.6, topic="Vocabulary", tags=["synonyms"]),
        Question(text="Meaning of 'Ephemeral':", options=["Permanent", "Short-lived", "Heavy", "Bright"], correct_answer="Short-lived", difficulty=0.7, topic="Vocabulary", tags=["definitions"]),
        Question(text="Meaning of 'Pragmatic':", options=["Idealistic", "Practical", "Emotional", "Stubborn"], correct_answer="Practical", difficulty=0.6, topic="Vocabulary", tags=["definitions"]),

        # Vocabulary - Hard (0.8 - 1.0)
        Question(text="Synonym for 'Esoteric':", options=["Common", "Obvious", "Arcane", "Simple"], correct_answer="Arcane", difficulty=0.9, topic="Vocabulary", tags=["synonyms"]),
        Question(text="Meaning of 'Cacophony':", options=["Harmony", "Silence", "Harsh mixture of sounds", "Beautiful song"], correct_answer="Harsh mixture of sounds", difficulty=0.8, topic="Vocabulary", tags=["definitions"]),
        Question(text="Meaning of 'Sycophant':", options=["Leader", "Flatterer", "Rebel", "Follower"], correct_answer="Flatterer", difficulty=1.0, topic="Vocabulary", tags=["definitions"])
    ]
    
    question_dicts = [q.model_dump(by_alias=True, exclude_none=True) for q in questions]
    result = await questions_collection.insert_many(question_dicts)
    print(f"Seeded {len(result.inserted_ids)} questions.")

if __name__ == "__main__":
    asyncio.run(seed_db())
