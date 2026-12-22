import json
from pydantic import BaseModel, Field, ValidationError
class ResumeData(BaseModel):
    candidate_name: str | None = None
    years_of_experience: int = Field(ge=0, le=50)
    skills: list[str] = Field(min_length=1)
    education: list[str] = Field(default_factory=list)
def generate_response(resume_text, attempt, previous_error):
    if previous_error:
        print("Sending validation error for retry:")
        print(previous_error)

    if resume_text.strip():

        if attempt == 1:
            return json.dumps({
                "candidate_name": "Arun",
                "years_of_experience": 60,
                "skills": ["Python", "Machine Learning"],
                "education": ["B.Sc Computer Science"]
            })

        return json.dumps({
            "candidate_name": "Arun",
            "years_of_experience": 5,
            "skills": ["Python", "Machine Learning"],
            "education": ["B.Sc Computer Science"]
        })
    return json.dumps({
        "candidate_name": None,
        "years_of_experience": 0,
        "skills": [],
        "education": []
    })

def validate_resume(resume_text):

    previous_error = None

    for attempt in range(1, 4):

        print(f"\nAttempt {attempt}:")

        output = generate_response(
            resume_text,
            attempt,
            previous_error
        )

        input_tokens = len(resume_text.split())
        output_tokens = len(output.split())

        print("Input tokens (estimated):", input_tokens)
        print("Output tokens (estimated):", output_tokens)

        try:
            result = ResumeData.model_validate_json(output)

            print("Validation successful!")
            return result.model_dump()

        except ValidationError as error:
            previous_error = str(error)

            print("Validation error:")
            print(previous_error)

    return {
        "success": False,
        "message": "Resume validation failed after 3 attempts",
        "attempts": 3
    }

messy_resume = """
Arun
Python developer
Experience: 5 years
Skills: Python, Machine Learning
Education: B.Sc Computer Science
"""

print("=" * 55)
print("TEST 1: MESSY RESUME")
print("=" * 55)

result1 = validate_resume(messy_resume)
print("\nFinal Result:")
print(json.dumps(result1, indent=4))
empty_resume = ""

print("\n" + "=" * 55)
print("TEST 2: EMPTY RESUME")
print("=" * 55)

result2 = validate_resume(empty_resume)
print("\nFinal Result:")
print(json.dumps(result2, indent=4))