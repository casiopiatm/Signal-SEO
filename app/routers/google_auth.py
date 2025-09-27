"""
Google Search Console OAuth 2.0 인증 라우터
"""

import os
import json
from typing import Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Project, GoogleToken, User
from ..services.google_search_console import GoogleSearchConsoleAPI, SearchConsoleDataProcessor
from ..config import settings
from ..core.dependencies import get_current_user

router = APIRouter(prefix="/api/google", tags=["google-auth"])

# Google OAuth 2.0 클라이언트 설정 (settings에서 로드)
GOOGLE_CLIENT_CONFIG = {
    "web": {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs"
    }
}

@router.get("/auth/url")
async def get_auth_url(
    current_user: User = Depends(get_current_user)
):
    """Google OAuth 2.0 인증 URL 생성"""
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=500,
            detail="Google Client ID가 설정되지 않았습니다"
        )

    api = GoogleSearchConsoleAPI(GOOGLE_CLIENT_CONFIG)

    # 리디렉션 URI 설정
    redirect_uri = "http://localhost:3000/auth/callback"

    # 사용자 ID를 state로 전달
    auth_url = api.get_authorization_url(redirect_uri, state=str(current_user.id))

    return {"auth_url": auth_url, "user_id": current_user.id}

@router.get("/auth/callback", include_in_schema=False)
async def auth_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db)
):
    """OAuth 2.0 콜백 처리"""
    try:
        # state에서 user_id 추출
        user_id = int(state)

        api = GoogleSearchConsoleAPI(GOOGLE_CLIENT_CONFIG)
        redirect_uri = "http://localhost:3000/auth/callback"

        # 인증 코드를 토큰으로 교환
        token_data = api.exchange_code_for_token(code, redirect_uri)

        # 기존 토큰 확인
        existing_token = db.query(GoogleToken).filter(GoogleToken.user_id == user_id).first()

        if existing_token:
            # 토큰 업데이트
            existing_token.access_token = token_data['token']
            existing_token.refresh_token = token_data.get('refresh_token')
            existing_token.token_uri = token_data['token_uri']
            existing_token.client_id = token_data['client_id']
            existing_token.client_secret = token_data['client_secret']
            existing_token.scopes = json.dumps(token_data['scopes'])
            existing_token.updated_at = datetime.now()
        else:
            # 새 토큰 생성
            new_token = GoogleToken(
                user_id=user_id,
                access_token=token_data['token'],
                refresh_token=token_data.get('refresh_token'),
                token_uri=token_data['token_uri'],
                client_id=token_data['client_id'],
                client_secret=token_data['client_secret'],
                scopes=json.dumps(token_data['scopes'])
            )
            db.add(new_token)

        db.commit()

        # 프론트엔드로 리디렉션
        return RedirectResponse(url="http://localhost:3000/trends?auth=success")

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"인증 실패: {str(e)}"
        )

@router.get("/sites")
async def get_sites(db: Session = Depends(get_db)):
    """연결된 Google Search Console 사이트 목록"""
    # 실제로는 저장된 토큰으로 API 호출
    # 여기서는 예시 데이터 반환
    return {
        "sites": [
            {
                "siteUrl": "https://example.com/",
                "permissionLevel": "siteOwner"
            }
        ]
    }

@router.get("/search-analytics/{project_id}")
async def get_search_analytics(
    project_id: int,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """프로젝트의 Google Search Console 데이터 조회"""

    # 프로젝트 정보 조회
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="프로젝트를 찾을 수 없습니다")

    # 사용자의 Google 토큰 조회
    google_token = db.query(GoogleToken).filter(GoogleToken.user_id == current_user.id).first()

    if not google_token:
        raise HTTPException(
            status_code=401,
            detail="Google Search Console 연동이 필요합니다"
        )

    try:
        # Google Search Console API 초기화
        api = GoogleSearchConsoleAPI(GOOGLE_CLIENT_CONFIG)

        # 저장된 토큰으로 인증 설정
        token_data = {
            'token': google_token.access_token,
            'refresh_token': google_token.refresh_token,
            'token_uri': google_token.token_uri,
            'client_id': google_token.client_id,
            'client_secret': google_token.client_secret,
            'scopes': json.loads(google_token.scopes) if google_token.scopes else []
        }
        api.set_credentials(token_data)

        # 사이트 URL 구성
        site_url = project.domain.strip()

        # URL 정규화: protocol 추가 및 trailing slash 확인
        if not site_url.startswith(("http://", "https://")):
            site_url = f"https://{site_url}"

        # trailing slash 추가
        if not site_url.endswith("/"):
            site_url += "/"

        # 상위 쿼리 조회
        top_queries = await api.get_top_queries(site_url, days=days, limit=100)

        # 페이지 성능 조회
        page_performance = await api.get_page_performance(site_url, days=days)

        # 디바이스 성능 조회
        device_performance = await api.get_device_performance(site_url, days=days)

        # 키워드 기회 분석
        processor = SearchConsoleDataProcessor()
        keyword_analysis = processor.analyze_keyword_opportunities(top_queries)

        # 요약 데이터 계산
        summary = {
            "total_clicks": keyword_analysis['total_clicks'],
            "total_impressions": keyword_analysis['total_impressions'],
            "average_ctr": (keyword_analysis['total_clicks'] / keyword_analysis['total_impressions'] * 100) if keyword_analysis['total_impressions'] > 0 else 0,
            "average_position": keyword_analysis['avg_position']
        }

        return {
            "summary": summary,
            "top_queries": top_queries[:20],
            "page_performance": page_performance[:20],
            "device_performance": device_performance,
            "opportunities": {
                "high_impression_low_ctr": keyword_analysis['high_impression_low_ctr'][:10],
                "high_position_low_clicks": keyword_analysis['high_position_low_clicks'][:10]
            }
        }

    except Exception as e:
        import traceback
        error_detail = f"Search Console 데이터 조회 실패: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(
            status_code=500,
            detail=f"Search Console 데이터 조회 실패: {str(e)}"
        )