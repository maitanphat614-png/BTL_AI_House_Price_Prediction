from sqlalchemy import Column, Integer, Float, String, DateTime
from datetime import datetime
from .database import Base

class HousePredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Column(Integer, primary_key=True, index=True)
    med_inc = Column(Float)
    house_age = Column(Float)
    ave_rooms = Column(Float)
    ave_bedrms = Column(Float)
    population = Column(Float)
    ave_occup = Column(Float)
    latitude = Column(Float)
    longitude = Column(Float)
    predicted_price = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)