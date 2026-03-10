import os
from openai import AsyncOpenAI
from app.models import UserSession
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = AsyncOpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

async def generate_study_plan(session: UserSession) -> dict:
    """
    Generates a 3-step personalized study plan based on user performance.
    """
    if not client:
        return {
            "error": "OpenAI API key not configured.",
            "plan": "1. Review missed topics. 2. Practice more. 3. Retake test."
        }
        
    topics_missed = session.performance_data.get("topics_missed", {})
    final_ability = session.current_ability_score
    
    # Construct prompt
    prompt = f"""
    The student has just completed an adaptive diagnostic assessment with an Item Response Theory engine.
    Their final estimated ability score is {final_ability:.2f} out of 1.0 (0.1 is beginner, 1.0 is expert).
    During the test, they missed questions in the following topics:
    {topics_missed}
    
    Based on this data, provide a highly personalized, actionable 3-step study plan to help them improve.
    Keep it concise and positive. Format the 3 steps clearly.
    """
    
    try:
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo", # Using a faster, cheaper model for the prototype
            messages=[
                {"role": "system", "content": "You are an expert tutor creating study plans."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.7
        )
        plan_text = response.choices[0].message.content
        return {"plan": plan_text}
    except Exception as e:
        return {"error": str(e), "plan": "Failed to generate plan securely."}
