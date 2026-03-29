import pandas as pd
import numpy as np
import joblib
import os
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# 1. 데이터 로드
print("Data Loading...")
base_dir = os.path.dirname(os.path.abspath(__file__))
train_path = os.path.join(base_dir, 'csv', 'mission15_train.csv')

if not os.path.exists(train_path):
    print(f"Error: 파일을 찾을 수 없음: {train_path}")
    exit(1)

train_df = pd.read_csv(train_path)

# 2. 데이터 전처리
print("Preprocessing...")
train_df = train_df.drop_duplicates()
train_df['Extracurricular Activities'] = train_df['Extracurricular Activities'].map({'Yes': 1, 'No': 0})

# 3. 데이터 분리
X = train_df.drop('Performance Index', axis=1)
y = train_df['Performance Index']

X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. 모델 학습 (회귀 분석)
print("Training Model...")
model = LinearRegression()
model.fit(X_train, y_train)

# 5. 성능 평가 (RMSE)
y_pred = model.predict(X_val)
rmse = np.sqrt(mean_squared_error(y_val, y_pred))
print(f"Model RMSE: {rmse:.4f}")

# 6. 모델 및 아티팩트 저장
output_path = os.path.join(base_dir, 'model.pkl')
joblib.dump(model, output_path)
print(f"Model Saved: {output_path}")