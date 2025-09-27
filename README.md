# Signal - SEO 분석 서비스


웹사이트 URL을 입력받아 자동으로 크롤링하고, SEO 문제점을 분석하여 리포트를 제공하는 서비스입니다.
테스트용 하드코드는 절대로 안되고 하더라도 테스트 후 삭제해야 함.

## 기술 스택

- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **Crawler**: Playwright
- **ORM**: SQLAlchemy 2.0
- **Migration**: Alembic
- **Authentication**: JWT

## 설치 및 실행

### 1. 환경 설정

```bash
cp .env.example .env
```

### 2. Docker로 실행

```bash
docker-compose up -d
```

### 3. 로컬 실행

```bash
# 의존성 설치
pip install -r requirements.txt

# Playwright 브라우저 설치
playwright install chromium

# PostgreSQL 실행 (Docker)
docker-compose up -d db

# 데이터베이스 마이그레이션
alembic upgrade head

# issue_types 시딩
python scripts/seed_data.py

# 서버 실행
uvicorn app.main:app --reload
```

## API 문서

서버 실행 후 접속:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 주요 API 엔드포인트

### 인증
- `POST /api/auth/register` - 회원가입
- `POST /api/auth/login` - 로그인

### 프로젝트
- `POST /api/projects` - 프로젝트 생성
- `GET /api/projects` - 프로젝트 목록
- `GET /api/projects/{id}` - 프로젝트 상세
- `PATCH /api/projects/{id}` - 프로젝트 수정
- `DELETE /api/projects/{id}` - 프로젝트 삭제

### 크롤링
- `POST /api/projects/{id}/crawl` - 크롤링 시작
- `GET /api/crawls/{id}` - 크롤링 상태
- `GET /api/crawls/{id}/report` - 크롤링 리포트

### 이슈
- `GET /api/crawls/{id}/issues` - 이슈 목록
- `PATCH /api/issues/{id}` - 이슈 상태 변경

## 프로젝트 구조

```
signal-seo/
├── app/
│   ├── main.py              # FastAPI 앱
│   ├── config.py            # 설정
│   ├── database.py          # DB 연결
│   ├── models/              # SQLAlchemy 모델
│   ├── schemas/             # Pydantic 스키마
│   ├── api/                 # API 라우터
│   ├── services/            # 비즈니스 로직
│   └── core/                # 유틸리티
├── alembic/                 # 마이그레이션
├── scripts/                 # 유틸리티 스크립트
└── tests/                   # 테스트
```

## 개발 상태

✅ 프로젝트 구조 생성
✅ DB 모델 및 마이그레이션
✅ Pydantic 스키마
✅ 인증 시스템
✅ 프로젝트 CRUD API
✅ Playwright 크롤러 엔진
✅ SEO 분석 로직
✅ 크롤링 실행 API
✅ 리포트 및 이슈 관리 API
✅ issue_types 시딩

## 라이선스

MIT