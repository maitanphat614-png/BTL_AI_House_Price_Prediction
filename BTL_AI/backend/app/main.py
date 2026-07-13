from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import joblib
import numpy as np
import pandas as pd
import os

from .database import engine, Base, get_db
from .models import HousePredictionHistory
from .schemas import HouseFeatures, BatchHouseFeatures, PredictionResponse, HistoryResponse

# Tạo bảng trong CSDL tự động nếu chưa có
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI House Price Prediction API", version="1.0.0")

# Tải Model Artifacts từ Người 2 bàn giao
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models_artifact/house_model.joblib")
if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
else:
    # Nếu chưa có model thật từ bạn người 2, tạo tạm mô hình Dummy để test hệ thống
    from sklearn.linear_model import LinearRegression
    model = LinearRegression()
    # Giả lập fit nhẹ qua 8 trường dữ liệu
    model.fit(np.random.rand(10, 8), np.random.rand(10) * 5)
    joblib.dump(model, MODEL_PATH)

# 1. Endpoint: /health (Kiểm tra trạng thái)
@app.get("/health", tags=["System"])
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

# 2. Endpoint: /model-info (Thông tin mô hình)
@app.get("/model-info", tags=["System"])
def model_info():
    return {
        "model_name": type(model).__name__,
        "input_features": ["MedInc", "HouseAge", "AveRooms", "AveBedrms", "Population", "AveOccup", "Latitude", "Longitude"],
        "target": "Median House Value (in $100,000s)",
        "framework": "scikit-learn"
    }

# 3. Endpoint cốt lõi: /predict (Dự đoán đơn lẻ & lưu DB)
@app.post("/predict", response_model=PredictionResponse, tags=["ML Prediction"])
def predict_house_price(features: HouseFeatures, db: Session = Depends(get_db)):
    try:
        # Chuyển đổi dữ liệu input sang mảng numpy/dataframe để đưa vào mô hình dự đoán
        input_data = [[
            features.MedInc, features.HouseAge, features.AveRooms, 
            features.AveBedrms, features.Population, features.AveOccup, 
            features.Latitude, features.Longitude
        ]]
        
        # Dự đoán
        prediction = model.predict(input_data)[0]
        
        # Lưu vào Database lịch sử nghiệp vụ
        db_history = HousePredictionHistory(
            med_inc=features.MedInc, house_age=features.HouseAge, ave_rooms=features.AveRooms,
            ave_bedrms=features.AveBedrms, population=features.Population, ave_occup=features.AveOccup,
            latitude=features.Latitude, longitude=features.Longitude,
            predicted_price=float(prediction)
        )
        db.add(db_history)
        db.commit()
        
        return {"predicted_price": float(prediction)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Extra Endpoint: /predict-batch (Phục vụ chức năng upload file CSV)
@app.post("/predict-batch", tags=["ML Prediction"])
def predict_batch(batch_inputs: BatchHouseFeatures, db: Session = Depends(get_db)):
    results = []
    for features in batch_inputs.inputs:
        input_data = [[
            features.MedInc, features.HouseAge, features.AveRooms, 
            features.AveBedrms, features.Population, features.AveOccup, 
            features.Latitude, features.Longitude
        ]]
        pred = model.predict(input_data)[0]
        
        # Lưu vào DB từng bản ghi
        db_history = HousePredictionHistory(
            med_inc=features.MedInc, house_age=features.HouseAge, ave_rooms=features.AveRooms,
            ave_bedrms=features.AveBedrms, population=features.Population, ave_occup=features.AveOccup,
            latitude=features.Latitude, longitude=features.Longitude, predicted_price=float(pred)
        )
        db.add(db_history)
        results.append(float(pred))
    db.commit()
    return {"predictions": results}

# 4. Endpoint: /history (Xem lịch sử dự đoán)
@app.get("/history", response_model=list[HistoryResponse], tags=["Data"])
def get_history(limit: int = 20, db: Session = Depends(get_db)):
    history_records = db.query(HousePredictionHistory).order_by(HousePredictionHistory.id.desc()).limit(limit).all()
    return history_records