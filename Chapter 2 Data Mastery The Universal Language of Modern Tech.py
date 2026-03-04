
# =========================
# Section 2.1: Beyond Pandas: High-Performance Data Handling
# =========================
import polars as pl

# We use scan_csv to build a lazy computation graph, NOT load the file to memory
query = (
    pl.scan_csv("massive_healthcare_records.csv")
    .filter(pl.col("patient_status") == "discharged")
    .group_by("diagnosis_code")
    .agg([
        pl.col("billing_amount").mean().alias("avg_billing"),
        pl.col("patient_id").count().alias("patient_count")
    ])
    .filter(pl.col("patient_count") > 100)
)

# The computation only happens when we call collect()
optimized_results = query.collect()
print(optimized_results)

# =========================
# Section 2.2: Cleaning and Structuring Messy Real-World Information
# =========================
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional

class TradeRecord(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=5)
    price: float = Field(..., gt=0)
    volume: int = Field(..., gt=0)
    timestamp: datetime
    exchange: Optional[str] = "UNKNOWN"

    @field_validator('ticker')
    def uppercase_ticker(cls, value):
        return value.upper()

# A messy dictionary from an external API
raw_api_data = {
    "ticker": "aapl",
    "price": "150.25", # Notice this is a string
    "volume": 500,
    "timestamp": "2026-10-05T14:30:00Z"
}

# Pydantic validates, coerces the string to a float, and capitalizes the ticker
clean_trade = TradeRecord(**raw_api_data)
print(f"Validated Trade: {clean_trade.ticker} at ${clean_trade.price}")

# =========================
# Section 2.3: Building Scalable ETL Pipelines from Scratch
# =========================
import logging

logging.basicConfig(level=logging.INFO)

class FinancialETLPipeline:
    def __init__(self, source_path: str, db_connection: str):
        self.source_path = source_path
        self.db_connection = db_connection

    def extract(self) -> list:
        logging.info(f"Extracting raw data from {self.source_path}")
        # In a real system, this might be a Polars scan or API call
        return [{"raw_price": "100.5", "id": 1}, {"raw_price": "102.1", "id": 2}]

    def transform(self, raw_data: list) -> list:
        logging.info("Transforming and validating data")
        clean_data = []
        for row in raw_data:
            clean_data.append({"id": row["id"], "price": float(row["raw_price"])})
        return clean_data

    def load(self, clean_data: list):
        logging.info(f"Loading {len(clean_data)} records into {self.db_connection}")
        # Upsert logic goes here to maintain idempotency
        for record in clean_data:
            pass # DB insertion simulation

    def run(self):
        try:
            raw = self.extract()
            clean = self.transform(raw)
            self.load(clean)
            logging.info("Pipeline completed successfully.")
        except Exception as e:
            logging.error(f"Pipeline failed: {str(e)}")

pipeline = FinancialETLPipeline("s3://bucket/data", "postgres://localhost")
pipeline.run()
