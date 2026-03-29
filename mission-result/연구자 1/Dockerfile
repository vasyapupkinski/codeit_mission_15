# 1. 베이스 이미지 설정 (Python 3.12-slim)
FROM python:3.12-slim

# 2. 작업 디렉토리 설정
WORKDIR /app

# 3. 필수 라이브러리 설치
RUN pip install pandas scikit-learn joblib

# 4. 소스 코드 및 데이터 복사
COPY train_model.py .
COPY csv/ ./csv/

# 5. 실행 명령 - 컨테이너 시작 시 학습 자동 실행
CMD ["python", "train_model.py"]