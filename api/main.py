from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import random
from typing import Literal

app = FastAPI(title="Diamond Price Prediction API")

# Define request model with validation
class DiamondData(BaseModel):
    weight: float = Field(gt=0, description="Weight in Carat, must be greater than 0")
    cut_quality: Literal['Poor', 'Fair', 'Good', 'Very Good', 'Excellent']
    color: Literal['D', 'E', 'F', 'G', 'H', 'I', 'J']
    clarity: Literal['FL', 'IF', 'VVS1', 'VVS2', 'VS1', 'VS2', 'SI1', 'SI2', 'I1']
    length: float = Field(gt=0, description="Length in mm, must be greater than 0")
    width: float = Field(gt=0, description="Width in mm, must be greater than 0")
    depth_mm: float = Field(gt=0, description="Depth in mm, must be greater than 0")

# Define response model
class PriceEstimate(BaseModel):
    estimated_price: float
    currency: str = "USD"

def calculate_diamond_price():
    """Returns a random float value between 100 and 10000"""
    return random.uniform(100, 10000)

@app.get("/")
def read_root():
    return {"message": "Diamond Price Prediction API", "version": "1.0"}

@app.post("/estimate", response_model=PriceEstimate)
def estimate_diamond_price(diamond: DiamondData):
    """
    Estimate the price of a diamond based on its characteristics.
    
    Parameters:
    - weight: Weight in Carat (must be > 0)
    - cut_quality: Quality of the cut
    - color: Color grade
    - clarity: Clarity grade
    - length: Length in mm (must be > 0)
    - width: Width in mm (must be > 0)
    - depth_mm: Depth in mm (must be > 0)
    
    Returns:
    - estimated_price: Predicted price in USD
    """
    try:
        # Calculate price
        price = calculate_diamond_price()
        
        return PriceEstimate(
            estimated_price=round(price, 2),
            currency="USD"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating price: {str(e)}")