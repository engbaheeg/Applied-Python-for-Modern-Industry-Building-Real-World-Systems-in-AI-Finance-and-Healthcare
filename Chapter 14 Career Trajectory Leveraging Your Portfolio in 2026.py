
# =========================
# Section 14.2: Navigating Technical Interviews in Specialized Sectors
# =========================
# During an interview, frame your verbal response like a well-documented function
def explain_technical_decision(problem_statement):
    """
    Demonstrates deep domain knowledge alongside technical execution.
    """
    constraint = "In finance, executing a RAG pipeline on earnings reports requires zero hallucinations."
    action = "I implemented strict system prompts and temperature controls to force exact-text citation."
    validation = "I then built a CI/CD pipeline that tested the agent against 50 known edge cases before deployment."
    
    return f"{constraint} {action} {validation}"

# =========================
# Section 14.3: Contributing to Open-Source Industrial Projects
# =========================
### PR: Add explicit timeout handling to external HL7 API calls

**Description:**
This PR addresses Issue #402. Previously, the data ingestion pipeline lacked explicit timeouts when polling the external hospital telemetry API, causing silent thread blocking during network degradation.

**Changes Made:**
* Implemented a 5-second timeout on the `requests.get()` method in `ingest_telemetry.py`.
* Added a robust `try/except` block to catch `requests.exceptions.Timeout`.
* Wrote two new unit tests in `test_ingestion.py` to mock network delays and verify the fallback logic.

**Testing:**
Run `pytest tests/test_ingestion.py -v`. All tests pass locally.
