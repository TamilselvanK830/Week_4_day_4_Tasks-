import json
import csv
from pathlib import Path

BASE_DIR = Path(__file__).parent

RESUME_FOLDER = (
    BASE_DIR.parent /
    "Task2_Extraction_Prompt" /
    "outputs"
)

RESULT_FOLDER = BASE_DIR / "results"
RESULT_FOLDER.mkdir(exist_ok=True)
with open(BASE_DIR / "job_descriptions.json", "r") as file:
    jobs = json.load(file)
resume_files = sorted(RESUME_FOLDER.glob("*.json"))

if not resume_files:
    print("No resume JSON files found!")
    raise SystemExit

resumes = []

for file_path in resume_files:

    with open(file_path, "r") as file:
        resume = json.load(file)

    if resume.get("success") is False:
        print("Skipping failed resume:", file_path.name)
        continue

    resumes.append({
        "resume_name": file_path.stem,
        "data": resume
    })
def match_resume(resume, job):

    resume_skills = [
        skill.lower().strip()
        for skill in resume.get("skills", [])
    ]

    matched_skills = []
    missing_skills = []

    for skill in job["required_skills"]:

        if skill.lower() in resume_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    score = round(
        len(matched_skills) / len(job["required_skills"]) * 100,
        2
    )

    return {
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "reasoning": (
            f"Matched {len(matched_skills)} out of "
            f"{len(job['required_skills'])} required skills."
        )
    }
def keyword_match_score(resume, job):

    resume_text = " ".join(
        resume.get("skills", [])
    ).lower()

    matched_keywords = []
    missing_keywords = []

    for skill in job["required_skills"]:

        if skill.lower() in resume_text:
            matched_keywords.append(skill)
        else:
            missing_keywords.append(skill)

    score = round(
        len(matched_keywords) / len(job["required_skills"]) * 100,
        2
    )

    return {
        "keyword_score": score,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords
    }

all_results = []
consistency = True

print("=" * 65)
print("JOB DESCRIPTION MATCHING")
print("=" * 65)

for job_name, job_data in jobs.items():

    print("\nJOB:", job_name)

    job_results = []

    for resume_item in resumes:

        resume_name = resume_item["resume_name"]
        resume_data = resume_item["data"]

        print("\nCandidate:", resume_name)

        result1 = match_resume(resume_data, job_data)

        result2 = match_resume(resume_data, job_data)

        if result1 != result2:
            consistency = False

        keyword_result = keyword_match_score(
            resume_data,
            job_data
        )

        difference = abs(
            result1["score"] - keyword_result["keyword_score"]
        )

        print("Run 1 Score:", result1["score"])
        print("Run 2 Score:", result2["score"])
        print("Keyword Match Score:", keyword_result["keyword_score"])
        print("Score Difference:", difference)

        print("Matched Skills:", result1["matched_skills"])
        print("Missing Skills:", result1["missing_skills"])
        print("Reasoning:", result1["reasoning"])

        job_results.append({
            "job": job_name,
            "candidate": resume_name,
            "score": result1["score"],
            "skill_match_score": result1["score"],
            "keyword_match_score": keyword_result["keyword_score"],
            "score_difference": difference,
            "matched_skills": ", ".join(
                result1["matched_skills"]
            ),
            "missing_skills": ", ".join(
                result1["missing_skills"]
            ),
            "reasoning": result1["reasoning"]
        })

    job_results.sort(
        key=lambda item: (-item["score"], item["candidate"])
    )

    print("\nRANKING FOR", job_name)
    print("-" * 65)

    for rank, result in enumerate(job_results, start=1):

        result["rank"] = rank

        print(
            f"Rank {rank}: {result['candidate']} "
            f"- Score: {result['score']} "
            f"- Keyword Score: {result['keyword_match_score']}"
        )

    all_results.extend(job_results)

csv_path = RESULT_FOLDER / "candidate_rankings.csv"

fieldnames = [
    "job",
    "rank",
    "candidate",
    "score",
    "skill_match_score",
    "keyword_match_score",
    "score_difference",
    "matched_skills",
    "missing_skills",
    "reasoning"
]

with open(csv_path, "w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(all_results)

json_path = RESULT_FOLDER / "matching_results.json"

with open(json_path, "w") as file:
    json.dump(all_results, file, indent=4)

print("\n" + "=" * 65)
print("CONSISTENCY CHECK")
print("=" * 65)

if consistency:
    print("All resume-job pairs produced identical results.")
else:
    print("Some resume-job pairs produced different results.")

print("\nTotal resumes:", len(resumes))
print("Total jobs:", len(jobs))
print("Total comparisons:", len(resumes) * len(jobs))
print("Total matching runs:", len(resumes) * len(jobs) * 2)

print("CSV:", csv_path)
print("JSON:", json_path)