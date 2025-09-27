Signal SEO 분석 서비스 - 프로젝트 문서
📋 목차

프로젝트 개요
기술 스택
시스템 아키텍처
데이터베이스 설계
API 명세
설치 및 실행
테스트 가이드
향후 개발 계획


🎯 프로젝트 개요
서비스 목적
웹사이트의 SEO(검색엔진 최적화) 상태를 자동으로 분석하고, 개선점을 발견하여 사용자에게 제공하는 서비스
핵심 기능

🔍 자동 웹사이트 크롤링: Playwright 기반 동적 콘텐츠 수집
📊 SEO 분석: 10가지 이상의 SEO 규칙 자동 검사
📈 리포트 생성: 심각도별 이슈 분류 및 개선 제안
🔄 반복 분석: 프로젝트별 주기적 분석 지원

주요 장점

확장성: Task Queue 구조로 동시 다중 분석 가능
정확성: JavaScript 렌더링 지원으로 SPA 분석 가능
유연성: 사이트맵 없이도 지능적 페이지 탐색


🛠 기술 스택
Backend
- Framework: FastAPI (Python 3.11+)
- ORM: SQLAlchemy 2.0
- Migration: Alembic
- Authentication: JWT (python-jose)
- Password Hashing: bcrypt
Crawler
- Engine: Playwright
- Parser: BeautifulSoup4
- Async: Python asyncio
Database
- RDBMS: PostgreSQL 15
- Container: Docker + Docker Compose
향후 확장 (Phase 2)
- Task Queue: Celery + Redis
- Monitoring: Sentry
- Deployment: Docker Swarm or Kubernetes

🏗 시스템 아키텍처
디렉토리 구조
signal-seo/
├── app/
│   ├── main.py                 # FastAPI 앱 진입점
│   ├── config.py               # 환경 설정
│   ├── database.py             # DB 연결
│   │
│   ├── models/                 # SQLAlchemy 모델
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── crawl.py
│   │   ├── page.py
│   │   ├── issue.py
│   │   └── issue_type.py
│   │
│   ├── schemas/                # Pydantic 스키마
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── crawl.py
│   │   └── issue.py
│   │
│   ├── api/                    # API 라우터
│   │   ├── auth.py             # 인증
│   │   ├── projects.py         # 프로젝트 관리
│   │   ├── crawls.py           # 크롤링 실행
│   │   └── issues.py           # 이슈 관리
│   │
│   ├── services/               # 비즈니스 로직
│   │   ├── crawler.py          # Playwright 크롤러
│   │   ├── seo_analyzer.py     # SEO 분석 엔진
│   │   └── report_generator.py # 리포트 생성
│   │
│   └── core/                   # 유틸리티
│       ├── security.py         # JWT, 암호화
│       └── dependencies.py     # DI 의존성
│
├── alembic/                    # DB 마이그레이션
├── tests/                      # 테스트 코드
├── docker-compose.yml
├── requirements.txt
└── README.md
실행 흐름
1. 사용자 로그인 → JWT 토큰 발급
2. 프로젝트 생성 → URL 및 크롤링 설정 저장
3. 크롤링 시작 → Background Task 실행
   ├── Playwright로 페이지 방문
   ├── HTML 파싱 및 데이터 추출
   ├── SEO 분석 엔진 실행
   └── DB에 결과 저장
4. 리포트 조회 → 이슈 통계 및 상세 정보 반환

🗄 데이터베이스 설계
ERD 관계도
users (1) ──< (N) projects
projects (1) ──< (N) crawls
crawls (1) ──< (N) pages
pages (1) ──< (N) issues
issues (N) ──> (1) issue_types
테이블 상세
1. users (사용자)
컬럼타입설명idSERIAL PK사용자 IDemailVARCHAR(255) UNIQUE이메일 (로그인 ID)password_hashVARCHAR(255)bcrypt 해시nameVARCHAR(100)사용자 이름planVARCHAR(20)요금제 (free/pro/enterprise)created_atTIMESTAMP생성 시간
2. projects (분석 프로젝트)
컬럼타입설명idSERIAL PK프로젝트 IDuser_idINTEGER FK소유자nameVARCHAR(200)프로젝트 이름domainVARCHAR(255)도메인 (example.com)start_urlTEXT시작 URLmax_pagesINTEGER최대 크롤링 페이지 수max_depthINTEGER크롤링 깊이 제한crawl_frequencyVARCHAR(20)재분석 주기last_crawled_atTIMESTAMP마지막 분석 시간
3. crawls (크롤링 작업)
컬럼타입설명idSERIAL PK작업 IDproject_idINTEGER FK프로젝트statusVARCHAR(20)상태 (pending/running/completed/failed)started_atTIMESTAMP시작 시간completed_atTIMESTAMP완료 시간pages_crawledINTEGER수집된 페이지 수total_issuesINTEGER발견된 이슈 수error_logJSONB에러 로그
4. pages (수집된 페이지)
컬럼타입설명idSERIAL PK페이지 IDcrawl_idINTEGER FK크롤링 작업urlTEXT페이지 URLtitleVARCHAR(500)페이지 제목meta_descriptionTEXT메타 설명h1_tagsTEXT[]H1 태그 배열canonical_urlTEXT표준 URLhas_schema_markupBOOLEAN구조화 데이터 여부load_time_msINTEGER로딩 시간 (ms)is_mobile_friendlyBOOLEAN모바일 친화성total_imagesINTEGER전체 이미지 수images_without_altINTEGERalt 없는 이미지 수status_codeINTEGERHTTP 상태 코드
5. issue_types (SEO 이슈 유형)
컬럼타입설명idSERIAL PK이슈 타입 IDcodeVARCHAR(50) UNIQUE코드 (MISSING_TITLE)categoryVARCHAR(50)카테고리 (meta/content/technical)nameVARCHAR(200)이슈 이름severityVARCHAR(20)심각도 (critical/high/medium/low)fix_suggestionTEXT수정 방법 안내
기본 이슈 타입 10가지:
sql- MISSING_TITLE (critical): 페이지 제목 누락
- MISSING_META_DESC (high): 메타 설명 누락
- DUPLICATE_TITLE (high): 중복 제목
- MISSING_H1 (high): H1 태그 누락
- MULTIPLE_H1 (medium): 중복 H1 태그
- MISSING_ALT (medium): 이미지 alt 누락
- BROKEN_LINK (high): 깨진 링크
- SLOW_LOAD (medium): 느린 로딩 속도
- NO_MOBILE_VIEWPORT (high): viewport meta 누락
- NO_CANONICAL (low): canonical 태그 누락
6. issues (발견된 이슈)
컬럼타입설명idSERIAL PK이슈 IDpage_idINTEGER FK페이지issue_type_idINTEGER FK이슈 타입detailsJSONB추가 상세 정보statusVARCHAR(20)상태 (open/resolved/ignored)resolved_atTIMESTAMP해결 시간

🔌 API 명세
Base URL
http://localhost:8000/api
인증 방식
Authorization: Bearer {JWT_TOKEN}
엔드포인트 목록
🔐 인증 (Authentication)
회원가입
httpPOST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "name": "홍길동"
}

Response 201:
{
  "id": 1,
  "email": "user@example.com",
  "name": "홍길동",
  "plan": "free"
}
로그인
httpPOST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response 200:
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
📁 프로젝트 (Projects)
프로젝트 생성
httpPOST /api/projects
Authorization: Bearer {token}

{
  "name": "내 웹사이트 분석",
  "domain": "example.com",
  "start_url": "https://example.com",
  "max_pages": 50,
  "max_depth": 3
}

Response 201:
{
  "id": 1,
  "name": "내 웹사이트 분석",
  "domain": "example.com",
  "created_at": "2025-09-26T10:00:00"
}
프로젝트 목록 조회
httpGET /api/projects
Authorization: Bearer {token}

Response 200:
[
  {
    "id": 1,
    "name": "내 웹사이트 분석",
    "domain": "example.com",
    "last_crawled_at": "2025-09-26T10:30:00"
  }
]
🕷 크롤링 (Crawls)
크롤링 시작
httpPOST /api/projects/1/crawl
Authorization: Bearer {token}

Response 202:
{
  "crawl_id": 1,
  "status": "running",
  "message": "크롤링이 시작되었습니다"
}
크롤링 상태 확인
httpGET /api/crawls/1
Authorization: Bearer {token}

Response 200:
{
  "id": 1,
  "status": "completed",
  "pages_crawled": 15,
  "total_issues": 23,
  "started_at": "2025-09-26T10:30:00",
  "completed_at": "2025-09-26T10:31:45"
}
리포트 조회
httpGET /api/crawls/1/report
Authorization: Bearer {token}

Response 200:
{
  "crawl_id": 1,
  "status": "completed",
  "pages_crawled": 15,
  "total_issues": 23,
  "issues_by_severity": {
    "critical": 3,
    "high": 8,
    "medium": 10,
    "low": 2
  },
  "top_issues": [
    {
      "type": "MISSING_META_DESC",
      "count": 5,
      "affected_pages": ["/about", "/contact", "/blog", "/services", "/pricing"]
    },
    {
      "type": "MISSING_H1",
      "count": 3,
      "affected_pages": ["/team", "/careers", "/faq"]
    }
  ]
}
🐛 이슈 (Issues)
이슈 목록 조회
httpGET /api/crawls/1/issues?severity=high&category=meta
Authorization: Bearer {token}

Response 200:
[
  {
    "id": 1,
    "page_url": "/about",
    "issue_type": "MISSING_META_DESC",
    "severity": "high",
    "details": {
      "message": "메타 설명이 누락되었습니다"
    },
    "status": "open"
  }
]
이슈 상태 변경
httpPATCH /api/issues/1
Authorization: Bearer {token}

{
  "status": "resolved"
}

Response 200:
{
  "id": 1,
  "status": "resolved",
  "resolved_at": "2025-09-26T11:00:00"
}

🚀 설치 및 실행
사전 요구사항
bash- Docker & Docker Compose
- Python 3.11+ (로컬 개발 시)
1. 프로젝트 클론
bashcd /home/faidems_server/project/
git clone [repository-url] signal-seo
cd signal-seo
2. 환경 변수 설정
bashcp .env.example .env

# .env 파일 수정
DATABASE_URL=postgresql://signal:signal123@db:5432/signal_seo
SECRET_KEY=your-secret-key-here
3. Docker로 실행
bash# 빌드 및 실행
docker-compose up -d

# 로그 확인
docker-compose logs -f api

# Playwright 브라우저 설치 (컨테이너 내부)
docker exec -it signal-seo-api-1 playwright install
4. 데이터베이스 마이그레이션
bashdocker exec -it signal-seo-api-1 alembic upgrade head
5. 실행 확인
✅ API 문서: http://localhost:8000/docs
✅ Health Check: http://localhost:8000/health
✅ PostgreSQL: localhost:5433\




  📊 현재 시스템 분석: 메뉴별 백엔드 API 매핑

  1. Dashboard (/) 메뉴

  목적: 전체 프로젝트 현황 요약

  사용 API:
  - GET /api/projects - 프로젝트 목록
  - GET /api/projects/{id}/latest-crawl - 최근 크롤 정보
  - GET /api/crawls/{crawl_id}/report - 크롤 리포트

  ---
  2. Projects (/projects) 메뉴

  목적: 프로젝트 생성/관리

  사용 API:
  - GET /api/projects - 프로젝트 목록 조회
  - POST /api/projects - 프로젝트 생성
  - GET /api/projects/{id} - 프로젝트 상세
  - PATCH /api/projects/{id} - 프로젝트 수정
  - DELETE /api/projects/{id} - 프로젝트 삭제
  - POST /api/projects/{id}/crawl - 크롤링 시작

  ---
  3. Project Detail (/projects/:id) 메뉴

  목적: 프로젝트별 상세 크롤링 결과

  사용 API:
  - GET /api/projects/{id} - 프로젝트 정보
  - GET /api/crawls/{crawl_id} - 크롤 상태
  - GET /api/crawls/{crawl_id}/report - SEO 리포트
  - GET /api/crawls/{crawl_id}/pages - 페이지 목록
  - GET /api/crawls/{crawl_id}/issues - 이슈 목록
  - GET /api/crawls/{crawl_id}/statistics - 통계
  - PATCH /api/crawls/issues/{issue_id} - 이슈 상태 변경
  - GET /api/ai/seo-recommendations/{project_id} - AI 추천

  ---
  4. Trend Analysis (/trends) 메뉴

  목적: 네이버 트렌드 조회 + Google Search Console

  사용 API:
  - GET /api/naver/trend-analysis/{project_id} - 네이버 트렌드 분석
  - POST /api/naver/search-trends - 검색 트렌드 조회
  - POST /api/naver/shopping-trends - 쇼핑 트렌드 조회
  - GET /api/google/auth/url - Google OAuth URL
  - GET /api/google/search-analytics/{project_id} - GSC 데이터
  - GET /api/google/sites - GSC 사이트 목록

  현재 문제:
  - Google Search Console 기능은 소유권 확인 필요로 보류 중
  - 단순 트렌드 조회만 하고 분석/전략 제안 없음

  ---
  5. Settings (/settings) 메뉴

  목적: 사용자 설정 (현재 미구현)

  사용 API: 없음 (Coming soon)

  ---
  🎯 새로운 Strategy 메뉴 계획

  Strategy (/strategy) 메뉴 - 신규 추가

  목적: TrendMatcher, CompetitorMapper, SEO Action Plan

  필요한 신규 API:

  POST /api/strategy/trend-matcher/{project_id}
  - 네이버 트렌드 키워드 + 크롤링 페이지 매칭
  - Response: 
    {
      trending_keywords: [...],
      matched_pages: [{keyword, page, score}],
      missing_opportunities: [{keyword, reason}],
      recommendations: [{page, add_keywords}]
    }

  POST /api/strategy/competitor-analysis
  - 경쟁사 vs 내 사이트 키워드 비교
  - Request: {project_id, competitor_urls: []}
  - Response: {
      my_keywords: [...],
      competitor_keywords: [...],
      keyword_gap: [...],
      positioning_map: [...]
    }

  GET /api/strategy/action-plan/{project_id}
  - AI 기반 우선순위별 액션 아이템
  - Response: {
      high_priority: [...],
      medium_priority: [...],
      low_priority: [...]
    }

  ---