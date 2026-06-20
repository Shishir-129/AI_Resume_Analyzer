import google.genai as genai
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_resume(resume_text, user_goal):
    prompt = f"""
        Evaluate the resume based on the user's goal.

        User goal: "{user_goal}"

        Strict Rules:
        - Extract only relevant skills for this goal
        - Remove irrelevant tools (excel for backend, etc)
        - Identify real gaps
        - Generate a detailed, step-by-step learning roadmap for missing skills
        - Make output DIFFERENT based on goal

        Return only JSON:
        {{
        "skills": ["skill1", "skill2"],
        "missing_skills": ["skill1", "skill2"],
        "roadmap": [
            "Step 1: Description of what to learn and resources",
            "Step 2: Description of what to learn and resources",
            "Step 3: Description of what to learn and resources"
        ],
        "interview_questions": ["question1", "question2"]
        }}

        Resume:
        {resume_text}
"""
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        content = response.text.strip()

        start = content.find("{")
        end = content.rfind("}")+1

        return json.loads(content[start:end])
    
    except Exception as e:
        return {
            "skills": [],
            "missing_skills": [],
            "roadmap": [],
            "interview_questions": [],
            "error": str(e)
        }