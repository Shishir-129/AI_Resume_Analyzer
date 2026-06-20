from openai import OpenAI
import json

client = OpenAI()

def analyze_resume(resume_text, user_goal):
    prompt = f"""
        Evaluate the resume based on the user's goal.

        User goal: "{user_goal}"

        Strict Rules:
        - Extract only relevant skills for this goal
        - Remove irrelevant tools (excel for backend, etc )
        - Identify real gaps
        - Generate roadmap only for missing fields
        - Make output DIFFERENT based on goal

        Return only JSON:
        {{
        "skills": [],
        "missing_skills": [],
        "roadmap": [],
        "interview_questions": []
        }}

        Resume:
        {resume_text}
"""
    try:
        response = client.chat.completions.create( # this sends our prompt to the OpenAI model and waits for an answer
            model = "gpt-4.1-mini",
            temperature=0.3,    # this controls how random the AI is 
            messages=[
                {"role": "system", "content":"You're a strict hiring manager."},
                {"role": "user", "content": prompt}
            ]
        )

        content = response.choices[0].message.content.strip()   # this takes the AI's reply and removes extra spaces or new lines from the start and end

        start = content.find("{")   # this finds the first '{' in the reply
        end = content.rfind("}")+1  # this find the last '}' in the reply, then adds 1 so the slice includes that bracket too.

        return json.loads(content[start:end])   # this takes only the JSON part of the AI response and converts it into a Python dictionary.
    
    except Exception as e:
        return {
            "skills": [],
            "missing_skills": [],
            "roadmap": [],
            "interview_questions": [],
            "error": str(e)
        }