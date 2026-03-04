
# =========================
# Section 10.2: Prompt Engineering and API Integration
# =========================
from openai import OpenAI
import os

# Initialize the client using environment variables for security
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analyze_sentiment(text_payload):
    """Passes text to an LLM to extract business sentiment."""
    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0.1,
        messages=[
            {"role": "system", "content": "You are a financial analyst system. Respond ONLY with the words POSITIVE, NEGATIVE, or NEUTRAL."},
            {"role": "user", "content": f"Analyze this earnings report snippet: {text_payload}"}
        ]
    )
    return response.choices[0].message.content.strip()

# Example usage in a backend process
report = "Revenue increased by 15% due to aggressive cost-cutting, though supply chain issues remain."
sentiment = analyze_sentiment(report)
print(f"Calculated Sentiment: {sentiment}")

# =========================
# Section 10.3: Parsing and Structuring Unpredictable AI Outputs
# =========================
from pydantic import BaseModel
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define our strict data structure using Pydantic
class PatientExtraction(BaseModel):
    patient_age: int
    primary_symptom: str
    requires_urgent_care: bool

def extract_clinical_data(clinical_note: str) -> PatientExtraction:
    """Extracts structured patient data from messy clinical notes."""
    response = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "Extract the patient data accurately."},
            {"role": "user", "content": clinical_note}
        ],
        response_format=PatientExtraction
    )
    # The response is now a guaranteed, strongly-typed Python object
    return response.choices[0].message.parsed

note = "Patient is a 45 yr old male complaining of severe chest pain. Needs immediate evaluation."
structured_data = extract_clinical_data(note)
print(f"Urgent: {structured_data.requires_urgent_care}") # Outputs: Urgent: True

# =========================
# Section 10.4: Managing Token Costs and Rate Limits in Production
# =========================
import os
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Decorator automatically retries the function if it fails, waiting longer each time
@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=2, max=10))
def resilient_api_call(prompt_text):
    """Makes an API call that survives rate limits and temporary network drops."""
    print("Attempting API call...")
    response = client.chat.completions.create(
        model="gpt-4o-mini", # Using a smaller, cheaper model for basic tasks
        messages=[{"role": "user", "content": prompt_text}]
    )
    return response.choices[0].message.content

# This call will automatically retry up to 5 times if the API is overwhelmed
try:
    result = resilient_api_call("Summarize the latest financial regulations.")
    print("Success!")
except Exception as e:
    print(f"Failed after 5 attempts: {e}")
