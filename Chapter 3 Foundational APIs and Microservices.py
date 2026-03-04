
# =========================
# Section 3.1: The Backbone of Industry: REST and FastAPI
# =========================
from fastapi import FastAPI

# Initialize the FastAPI application
app = FastAPI(title="Modern Industry API", version="1.0.0")

@app.get("/api/v1/status")
async def system_status():
    """Returns the operational status of our microservice."""
    return {
        "status": "operational",
        "service": "core-routing",
        "active_connections": 142
    }

# =========================
# Section 3.2: Designing Robust Endpoints for External Consumption
# =========================
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# Define the data contract using Pydantic
class TradeOrder(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=5)
    quantity: int = Field(..., gt=0, description="Number of shares")
    price: float = Field(..., gt=0.0, description="Execution price")

@app.post("/api/v1/trades/execute")
async def execute_trade(order: TradeOrder):
    """Executes a trade only if the input data is perfectly valid."""
    # If the code reaches here, Pydantic has already validated the data
    total_value = order.quantity * order.price
    return {
        "message": f"Successfully executed {order.quantity} shares of {order.ticker}",
        "transaction_value": total_value
    }

# =========================
# Section 3.3: Authentication, Security, and Rate Limiting Basics
# =========================
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader

app = FastAPI()

# Define the security scheme
api_key_header = APIKeyHeader(name="X-API-Key")

# A mock database of valid, secure keys
VALID_API_KEYS = ["sk_live_123456789", "sk_test_987654321"]

def verify_api_key(api_key: str = Security(api_key_header)):
    """Dependency function to validate the provided API key."""
    if api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid or missing API Key")
    return api_key

@app.get("/api/v1/secure-data", dependencies=[Depends(verify_api_key)])
async def get_highly_sensitive_data():
    """This endpoint can only be accessed with a valid API key."""
    return {"message": "Access granted. Here is the sensitive financial model."}

# =========================
# Section 3.4: Containerization: Dockerizing Your First Application
# =========================
# Step 1: Use an official, lightweight Python runtime as a parent image
FROM python:3.11-slim

# Step 2: Set the working directory inside the container
WORKDIR /app

# Step 3: Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Step 4: Copy the rest of your application code
COPY . .

# Step 5: Expose the port the app runs on and start the server
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
