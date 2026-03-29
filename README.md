# 도커 기반 데이터 사이언스 협업 및 실시간 서빙 아키텍처
> **Mission 15: MLOps Foundation - Docker, FastAPI, Containerization**

본 프로젝트는 두 연구자가 독립된 컨테이너 환경에서 협업하여 모델을 학습시키고, 이를 실시간 REST API로 서빙하는 **End-to-End MLOps 워크플로우**를 구축한 사례 미션 실습입니다.

---

## 프로젝트 개요 및 시나리오

개별적인 개발 환경에서 발생하는 의존성 충돌 문제를 해결하고, 학습된 모델을 실제 서비스에 즉각 배포할 수 있는 인프라를 구축하는 것이 목표입니다.

1.  **[연구자 1] 모델 개발 및 자동화 패키징**
    *   학생 성적 데이터를 분석(EDA)하고 선형 회귀 모델을 학습합니다.
    *   학습 및 모델 추출(`model.pkl`) 과정을 Docker 이미지로 빌드하여 배포 자동화의 기초를 마련합니다.
2.  **[연구자 2] 통합 분석 환경 및 생산 환경 서빙**
    *   `docker-compose`를 통해 분리된 서비스를 오케스트레이션합니다.
    *   **분석용 서비스**: Jupyter Notebook을 통해 모델 성능을 검증합니다.
    *   **서빙용 서비스 (FastAPI)**: 학습된 모델을 로드하여 외부 시스템에서 호출 가능한 고성능 REST API 엔드포인트를 구축합니다.

---

## 시스템 아키텍처 및 저장소 구조

```text
Mission15_MLOps_Foundation/
├── 연구자 1/                # [Model Development Layer]
│   ├── Dockerfile          # 학습 환경 정의서 (Base: Python 3.12-slim)
│   ├── train_model.py      # 데이터 전처리 및 모델 학습 스크립트
│   └── csv/                # 사용 데이터셋 (Train Data)
│
└── 연구자 2/                # [Serving & Collaboration Layer]
    ├── docker-compose.yml  # 서비스 오케스트레이션 (Jupyter + FastAPI)
    ├── Dockerfile.jupyter  # 커스텀 주피터 환경 이미지 (NumPy 2.0 호환)
    ├── Dockerfile.api      # FastAPI 서빙 서버 이미지 (경량화 이미지)
    ├── main.py             # FastAPI 추론 로직 (Pydantic 기반 유효성 검사)
    ├── requirements.txt    # 생산 환경 의존성 (fastapi, uvicorn 등)
    └── shared/             # [Shared Volume] 컨테이너 간 아티팩트 공유 통로
        ├── model.pkl       # (연구자 1로부터 생성 및 전달된 직렬화 모델)
        └── result.csv      # (최종 추론 결과 리포트)
```

---

## 핵심 기술 스택 및 엔지니어링 포인트

| 기술 영역 | 활용 도구 | 핵심 가치 |
| :--- | :--- | :--- |
| **Infrastructure** | **Docker** | 환경 격리(Isolation) 및 이식성 확보 |
| **Orchestration** | **Docker Compose** | 다중 컨테이너 서비스의 일괄 관리 및 네트워크 연결 |
| **Serving** | **FastAPI** | 실시간 예측을 위한 고성능 RESTful 인터페이스 제공 |
| **Validation** | **Pydantic** | 런타임 데이터 검증을 통한 서빙 안정성 강화 |
| **Collaboration** | **Volumes & CP** | 컨테이너 경계를 넘나드는 아티팩트 동기화 전략 |

### 주요 엔지니어링 의사결정
*   **Loose Coupling (느슨한 결합)**: 학습 환경과 서빙 환경을 분리하여 각 단계에 필요한 최소한의 의존성만 유지, 보안 및 이미지 효율성을 최적화했습니다.
*   **Production-Ready Identity**: 단순 노트북 결과 확인을 넘어, 실제 서비스 인프라에 배포 가능한 FastAPI 서버를 통합하여 실무 수준의 배포 역량을 증명합니다.
*   **Data Integrity Logic**: Pydantic 모델을 통해 API 입력값의 무결성을 보장하며, 학습 시 사용된 전처리 로직(Label Encoding 등)을 API 서버 내에 동일하게 구현하여 일관성을 유지했습니다.

---

## 실행 가이드

### 1단계: 모델 학습 및 아티팩트 추출 (연구자 1)
```bash
cd "연구자 1"
docker build -t researcher-1:1.0 .
docker run --name r1-temp researcher-1:1.0
# 생성된 모델을 공유 폴더로 추출
docker cp r1-temp:/app/model.pkl ../연구자\ 2/shared/
```

### 2단계: 실시간 API 서비스 및 Jupyter 분석 환경 가동 (연구자 2)
```bash
cd "연구자 2"
docker-compose up -d --build
```
*   **Jupyter**: `http://localhost:8888` (Token: 1234)
*   **API 서버**: `http://localhost:8000`

---

## API 인터페이스 사양

*   **Endpoint**: `POST /predict`
*   **Description**: 학생 정보를 기반으로 예상 Performance Index를 반환

**Request Sample:**
```json
{
  "hours_studied": 7,
  "previous_scores": 95,
  "extracurricular_activities": "Yes",
  "sleep_hours": 8,
  "sample_question_papers_practiced": 2
}
```

**Response Sample:**
```json
{
  "performance_index": 88.42
}
```

---