
# =========================
# 13.1: Writing Unit and Integration Tests for Complex Domains
# =========================
import pytest
from unittest.mock import patch
from your_module import FinancialAgent

@patch('your_module.requests.get')
def test_agent_recommends_buy_on_undervalued_stock(mock_get):
    # Configure our mock to simulate an API response
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "ticker": "TECH",
        "current_price": 95.00,
        "moving_average": 110.00
    }
    
    # Initialize the agent and run the evaluation
    agent = FinancialAgent()
    recommendation = agent.evaluate_stock("TECH")
    
    # Assert the agent's logic handles the data correctly
    assert recommendation.action == "BUY"
    assert recommendation.confidence_score > 0.8
    mock_get.assert_called_once_with("https://api.marketdata.com/TECH")

# =========================
# 13.2: Automating Deployments with GitHub Actions
# =========================
name: Python Enterprise CI

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  build-and-test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python 3.10
      uses: actions/setup-python@v3
      with:
        python-version: "3.10"
        
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install flake8 pytest
        if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
        
    - name: Lint with flake8
      run: |
        # Stop the build if there are Python syntax errors or undefined names
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
        
    - name: Test with pytest
      run: |
        pytest tests/

# =========================
# 13.4: Logging, Observability, and Error Tracking in Production
# =========================
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage()
        }
        # Add dynamic context if present
        if hasattr(record, 'patient_id'):
            log_record['patient_id'] = record.patient_id
            
        return json.dumps(log_record)

logger = logging.getLogger("HealthTechApp")
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# Simulating a production log event
logger.error("Failed to parse EHR document", extra={"patient_id": "PT-9942"})
