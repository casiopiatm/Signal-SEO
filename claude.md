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



● 📋 Signal SEO 프로젝트 - 세션 전체 요약

  🎯 이번 세션의 핵심 목표

  Google Search Console 통합이 권한 문제로 막혀서, 차별화 전략(Differentiation Strategy) 으로 방향 전환 → 트렌드 기반
   SEO 전략 플랫폼 구축

  ---
  📂 1. 프로젝트 구조

  기존 기능 (이미 동작 중)

  ✅ 사용자 인증 (/api/auth/login, /api/auth/register)
  ✅ 프로젝트 관리 (/api/projects)
  ✅ 웹 크롤링 (/api/crawls)
  ✅ SEO 이슈 탐지 (/api/issues)
  ✅ AI 추천 (Gemini API 기반)
  ✅ 네이버 데이터랩 트렌드 분석 (/api/naver)
  ❌ Google Search Console (권한 문제로 보류)

  신규 추가된 기능 (이번 세션)

  🆕 Strategy 메뉴 + TrendMatcher 기능
  🆕 구글 트렌드 API 통합
  🆕 프론트엔드 CSS 스타일 통일

  ---
  🛠️ 2. 구현된 내용 (상세)

  A. 백엔드 (Backend)

  1) Strategy Router 생성

  파일: /app/routers/strategy.py엔드포인트: GET /api/strategy/trend-matcher/{project_id}

  기능:
  - 프로젝트의 최신 크롤링 데이터 조회
  - 네이버 데이터랩 API로 키워드 트렌드 조회
  - 크롤링한 페이지 vs 트렌드 키워드 매칭 분석
    - Title에 키워드 있으면 +3점
    - H1에 키워드 있으면 +2점
    - Meta Description에 키워드 있으면 +1점
  - Missing Opportunities: 사이트에 없는 트렌드 키워드 식별
  - Recommendations: AI 기반 콘텐츠 전략 제안

  알고리즘:
  for keyword in trending_keywords:
      for page in crawled_pages:
          if keyword in page.title:
              score += 3
          if keyword in page.h1_tags:
              score += 2
          if keyword in page.meta_description:
              score += 1

      if no_matching_pages:
          → "이 키워드를 다루는 페이지가 없습니다"
          → "새 페이지 작성 추천"

  버그 수정:
  - ❌ NaverDataLabAPI → ✅ NaverDatalabAPI (오타 수정)
  - ❌ get_search_trend() → ✅ await get_search_trends() (메서드명 + async)
  - ❌ page.h1 → ✅ page.h1_tags (DB 스키마 확인 후 수정)

  ---
  2) 구글 트렌드 서비스 추가

  파일:
  - /app/services/google_trends.py (신규)
  - /app/routers/google_trends.py (신규)

  설치된 라이브러리: pytrends, pandas, numpy, lxml

  엔드포인트:
  POST /api/google-trends/interest-over-time      # 시간별 관심도
  POST /api/google-trends/interest-by-region      # 지역별 관심도
  POST /api/google-trends/related-queries         # 연관 검색어
  GET  /api/google-trends/trending-searches       # 실시간 인기 검색어
  GET  /api/google-trends/trend-analysis/{id}     # 프로젝트별 분석

  특징:
  - 비공식 API (pytrends 라이브러리 사용)
  - ThreadPoolExecutor로 async 처리 (blocking I/O 회피)
  - 한국 시장 지원 (hl='ko', tz=540, geo='KR')

  ---
  3) main.py 라우터 등록

  from app.routers import google_auth, ai_recommendations, naver_trends, google_trends, strategy

  app.include_router(google_trends.router)  # 신규
  app.include_router(strategy.router)       # 신규

  ---
  B. 프론트엔드 (Frontend)

  1) Strategy 페이지 생성

  파일: /frontend/src/pages/Strategy.tsx

  UI 구성:
  ┌─────────────────────────────────────────┐
  │  🎯 SEO Strategy                        │
  │  트렌드 기반 SEO 전략 수립               │
  ├─────────────────────────────────────────┤
  │ [프로젝트 선택] [키워드 입력]  [🔍 분석] │
  ├─────────────────────────────────────────┤
  │ 📈 트렌딩 키워드                         │
  │ ┌─────┬─────┬─────┐                     │
  │ │ SEO │마케팅│ AI  │ (상승/하락 표시)   │
  │ └─────┴─────┴─────┘                     │
  ├─────────────────────────────────────────┤
  │ ✅ 매칭된 페이지 (15개)                  │
  │ ┌────────────────────────────┐          │
  │ │ 키워드 │ 페이지 │ 점수 │      │          │
  │ │  SEO   │ /blog │  5   │      │          │
  │ └────────────────────────────┘          │
  ├─────────────────────────────────────────┤
  │ ⚠️ 놓친 기회 (3개)                       │
  │ "AI SEO" 키워드를 다루는 페이지 없음     │
  ├─────────────────────────────────────────┤
  │ 💡 추천 액션 (5개)                       │
  │ "AI SEO" 키워드 새 페이지 작성 추천      │
  └─────────────────────────────────────────┘

  스타일 개선:
  - ❌ Before: 인라인 스타일 + 불일치한 디자인
  - ✅ After: Confluence CSS 클래스 사용
    - confluence-card
    - confluence-card-header
    - confluence-card-title
    - confluence-btn confluence-btn-primary
    - confluence-badge

  ---
  2) Layout 사이드바 메뉴 추가

  파일: /frontend/src/components/Layout.tsx

  <Link to="/strategy" className="confluence-sidebar-item">
    <Target size={20} />
    <span>Strategy</span>
  </Link>

  메뉴 구조:
  🏠 Dashboard
  📁 Projects
  📈 Trend Analysis
  🎯 Strategy        ← 신규 추가
  ⚙️  Settings
  🚪 Logout

  ---
  3) App.tsx 라우팅 추가

  파일: /frontend/src/App.tsx

  <Route path="/strategy" element={
    <PrivateRoute>
      <Layout><Strategy /></Layout>
    </PrivateRoute>
  } />

  ---
  🔍 3. API 키 & 설정 확인

  네이버 데이터랩 API

  NAVER_CLIENT_ID=jIieaAm7Yuy2ZcaJ18R9
  NAVER_CLIENT_SECRET=PcQuPMKVpV
  상태: ✅ 정상 작동 (테스트 완료)
  테스트 결과:
  curl "https://openapi.naver.com/v1/datalab/search" \
    -H "X-Naver-Client-Id: jIieaAm7Yuy2ZcaJ18R9" \
    -H "X-Naver-Client-Secret: PcQuPMKVpV"

  → 200 OK (2025년 SEO 키워드 트렌드 데이터 수신)

  구글 트렌드

  - API 키 불필요 (pytrends는 Google의 비공식 스크래핑 라이브러리)
  - 제한사항: Rate limiting 가능, 구글이 차단할 수 있음

  ---
  ⚠️ 4. 발견된 문제점 & 해결

  문제 1: Google Search Console 권한 에러

  HttpError 403: User does not have sufficient permission for site
  원인: 사용자가 해당 사이트의 소유자가 아님해결: 기능 보류 → 대신 트렌드 기반 전략으로 전환

  ---
  문제 2: Import 에러

  ImportError: cannot import name 'NaverDataLabAPI'
  NameError: name 'NaverDataLabAPI' is not defined
  원인: 클래스명 오타 (NaverDataLabAPI vs NaverDatalabAPI)해결: 정확한 클래스명으로 수정 + IDE 확인

  ---
  문제 3: Page 모델 속성 에러

  AttributeError: 'Page' object has no attribute 'h1'
  원인: DB에는 h1_tags (배열)인데 코드에서 page.h1 접근해결:
  # Before
  h1_lower = (page.h1 or '').lower()

  # After
  h1_text = ' '.join(page.h1_tags or [])
  h1_lower = h1_text.lower()

  ---
  문제 4: 동기 함수를 비동기로 호출

  # Before
  trend_data = naver_api.get_search_trend(...)  # ❌

  # After
  trend_data = await naver_api.get_search_trends(...)  # ✅

  ---
  💡 5. 현재 시스템의 강점과 약점

  ✅ 강점

  1. 완전 자동화된 크롤링 - 사이트 전체 SEO 분석 자동화
  2. 네이버 데이터랩 공식 API - 안정적인 한국 시장 트렌드 데이터
  3. AI 추천 시스템 - Gemini 기반 콘텐츠 전략 제안
  4. 트렌드 매칭 알고리즘 - 사이트 콘텐츠와 트렌드 키워드 자동 매칭

  ❌ 약점 (현재 문제점)

  1. 데이터만 나열, 실행 가능한 액션 없음
    - "SEO 키워드 트렌드 상승" → 그래서 뭘 해야 하는데?
    - 사용자가 직접 해석하고 계획 세워야 함
  2. 실질적 가치 불명확
    - 경쟁사 대비 내 위치?
    - 어떤 페이지를 먼저 만들어야?
    - 예상 트래픽 증가량?
  3. 구글 트렌드 불안정
    - 비공식 API라 차단 가능
    - Rate limiting
  4. Google Search Console 못 씀
    - 실제 검색 순위 데이터 없음
    - 권한 문제로 사용 불가

  ---
  🚀 6. 개선 방향 제안

  Option A: AI 기반 실행 가능한 TODO 리스트 생성

  현재:
  📊 "SEO" 키워드 상승 중 (트렌드: 95%)

  개선안:
  📋 이번 주 해야 할 일
    ☐ 긴급: "SEO 최적화" 페이지 작성 (검색량 300% 증가)
    ☐ 중요: /about 페이지 title에 "웹 개발" 추가
    ☐ 추천: 블로그 3개 작성 ("마케팅 자동화", "AI SEO", "트렌드 분석")

  예상 효과: 월 방문자 +2,500명 증가

  Option B: 경쟁사 키워드 갭 분석

  📊 경쟁사 vs 내 사이트
  ━━━━━━━━━━━━━━━━━━
  경쟁사 A는 "AI 마케팅" 키워드로 10개 페이지
  당신은 0개

  → 기회: 이 키워드로 콘텐츠 만들면 시장 진입 가능

  Option C: 자동 메타 태그 최적화 제안

  /blog/seo-guide 페이지
  ━━━━━━━━━━━━━━━━━━
  현재 title: "SEO 가이드"
  추천 title: "SEO 최적화 가이드 2025 | AI 기반 전략"
                  ↑ 트렌드 키워드 삽입

  예상 효과: CTR +15% 증가

  Option D: 월별 콘텐츠 캘린더 자동 생성

  📅 9월 콘텐츠 계획
  ━━━━━━━━━━━━━━━━━━
  9월 1주: "추석 마케팅" (검색량 급상승 예상)
  9월 2주: "가을 SEO 트렌드"
  9월 3주: "연말 준비 가이드"

  ---
  📁 7. 변경된 파일 목록

  백엔드

  ✏️  app/routers/strategy.py           (신규 - TrendMatcher)
  ✏️  app/services/google_trends.py     (신규 - 구글 트렌드 API)
  ✏️  app/routers/google_trends.py      (신규 - 구글 트렌드 라우터)
  ✏️  app/main.py                        (수정 - 라우터 등록)
  📖 app/models/page.py                 (확인 - h1_tags 스키마)

  프론트엔드

  ✏️  frontend/src/pages/Strategy.tsx       (신규 - Strategy 페이지)
  ✏️  frontend/src/components/Layout.tsx    (수정 - 메뉴 추가)
  ✏️  frontend/src/App.tsx                  (수정 - 라우팅 추가)

  의존성

  ✏️  requirements.txt (암묵적 추가)
     - pytrends==4.9.2
     - pandas==2.3.2
     - numpy==2.3.3
     - lxml==6.0.2

  ---
  🎯 8. 다음 단계 결정 필요

  질문 1: 트렌드 데이터로 실행 가능한 TODO 리스트를 생성할까요?
  - AI가 "9월에 '추석 마케팅' 페이지 만들어라" 같은 구체적 지시

  질문 2: 경쟁사 분석 기능을 추가할까요?
  - 경쟁사 URL 입력 → 크롤링 → 키워드 갭 분석

  질문 3: 자동 메타 태그 최적화 제안 기능?
  - 기존 페이지 title/description에 트렌드 키워드 자동 삽입 제안

  질문 4: 현재 Strategy 페이지를 프로덕션 레벨로 완성?
  - 더 나은 UX/UI
  - 차트 추가
  - 필터링 기능

  ---
  📊 9. 현재 시스템 아키텍처

  ┌─────────────────────────────────────────────────┐
  │          React Frontend (Port 3000)             │
  │  ┌──────────┬──────────┬──────────┬──────────┐ │
  │  │Dashboard │ Projects │  Trends  │ Strategy │ │
  │  └──────────┴──────────┴──────────┴──────────┘ │
  └─────────────────┬───────────────────────────────┘
                    │ HTTP/REST
  ┌─────────────────▼───────────────────────────────┐
  │        FastAPI Backend (Port 8000)              │
  │  ┌──────────────────────────────────────────┐  │
  │  │  /api/auth, /api/projects, /api/crawls  │  │
  │  │  /api/strategy, /api/naver, /api/google │  │
  │  └──────────────────────────────────────────┘  │
  └────┬────────┬────────┬────────────┬────────────┘
       │        │        │            │
       ▼        ▼        ▼            ▼
  ┌─────────┐ ┌──────┐ ┌───────────┐ ┌─────────┐
  │PostgreSQL│ │Gemini│ │Naver      │ │Google   │
  │(DB)     │ │ AI   │ │Datalab    │ │Trends   │
  └─────────┘ └──────┘ └───────────┘ └─────────┘

  ---
  ⚡ 10. 성능 & 제약사항

  네이버 데이터랩

  - ✅ 공식 API
  - ✅ 월 1,000회 무료
  - ✅ 안정적
  - ⚠️  한국 시장만 지원

  구글 트렌드

  - ⚠️  비공식 API
  - ⚠️  Rate limiting 있음
  - ⚠️  구글이 차단 가능
  - ✅ 글로벌 데이터

  크롤링 성능

  - 페이지당 1~3초
  - 최대 페이지: 프로젝트 설정에 따름
  - 동시 실행: 비동기 처리

  ---
  🔑 핵심 요약

  1. Google Search Console 포기 → 트렌드 기반 전략으로 피벗
  2. Strategy 메뉴 신규 추가 - TrendMatcher 기능
  3. 구글 트렌드 API 통합 - 글로벌 데이터 추가
  4. 프론트엔드 CSS 통일 - Confluence 디자인 시스템
  5. 문제: 데이터만 보여주고 실행 가능한 액션이 없음
  6. 제안: AI 기반 TODO 리스트 생성 또는 경쟁사 분석 추가