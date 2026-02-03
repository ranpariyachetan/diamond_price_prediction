from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
import pickle
import numpy as np
from sklearn.preprocessing import StandardScaler

app = FastAPI(title="Diamond Price Prediction API")

# Load the trained model
try:
    with open('../models/dimond_prediction_rfg.pkl', 'rb') as f:
        model = pickle.load(f)
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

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

def prepare_features(diamond: DiamondData):
    """
    Prepare features in the same format as the training data.
    Feature order: carat_weight, color, length, width, depth, 
                   Fair, Good, Very Good, Excellent, Poor,
                   clarity_FL, clarity_I1, clarity_IF, clarity_SI1, clarity_SI2, 
                   clarity_VS1, clarity_VS2, clarity_VVS1, clarity_VVS2
    """
    # Color encoding (D=0, E=1, F=2, G=3, H=4, I=5, J=6)
    color_map = {'D': 0, 'E': 1, 'F': 2, 'G': 3, 'H': 4, 'I': 5, 'J': 6}
    color_encoded = color_map[diamond.color]
    
    # Cut quality one-hot encoding
    cut_qualities = ['Fair', 'Good', 'Very Good', 'Excellent']
    cut_encoded = [1 if diamond.cut_quality == cq else 0 for cq in cut_qualities]
    
    # Clarity one-hot encoding
    clarities = ['FL', 'I1', 'IF', 'SI1', 'SI2', 'VS1', 'VS2', 'VVS1', 'VVS2']
    clarity_encoded = [1 if diamond.clarity == cl else 0 for cl in clarities]
    
    # Combine all features
    features = [
        diamond.weight,      # carat_weight
        color_encoded,       # color (label encoded)
        diamond.length,      # length
        diamond.width,       # width
        diamond.depth_mm     # depth
    ] + cut_encoded + clarity_encoded
    
    return np.array(features).reshape(1, -1)

@app.get("/")
def read_root():
    return {"message": "Diamond Price Prediction API", "version": "1.0", "model_loaded": model is not None}

@app.post("/diamonds/estimate-price", response_model=PriceEstimate)
def estimate_diamond_price(diamond: DiamondData):
    """
    Estimate the price of a diamond based on its characteristics using a trained Random Forest model.
    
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
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Prepare features
        features = prepare_features(diamond)
        
        # Make prediction
        price = model.predict(features)[0]
        
        # Ensure price is positive
        price = max(0, price)
        
        return PriceEstimate(
            estimated_price=round(price, 2),
            currency="USD"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating price: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)