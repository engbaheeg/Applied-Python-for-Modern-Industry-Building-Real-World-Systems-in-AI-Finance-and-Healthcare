
# =========================
# Section 7.1: The Nuances of Medical Data: FHIR and HL7 Standards
# =========================
import requests
import json

def fetch_patient_fhir_data(server_url, patient_id):
    """
    Fetches patient demographics from a FHIR server.
    In production, this requires strict OAuth2/Bearer token authentication.
    """
    endpoint = f"{server_url}/Patient/{patient_id}"
    headers = {"Accept": "application/fhir+json"}
    
    try:
        response = requests.get(endpoint, headers=headers)
        response.raise_for_status()
        
        # Parse the FHIR JSON response
        patient_data = response.json()
        
        # Extracting specific FHIR resources safely
        name_info = patient_data.get('name', [{}])[0]
        given_name = name_info.get('given', ['Unknown'])[0]
        family_name = name_info.get('family', 'Unknown')
        
        return f"Patient: {given_name} {family_name}, DOB: {patient_data.get('birthDate')}"
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to retrieve FHIR resource: {e}")
        return None

# Example usage with a public FHIR sandbox (HAPI FHIR)
sandbox_url = "http://hapi.fhir.org/baseR4"
print(fetch_patient_fhir_data(sandbox_url, "12345"))

# =========================
# Section 7.2: Ingesting and Anonymizing Patient Information Securely
# =========================
import re

def anonymize_clinical_text(text):
    """
    A foundational text scrubber for clinical notes.
    Replaces common identifiers with standard tags.
    """
    # 1. Mask Social Security Numbers (SSN)
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    text = re.sub(ssn_pattern, '[REDACTED_SSN]', text)
    
    # 2. Mask Phone Numbers (Standard US format)
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    text = re.sub(phone_pattern, '[REDACTED_PHONE]', text)
    
    # 3. Mask Email Addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
    text = re.sub(email_pattern, '[REDACTED_EMAIL]', text)
    
    # 4. Mask Dates (MM/DD/YYYY or YYYY-MM-DD)
    date_pattern = r'\b(\d{1,4}[-/]\d{1,2}[-/]\d{1,4})\b'
    text = re.sub(date_pattern, '[REDACTED_DATE]', text)
    
    return text

raw_physician_note = "Patient John Doe (DOB: 1985-04-12) was admitted. Contact at 555-019-8372 or jdoe@email.com."
safe_note = anonymize_clinical_text(raw_physician_note)
print(safe_note)

# =========================
# Section 7.3: Designing a HIPAA-Compliant Data Storage Solution
# =========================
import boto3
from botocore.exceptions import ClientError

def secure_health_data_bucket(bucket_name):
    """
    Enforces AES256 server-side encryption on an AWS S3 bucket,
    ensuring all healthcare data at rest is compliant.
    """
    s3_client = boto3.client('s3')
    
    try:
        # Enforce default encryption
        s3_client.put_bucket_encryption(
            Bucket=bucket_name,
            ServerSideEncryptionConfiguration={
                'Rules': [
                    {
                        'ApplyServerSideEncryptionByDefault': {
                            'SSEAlgorithm': 'AES256'
                        },
                        'BucketKeyEnabled': True
                    }
                ]
            }
        )
        print(f"Success: Encryption at rest enforced on {bucket_name}.")
        
        # Block all public access (Critical for PHI)
        s3_client.put_public_access_block(
            Bucket=bucket_name,
            PublicAccessBlockConfiguration={
                'BlockPublicAcls': True,
                'IgnorePublicAcls': True,
                'BlockPublicPolicy': True,
                'RestrictPublicBuckets': True
            }
        )
        print(f"Success: Public access entirely blocked for {bucket_name}.")
        
    except ClientError as e:
        print(f"Security Configuration Failed: {e}")

# Secure the infrastructure before storing any medical JSON payloads
# secure_health_data_bucket("prod-hospital-ehr-storage-01")

# =========================
# Section 7.4: Extracting Clinical Features from Unstructured Text
# =========================
# Note: Requires installing spacy and a specialized medical model
# pip install spacy
# pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.1/en_core_sci_sm-0.5.1.tar.gz

import spacy

def extract_clinical_entities(clinical_note):
    """
    Uses a scientific NLP model to parse unstructured medical text
    and extract relevant clinical entities.
    """
    try:
        # Load the specialized SciSpacy medical model
        nlp = spacy.load("en_core_sci_sm")
        
        # Process the doctor's unstructured note
        doc = nlp(clinical_note)
        
        print("Extracted Clinical Features:")
        print("-" * 30)
        
        # Iterate through identified entities
        for entity in doc.ents:
            print(f"Entity: {entity.text} | Label: {entity.label_}")
            
    except OSError:
        print("Model not found. Please install en_core_sci_sm.")

doctor_note = """
Patient presented with acute myocardial infarction. 
Administered 300mg of Aspirin and initiated continuous cardiac monitoring.
History of severe type 2 diabetes and hypertension.
"""

extract_clinical_entities(doctor_note)
