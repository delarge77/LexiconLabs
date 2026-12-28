import pandas as pd
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ValidationError
import ollama

class JobAd(BaseModel):
    title: str
    company: str
    level: Literal["junior", "mid", "senior", "unknown"]
    remote: Literal["remote", "hybrid", "on-site", "unknown"]
    must_have: list[str]
    nice_to_have: list[str]
    salary: str | None
    deadline: str | None

DATA = Path(__file__).parent

# # Load original labels
# labels = pd.read_csv(DATA / "job_labels.csv")

# # Create an independent copy
# labels_checked = labels.copy()

# labels_checked.loc[
#     labels_checked["file"] == "05_harbor_it_support.txt",
#     "level"
# ] = "unknown"

# labels_checked.loc[
#     labels_checked["file"] == "07_atlas_ai_chatbot.txt",
#     "level"
# ] = "unknown"

# salary = {
#     "01_greenleaf_junior_python.txt": "unknown",
#     "02_lumen_data_analyst.txt": "3800-4300 euro/month",
#     "03_cobalt_senior_backend.txt": "unknown",
#     "04_bluepeak_ml_engineer.txt": "unknown",
#     "05_harbor_it_support.txt": "unknown",
#     "06_pixelforge_junior_web.txt": "3000 euro/month",
#     "07_atlas_ai_chatbot.txt": "unknown",
#     "08_orbit_python_junior_es.txt": "unknown",
#     "09_solace_tech_ninja.txt": "unknown",
#     "10_riverbank_bi_developer.txt": "unknown"
# }

# deadline = {
#     "01_greenleaf_junior_python.txt": "31 January",
#     "02_lumen_data_analyst.txt": "unknown",
#     "03_cobalt_senior_backend.txt": "unknown",
#     "04_bluepeak_ml_engineer.txt": "10 February",
#     "05_harbor_it_support.txt": "unknown",
#     "06_pixelforge_junior_web.txt": "unknown",
#     "07_atlas_ai_chatbot.txt": "unknown",
#     "08_orbit_python_junior_es.txt": "20 January",
#     "09_solace_tech_ninja.txt": "unknown",
#     "10_riverbank_bi_developer.txt": "15 February"
# }

# labels_checked["salary"] = labels_checked["file"].map(salary)
# labels_checked["deadline"] = labels_checked["file"].map(deadline)

# labels_checked.to_csv(
#     DATA / "job_labels_checked.csv",
#     index=False
# )

# print(labels_checked)
# print("\nShape:", labels_checked.shape)

# print("\nOriginal columns:", labels.columns.tolist())
# print("\nChecked columns:", labels_checked.columns.tolist())

# print(labels.shape)
# print(labels_checked.shape)


def extract_job(text):
    prompt = f"""
    Extract the job information from the following job ad.

    Rules:
    - Extract only information explicitly stated in the ad.
    - Do not invent salary or deadline.
    - If salary or deadline is not explicitly stated, return JSON null, not the string "null" or "unknown".
    - If a salary or deadline is present, extract its value exactly as written in the ad.
    - Determine the job level using the job title and experience requirements.
    - If the title explicitly says Junior, classify as "junior".
    - If the title explicitly says Senior, classify as "senior".
    - Classify as "mid" when the requirements clearly indicate a mid-level position, such as 2-4 years of relevant experience or at least 3 years in the relevant field.
    - Do not assume that a job is junior just because it requires 1-3 years of experience.
    - Use "unknown" only when the information is insufficient to determine the level.
    - Separate must-have skills from nice-to-have skills.

    Job ad:
    {text}
    """

    for attempt in range(2):
        try:
            response = ollama.chat(
                model="llama3.2",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                format=JobAd.model_json_schema(),
                options={"temperature": 0}
            )

            job = JobAd.model_validate_json(
                response.message.content
            )
            missing_values = {"null", "unknown", "none", ""}
            if job.salary and job.salary.strip().lower() in missing_values:
                job.salary = None
            if job.deadline and job.deadline.strip().lower() in missing_values:
                job.deadline = None

            return job

        except ValidationError as error:
            print(f"Validation error on attempt {attempt + 1}: {error}")

            if attempt == 1:
                print("Extraction failed after two attempts.")
                return None



def load_job_ads():
    job_ads_path = DATA / "job_ads"

    job_ads = {}

    for file_path in job_ads_path.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")
        job_ads[file_path.name] = text

    return job_ads

job_ads = load_job_ads()

extracted_jobs = {}

for filename, text in job_ads.items():
    print(f"\nProcessing: {filename}")

    job = extract_job(text)

    extracted_jobs[filename] = job

    print(job)

labels = pd.read_csv(DATA / "job_labels_checked.csv")

def skill_found(expected_skill, extracted_skills):
    expected_parts = expected_skill.lower().split(" or ")

    extracted_text = " ".join(extracted_skills).lower()

    return any(
        part.strip() in extracted_text
        for part in expected_parts
    )


def check_invented_skills(job, ad_text):
    ad_text_lower = ad_text.lower()

    invented_skills = []

    for skill in job.must_have:
        if skill.lower() not in ad_text_lower:
            invented_skills.append(skill)

    return invented_skills


def check_invented_fields(job, ad_text):
    ad_text_lower = ad_text.lower()

    invented_fields = []

    missing_values = [None, "", "null", "unknown"]

    if job.salary not in missing_values:
        if job.salary.lower() not in ad_text_lower:
            invented_fields.append("salary")

    if job.deadline not in missing_values:
        if job.deadline.lower() not in ad_text_lower:
            invented_fields.append("deadline")

    return invented_fields



# results = []

# for filename, job in extracted_jobs.items():

#     label = labels.loc[labels["file"] == filename].iloc[0]

#     expected_skills = (
#         label["must_have"].split(";")
#         if pd.notna(label["must_have"])
#         else []
#     )

#     found_skills = [
#         skill for skill in expected_skills
#         if skill_found(skill, job.must_have)
#     ]

#     level_correct = job.level == label["level"]
#     remote_correct = job.remote == label["remote"]

#     results.append({
#         "file": filename,
#         "level_correct": level_correct,
#         "remote_correct": remote_correct,
#         "skills_found": len(found_skills),
#         "skills_total": len(expected_skills)
#     })

# results_df = pd.DataFrame(results)

# print(results_df.to_string(index=False))
# print("\nTOTAL RESULTS")
# print("Level correct:", results_df["level_correct"].sum(), "/ 10")
# print("Remote correct:", results_df["remote_correct"].sum(), "/ 10")
# print(
#     "Skills found:",
#     results_df["skills_found"].sum(),
#     "/",
#     results_df["skills_total"].sum()
# )


# print("\nINVENTED SKILLS CHECK")

# total_invented_skills = 0

# for filename, job in extracted_jobs.items():

#     ad_text = job_ads[filename]

#     invented = check_invented_skills(job, ad_text)

#     total_invented_skills += len(invented)

#     print(f"\n{filename}")
#     print("Invented skills:", invented)

# print("\nTotal invented skills:", total_invented_skills)


print("\nINVENTED FIELDS CHECK")

total_invented_fields = 0

for filename, job in extracted_jobs.items():

    ad_text = job_ads[filename]

    invented = check_invented_fields(job, ad_text)

    total_invented_fields += len(invented)

    print(f"\n{filename}")
    print("Invented fields:", invented)

print("\nTotal invented fields:", total_invented_fields)
