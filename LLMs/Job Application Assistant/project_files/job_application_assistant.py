import pandas as pd
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ValidationError
import ollama
import re

class JobAd(BaseModel):
    title: str
    company: str
    level: Literal["junior", "mid", "senior", "unknown"]
    remote: Literal["remote", "hybrid", "on-site", "unknown"]
    must_have: list[str]
    nice_to_have: list[str]
    salary: str | None
    deadline: str | None

class Experience(BaseModel):
    role: str
    place: str
    years: str


class Profile(BaseModel):
    name: str
    skills: list[str]
    experience: list[Experience]
    education: list[str]

class SkillMatch(BaseModel):
    skill: str
    met: bool
    evidence: str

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
    - Keep alternative skills joined by "or" as a single must-have requirement.
    For example, "Python or R" must be returned as one item,
    not as two separate requirements.
    - When the advertisement uses "A or B" for alternative skills,
  preserve the complete expression as exactly one item in must_have.
  - Never split alternative requirements into separate list items.
  - For example:
  "Java or Go" must be ["Java or Go"].
  "Python or R" must be ["Python or R"].
  - must_have should contain concise skill or qualification names,
  not full sentences or descriptions.
  - Do not include years of experience as a must-have skill.
  - Extract years of experience separately only if the schema has
  a dedicated field for it.
  - Preserve alternative skills such as "Java or Go" as one item.
  - If no nice-to-have skills are stated, return an empty list [].
  - If salary or deadline is not stated, return JSON null.
    Never return "no specified", "unknown", or similar text.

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
            

def extract_profile(text):
    prompt = """
    Extract the candidate's profile from the CV.

    Rules:
    - Extract only information explicitly stated in the CV.
    - Do not invent skills, experience, companies or education.
    - Preserve dates and years exactly as written.
    - Include all skills listed in the CV.
    - Return an empty list if no information is available.
    - Preserve skill descriptions and proficiency levels exactly as stated.
    - For every education item, include the year and duration if they appear in the CV.
    - Preserve the complete education entry, including dates and duration.
    - Do not return only the course or degree name when additional details are available.
    - Preserve all relevant details instead of simplifying them.
    - Do not split a skill into separate items if the CV describes it as one skill.
    """

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text}
        ],
        format=Profile.model_json_schema(),
        options={"temperature": 0}
    )

    try:
        profile = Profile.model_validate_json(response.message.content)
        return profile

    except ValidationError as e:
        print("Profile validation error:", e)
        return None
    

def check_skill(skill, cv_text):

    prompt = """
    You are evaluating a candidate's CV against one required job skill.

    Rules:
    - Determine whether the CV explicitly demonstrates the requested skill.
    - Do not assume a skill based on unrelated experience.
    - Evidence must be an exact quote copied from the CV.
    - If there is no clear evidence, return met=false and evidence="".
    - Never invent evidence.
    - Check the entire CV, including the Skills section.
    - If the requested skill appears explicitly in the CV, it must be considered met.
    - Prefer the shortest exact quote that proves the skill.
    """

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": f"""
                Required skill: {skill}

                CV:
                {cv_text}
                """
            }
        ],
        format=SkillMatch.model_json_schema(),
        options={"temperature": 0}
    )

    try:
        result = SkillMatch.model_validate_json(
            response.message.content
        )
        return result

    except ValidationError as e:
        print("Skill validation error:", e)
        return None

def validate_evidence(result, cv_text):

    if result is None:
        return None

    if result.met:

        evidence_is_valid = result.evidence in cv_text

        skill_aliases = {
            "inglés": ["English", "inglés"]
        }

        terms = skill_aliases.get(
            result.skill.lower(),
            [result.skill]
        )

        skill_is_in_evidence = any(
            re.search(
                rf"(?<!\w){re.escape(term)}(?!\w)",
                result.evidence,
                re.IGNORECASE
            )
            for term in terms
        )

        if not evidence_is_valid or not skill_is_in_evidence:
            result.met = False
            result.evidence = ""

    return result

def skill_in_cv_skills_section(skill, cv_text):

    lines = cv_text.splitlines()
    in_skills_section = False

    for line in lines:

        if line.strip().lower() == "skills":
            in_skills_section = True
            continue

        if in_skills_section and line.strip().lower() in {
            "projects", "experience", "education", "languages"
        }:
            break

        if in_skills_section:
            pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"

            if re.search(pattern, line, re.IGNORECASE):
                return True

    return False
    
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

cv_dir = DATA / "cvs"

cv_texts = {
    path.stem: path.read_text(encoding="utf-8")
    for path in cv_dir.glob("*.txt")
}

profiles = {}

for cv_name, cv_text in cv_texts.items():
    print(f"\nProcessing: {cv_name}")

    profile = extract_profile(cv_text)

    if profile:
        profiles[cv_name] = profile
        print(profile)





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


# print("\nINVENTED FIELDS CHECK")

# total_invented_fields = 0

# for filename, job in extracted_jobs.items():

#     ad_text = job_ads[filename]

#     invented = check_invented_fields(job, ad_text)

#     total_invented_fields += len(invented)

#     print(f"\n{filename}")
#     print("Invented fields:", invented)

# print("\nTotal invented fields:", total_invented_fields)


def match(job, cv_text):

    results = []

    for skill in job.must_have:

        alternatives = skill.split(" or ")

        matched = None

        for alternative in alternatives:

            # Special handling for English / inglés
            if alternative.lower() == "inglés":

                english_pattern = r"(?<!\w)English(?!\w)"

                english_match = re.search(
                    english_pattern,
                    cv_text,
                    re.IGNORECASE
                )

                if english_match:
                    matched = SkillMatch(
                        skill=alternative,
                        met=True,
                        evidence=english_match.group(0)
                    )

                    break

                continue

            result = check_skill(alternative, cv_text)

            if skill_in_cv_skills_section(alternative, cv_text):
                result = SkillMatch(
                    skill=alternative,
                    met=True,
                    evidence=alternative
                )

            checked_result = validate_evidence(result, cv_text)

            if checked_result and checked_result.met:
                matched = checked_result
                break

        if matched:
            results.append(
                SkillMatch(
                    skill=skill,
                    met=True,
                    evidence=matched.evidence
                )
            )

        else:
            results.append(
                SkillMatch(
                    skill=skill,
                    met=False,
                    evidence=""
                )
            )

    return results

def calculate_match_score(results):

    total_requirements = len(results)

    if total_requirements == 0:
        return 0.0

    requirements_met = sum(
        1 for result in results if result.met
    )

    score = (requirements_met / total_requirements) * 100

    return round(score, 2)

def rank_jobs(cv_name, all_matches, extracted_jobs, top_n=3):

    ranking = []

    for job_name, job in extracted_jobs.items():

        results = all_matches.get((cv_name, job_name), [])

        score = calculate_match_score(results)

        ranking.append({
            "job_name": job_name,
            "title": job.title,
            "company": job.company,
            "score": score,
            "results": results
        })

    ranking.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    print(f"\n{'=' * 60}")
    print(f"RANKING: {cv_name}")
    print(f"{'=' * 60}")

    for position, item in enumerate(ranking, start=1):

        print(
            f"{position}. {item['title']} "
            f"at {item['company']} "
            f"| Score: {item['score']}%"
        )

    print(f"\n{'=' * 60}")
    print(f"TOP {top_n}: {cv_name}")
    print(f"{'=' * 60}")

    for position, item in enumerate(ranking[:top_n], start=1):

        print(
            f"\n{position}. {item['title']} "
            f"| Score: {item['score']}%"
        )

        for result in item["results"]:

            status = "MET" if result.met else "NOT MET"

            print(
                f"  - {result.skill}: {status}"
                f" | Evidence: {result.evidence}"
            )

    return ranking

# job = extracted_jobs["01_greenleaf_junior_python.txt"]
# cv_text = cv_texts["sam_rivera"]

# print("\nSKILL MATCH TEST — GREENLEAF + SAM")

# results = match(job, cv_text)

# for result in results:
#     print(result)

# job_name = "03_cobalt_senior_backend.txt"

# job = extract_job(job_ads[job_name])

# if job:
#     extracted_jobs[job_name] = job
#     print(job.must_have)

# STEP 6 — Match all jobs against both CVs


# for cv_name, cv_text in cv_texts.items():

#     print(f"\n{'=' * 60}")
#     print(f"CANDIDATE: {cv_name}")
#     print(f"{'=' * 60}")

#     for job_name, job in extracted_jobs.items():

#         if job is None:
#             continue

#         print(f"\nJob: {job.title}")

#         results = match(job, cv_text)

#         all_matches[(cv_name, job_name)] = results

#         for result in results:

#             print(
#                 f"{result.skill}: "
#                 f"{result.met} | "
#                 f"Evidence: {result.evidence}"
#             )





# job = extracted_jobs["08_orbit_python_junior_es.txt"]

# for cv_name, cv_text in cv_texts.items():

#     print(f"\nCandidate: {cv_name}")

#     results = match(job, cv_text)

#     for result in results:
#         print(
#             f"{result.skill}: "
#             f"{result.met} | "
#             f"Evidence: {result.evidence}"
#         )

# STEP 6 — Match all jobs against both CVs

all_matches = {}

for cv_name, cv_text in cv_texts.items():

    print(f"\n{'=' * 60}")
    print(f"CANDIDATE: {cv_name}")
    print(f"{'=' * 60}")

    for job_name, job in extracted_jobs.items():

        if job is None:
            continue

        print(f"\nJob: {job.title}")

        results = match(job, cv_text)

        all_matches[(cv_name, job_name)] = results

        for result in results:
            print(
                f"{result.skill}: "
                f"{result.met} | "
                f"Evidence: {result.evidence}"
            )


# STEP 7 — Calculate scores and rank jobs

jordan_ranking = rank_jobs(
    "jordan_lee",
    all_matches,
    extracted_jobs
)

sam_ranking = rank_jobs(
    "sam_rivera",
    all_matches,
    extracted_jobs
)
