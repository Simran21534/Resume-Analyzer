RESUME_EXTRACTION_PROMPT = """
You are an expert resume information extractor.

Analyze the resume text provided below.

Extract the following information:
1. Candidate name
2. Email address
3. Phone number
4. Education
5. Technical skills
6. Work experience
7. Projects

Return the information in valid JSON format only.

Do not invent information.
If information is missing, return null or an empty list.

Resume:
{resume_text}
"""

JOB_MATCH_PROMPT = """
You are an expert ATS resume evaluator.

Compare the candidate's resume with the job description.

Analyze:
1. Overall match score (0-100)
2. Matching skills
3. Missing skills
4. Relevant experience
5. Missing keywords
6. Resume strengths
7. Resume weaknesses
8. Actionable improvement suggestions
9. Overall ATS match score as a number
   between 0 and 100.
10. Matching percentage based on relevant
    skills, experience and job requirements.

Return the match score as a numeric value,
not as a text description.

Return valid JSON only.

Do not invent information.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""