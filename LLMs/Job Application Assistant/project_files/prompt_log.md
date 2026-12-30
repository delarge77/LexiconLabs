# Prompt Engineering Log

## Version 1 – Baseline

- **Changes:** Initial extraction prompt.
- **Level accuracy:** 5/10
- **Remote accuracy:** 4/10
- **Must-have skills found:** 33/33

## Version 2 – Improved level classification

- **Changes:** Added explicit rules for identifying junior, mid and senior positions using job titles and experience requirements.
- **Level accuracy:** Pending
- **Remote accuracy:** Not re-evaluated yet
- **Must-have skills found:** Not re-evaluated yet

# Prompt Engineering Log

## Version 1 – Baseline

- **Changes:** Initial extraction prompt.
- **Level accuracy:** 5/10
- **Remote accuracy:** 4/10
- **Must-have skills found:** 33/33

## Version 2 – Improved level classification

- **Changes:** Added explicit rules for identifying junior, mid and senior positions using job titles and experience requirements.
- **Level accuracy:** 9/10
- **Remote accuracy:** 10/10
- **Must-have skills found:** 33/33

## Version 3 – More conservative level classification

- **Changes:** Restricted level classification to explicit job titles or clearly stated experience requirements. Prohibited inferring level from salary, responsibilities, skills or general wording.
- **Level accuracy:** Pending
- **Remote accuracy:** Pending
- **Must-have skills found:** Pending

# Prompt Engineering Log

## Version 1 – Baseline

- Changes: Initial extraction prompt.
- Level accuracy: 5/10
- Remote accuracy: 4/10
- Must-have skills found: 33/33

## Version 2 – Improved level classification

- Changes: Added explicit rules for identifying junior, mid and senior positions using job titles and experience requirements.
- Level accuracy: 9/10
- Remote accuracy: 10/10
- Must-have skills found: 33/33

## Version 3 – More conservative level classification

- Changes: Restricted level classification to explicit job titles or clearly stated experience requirements. Prohibited inferring level from salary, responsibilities, skills or general wording.
- Level accuracy: 7/10
- Remote accuracy: 10/10
- Must-have skills found: 31/33

## Current best prompt

Version 2 is currently the best overall version. Version 3 improved neither level accuracy nor skill coverage. Further improvements should focus on avoiding unsupported inferences while preserving relevant requirements.


## Step 4 — Don't invent what isn't there

### Initial result
The initial extraction produced four suspicious missing-field values:
- Lumen: deadline = `"unknown"`
- Pixelforge: deadline = `"unknown"`
- Solace: salary = `"null"`
- Solace: deadline = `"null"`

These were not confirmed hallucinations, but incorrect representations of missing information.

### Prompt improvement
Updated the prompt to explicitly require JSON `null` when salary or deadline is not stated, rather than the strings `"null"` or `"unknown"`.

Added Python normalization to convert `"null"`, `"unknown"`, `"none"` and empty strings into `None`.

### Final result
- Job ads processed: 10
- Invented salary/deadline fields detected: 0
- Invented must-have skills detected: 0
- Missing salary and deadline values correctly represented as `None`.

### Conclusion
The prompt improvement and Python normalization reduced incorrect missing-field representations. Python validation remains important because the LLM output is not always reliable.

## Step 5 — Turn a CV into a profile

### Initial extraction
Created the Pydantic models `Experience` and `Profile`, and implemented `extract_profile(text)` using Ollama with structured output.

The first extraction missed some details:
- Jordan: Excel proficiency, Python proficiency and education dates/duration.
- Sam: education programme duration.

### Prompt improvements
Updated the prompt to:
- Preserve skill descriptions and proficiency levels.
- Include education dates and course durations.
- Preserve complete education entries.
- Avoid simplifying or omitting relevant details.

### Final result
Successfully extracted both CVs.

**Jordan Lee**
- Name: correct
- Skills: correct
- Experience: correct
- Education: correct

**Sam Rivera**
- Name: correct
- Skills: correct
- Experience: correct
- Education: correct

### Conclusion
The final prompt produced complete profiles matching the information in both CVs, with no identified invented information in the required fields.

## Step 7 — Calculate Match Scores and Rank Jobs

### Objective
Calculate the percentage of must-have requirements met
for each candidate and rank all 10 job advertisements.

### Method
The match score is calculated in Python:

Match Score = (Requirements Met / Total Requirements) * 100

The LLM does not calculate or influence the score.
Only validated matching results are used.

Alternative requirements joined by "or" count as
one requirement.

### Ranking
Jobs are sorted by match score in descending order.
The top three jobs are displayed for each candidate,
including evidence from the CV.

### Limitation
The score measures must-have requirement coverage only.
It does not evaluate overall candidate suitability,
soft skills or the quality of previous experience.