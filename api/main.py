import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from typing import List, Dict, Any

app = FastAPI(title="NIDS Real-time API")

# Enable CORS for the frontend dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables to hold model and preprocessors
model = None
encoders = None
scaler = None

# In-memory storage for recent traffic logs to serve to the dashboard
MAX_LOGS = 100
traffic_logs = []

class PacketFeatures(BaseModel):
    features: Dict[str, Any]

@app.on_event("startup")
def load_model():
    global model, encoders, scaler
    model_path = "saved_models/rf_model.joblib"
    encoders_path = "saved_models/encoders.joblib"
    scaler_path = "saved_models/scaler.joblib"

    if os.path.exists(model_path):
        model = joblib.load(model_path)
        encoders = joblib.load(encoders_path)
        scaler = joblib.load(scaler_path)
        print("Model and preprocessors loaded successfully.")
    else:
        print("Warning: Models not found. Please run the training script first.")

@app.post("/predict")
def predict(packet: PacketFeatures):
    if model is None:
        raise HTTPException(status_code=500, detail="Model is not loaded")

    try:
        # Convert incoming packet dict to a DataFrame row
        df = pd.DataFrame([packet.features])

        # Ensure correct column order if we know it (using training features)
        # We assume the incoming dict has the right keys
        
        # Preprocess categorical columns
        categorical_cols = ['protocol_type', 'service', 'flag']
        for col in categorical_cols:
            if col in df.columns:
                le = encoders[col]
                # Handle unknown categories by mapping them to 'unknown' class in encoder
                known_classes = set(le.classes_)
                df[col] = df[col].apply(lambda x: x if x in known_classes else 'unknown')
                df[col] = le.transform(df[col].astype(str))

        # Scale features
        df_scaled = scaler.transform(df)

        # Predict
        prediction = model.predict(df_scaled)[0]
        label = "Malicious" if prediction == 1 else "Normal"
        
        # Store in log
        log_entry = {
            "features": packet.features,
            "prediction": label,
            "timestamp": pd.Timestamp.now().isoformat()
        }
        traffic_logs.insert(0, log_entry)
        if len(traffic_logs) > MAX_LOGS:
            traffic_logs.pop()

        return {"prediction": label}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/logs")
def get_logs():
    return {"logs": traffic_logs}

@app.get("/stats")
def get_stats():
    total = len(traffic_logs)
    malicious = sum(1 for log in traffic_logs if log['prediction'] == 'Malicious')
    return {
        "total": total,
        "malicious": malicious,
        "normal": total - malicious
    }
