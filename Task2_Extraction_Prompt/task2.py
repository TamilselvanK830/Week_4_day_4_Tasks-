
import os
import re
import json
import pymupdf

# Resume folder
resume_folder = "../Task1_Resume_Input/data/resumes"

# Output folder
output_folder = "outputs"
os.makedirs(output_folder, exist_ok=True)


# Read PDF and TXT files
def read_resume(path):

    if path.endswith(".pdf"):
        doc = pymupdf.open(path)
        text = ""

        for page in doc:
            text += page.get_text() + "\n"

        doc.close()
        return text.strip()

    elif path.endswith(".txt"):
        with open(path, "r", encoding="utf-8") as file:
            return file.read().strip()

    return ""


# Extract information from resume
def extract_resume(text):

    result = {
        "candidate_name": None,
        "skills": [],
        "years_of_experience": None,
        "education": [],
        "strengths": [],
        "gaps": [],
        "skills_evidence": []
    }

    # Candidate name
    name = re.search(r"Name:\s*(.+)", text, re.IGNORECASE)

    if name:
        result["candidate_name"] = name.group(1).strip()

    # Skills
    skill_match = re.search(
        r"Skills:\s*(.+)",
        text,
        re.IGNORECASE
    )

    if skill_match:
        skills_text = skill_match.group(1).strip()
        result["skills"] = [
            skill.strip() for skill in skills_text.split(",")
        ]

        for skill in result["skills"]:
            result["skills_evidence"].append({
                "skill": skill,
                "evidence": skill_match.group(0)
            })

    # Experience
    experience = re.search(
        r"Experience:\s*(\d+)\s*years?",
        text,
        re.IGNORECASE
    )

    if experience:
        result["years_of_experience"] = int(experience.group(1))

    # Education
    education = re.search(
        r"Education:\s*(.+)",
        text,
        re.IGNORECASE
    )

    if education:
        result["education"] = [
            education.group(1).strip()
        ]

    # Strengths
    if result["skills"]:
        result["strengths"] = [
            "Has listed skills: " + ", ".join(result["skills"])
        ]

    # Gaps
    if result["years_of_experience"] is None:
        result["gaps"].append("Experience information is missing")

    if not result["education"]:
        result["gaps"].append("Education information is missing")

    return result


# Process all resumes
print("=" * 60)
print("AI RESUME ANALYZER - EXTRACTION RESULTS")
print("=" * 60)

for filename in sorted(os.listdir(resume_folder)):

    path = os.path.join(resume_folder, filename)

    try:
        resume_text = read_resume(path)

        if not resume_text:
            print(filename, "- No text found")
            continue

        result = extract_resume(resume_text)

        output_name = os.path.splitext(filename)[0] + ".json"
        output_path = os.path.join(output_folder, output_name)

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4)

        print(filename, "- Extraction successful")

    except Exception as error:
        print(filename, "- Error:", error)

print("=" * 60)
print("Extraction completed!")
