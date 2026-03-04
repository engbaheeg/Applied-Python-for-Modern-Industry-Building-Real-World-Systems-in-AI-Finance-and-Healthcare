
# =========================
# Section 6.2: Event-Driven Architecture for Trading Alerts
# =========================
import json
import logging

# Configure basic logging for cloud monitoring
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    """
    Serverless entry point for handling incoming trading alerts.
    Triggered via API Gateway webhook from a market data provider.
    """
    try:
        # Extract the financial payload from the event body
        body = json.loads(event.get('body', '{}'))
        ticker = body.get('ticker')
        price = body.get('price')
        
        logger.info(f"Alert received: {ticker} dropped to ${price}")
        
        # Insert your trading logic or notification system here
        if price and float(price) < 150.00:
            execute_defensive_strategy(ticker)
            
        return {
            'statusCode': 200,
            'body': json.dumps('Alert processed successfully')
        }
        
    except Exception as e:
        logger.error(f"Failed to process alert: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps('Internal server error during alert processing')
        }

def execute_defensive_strategy(ticker):
    # Simulated function to interface with broker API
    logger.info(f"Executing defensive market order for {ticker}")

# =========================
# Section 6.3: Handling Asynchronous Tasks with Celery and Redis
# =========================
from celery import Celery
import time

# Initialize Celery with Redis as both the broker and result backend
app = Celery('finance_tasks', 
             broker='redis://localhost:6379/0',
             backend='redis://localhost:6379/0')

@app.task(bind=True)
def run_monte_carlo_simulation(self, portfolio_id, iterations=100000):
    """
    A computationally heavy task simulating portfolio risk.
    Runs asynchronously so the main API is not blocked.
    """
    print(f"Starting risk simulation for portfolio {portfolio_id}")
    
    # Simulate heavy processing time
    for i in range(10):
        time.sleep(2)  # Simulating complex math
        # Update task state to provide progress to the frontend
        self.update_state(state='PROGRESS', 
                          meta={'current': i * 10, 'total': 100})
                          
    print(f"Simulation complete for {portfolio_id}")
    return {'status': 'success', 'risk_score': 8.4}
