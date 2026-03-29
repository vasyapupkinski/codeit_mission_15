from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import os

# 1. FastAPI 앱 인스턴스 생성
app = FastAPI(
    title="Student Performance Prediction API",
    description="Dockerized FastAPI Service for predicting student performance index.",
    version="1.0.0"
)

# 2. 입출력 데이터 모델링 (Pydantic)
class StudentData(BaseModel):
    hours_studied: int
    previous_scores: int
    extracurricular_activities: str  # "Yes" or "No"
    sleep_hours: int
    sample_question_papers_practiced: int

class PredictionResponse(BaseModel):
    performance_index: float

# 3. 모델 로드 경로 설정 (Shared Volume)
# Docker Compose에서 /app/shared 에 모델을 마운트한다고 가정
MODEL_PATH = "/app/shared/model.pkl"

def get_model():
    if not os.path.exists(MODEL_PATH):
        return None
    return joblib.load(MODEL_PATH)

# 4. 엔드포인트 구현
@app.get("/")
def read_root():
    return {"message": "Welcome to Student Performance Prediction API (FastAPI)"}

@app.get("/health")
def health_check():
    model = get_model()
    if model:
        return {"status": "healthy", "model_loaded": True}
    else:
        return {"status": "unhealthy", "model_loaded": False, "reason": "model.pkl not found in shared volume"}

@app.post("/predict", response_model=PredictionResponse)
def predict(data: StudentData):
    model = get_model()
    if not model:
        raise HTTPException(status_code=503, detail="Model not loaded. Check shared volume.")

    # 전처리 (연구자 1의 전처리 로직과 일치시킴: Yes -> 1, No -> 0)
    activity_map = {"Yes": 1, "No": 0}
    activity_encoded = activity_map.get(data.extracurricular_activities)
    
    if activity_encoded is None:
        raise HTTPException(status_code=400, detail="extracurricular_activities must be 'Yes' or 'No'")

    # 모델 입력을 위해 DataFrame 구성 (Feature 순서 주의)
    # Researcher 1 기준: Hours Studied, Previous Scores, Extracurricular Activities, Sleep Hours, Sample Question Papers Practiced
    input_df = pd.DataFrame([[
        data.hours_studied,
        data.previous_scores,
        activity_encoded,
        data.sleep_hours,
        data.sample_question_papers_practiced
    ]], columns=['Hours Studied', 'Previous Scores', 'Extracurricular Activities', 'Sleep Hours', 'Sample Question Papers Practiced'])

    # 예측 수행
    prediction = model.predict(input_df)[0]

    return {"performance_index": float(prediction)}
