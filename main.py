import os
import json
from dotenv import load_dotenv
from google import genai
from pdf_reader import extract_text_from_pdf
from prompts import RESUME_EXTRACTION_PROMPT, JOB_MATCH_PROMPT
from schemas import ResumeData

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

pdf_path = "sample_resume.pdf"

resume_text = extract_text_from_pdf(pdf_path)
job_description = input(
    "\nPaste the Job Description here:\n"
)

prompt = RESUME_EXTRACTION_PROMPT.format(
    resume_text=resume_text
)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={
        "response_mime_type": "application/json",
        "response_schema": ResumeData,
    }
)

print(json.dumps(json.loads(response.text), indent=4))

match_prompt = JOB_MATCH_PROMPT.format(
    resume_text=resume_text,
    job_description=job_description
)

match_response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=match_prompt
)

print("\n--- ATS JOB MATCH ANALYSIS ---\n")
print(match_response.text)