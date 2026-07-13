from pydantic import BaseModel
from datetime import datetime
from typing import List

class HouseFeatures(BaseModel):
    MedInc: float
    HouseAge: float
    AveRooms: float
    AveBedrms: float
    Population: float
    AveOccup: float
    Latitude: float
    Longitude: float

class BatchHouseFeatures(BaseModel):
    inputs: List[HouseFeatures]

class PredictionResponse(BaseModel):
    predicted_price: float

class HistoryResponse(BaseModel):
    id: int
    med_inc: float
    house_age: float
    ave_rooms: float
    predicted_price: float
    timestamp: datetime

    class Config:
        from_attributes = True