from sqlalchemy.orm import Session
from models.quality_inspection import QualityInspection
from models.quality_result import QualityResult
from models.master_defect_code import MasterDefectCode
from models.equipment_sensor_data import Equipment
from datetime import datetime
from fastapi import Request

import pandas as pd
import tensorflow as tf
from tensorflow import keras
from sklearn.metrics import mean_absolute_error

def create_equipment_sensor_data(request: Request, db: Session, data:dict):
    # 센서 데이터 등록
    
    sensor_data = Equipment(
        equipment_id=data['equipment_id'],
        timestamp=data['timestamp'],
        temperature=data['temperature'],
        vibration=data['vibration'],
        current=data['current'],
        rpm=data['rpm'],
        pressure=data['pressure'],
        status=0
    )
    new_sensor_data = predict_anomaly(request, sensor_data)
    
    db.add(new_sensor_data)
    db.commit()
    db.refresh(new_sensor_data)
    return new_sensor_data

def predict_anomaly(request: Request, sensor_data: Equipment):
    #센서 데이터로 장비 이상 감지 예측
    
    #모델, 스케일러 로드
    model = request.app.state.ai_models["dnn_sensor_anomaly_detection_model"]
    scaler = request.app.state.ai_models["dnn_sensor_anomaly_detection_scaler"]
    
    df = pd.DataFrame([{
        "temperature": sensor_data.temperature,
        "vibration": sensor_data.vibration,
        "current": sensor_data.current,
        "rpm": sensor_data.rpm,
        "pressure": sensor_data.pressure,
    }])
    
    #예측에 사용할 특징 선택
    features = ["temperature", "vibration", "current", "rpm", "pressure"]
    df_features = df[features].values
    
    #정규화
    features_scaled = scaler.transform(df_features)
    
    # 예측
    pred = model.predict(features_scaled)
    loss = mean_absolute_error(pred, features_scaled)
    threshold = 0.4353479206647769 # 사전에 정의된 임계값
    
    status = loss > threshold
    sensor_data.status = int(status)  # 0: 정상, 1: 이상

    print(pred, loss, threshold, sensor_data.status)
        
    return sensor_data
    
    
    