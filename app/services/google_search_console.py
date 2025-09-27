"""
Google Search Console API 연동 서비스
OAuth 2.0 기반 인증으로 검색 성능 데이터 수집
"""

import os
import json
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import asyncio

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import httplib2

class GoogleSearchConsoleAPI:
    """Google Search Console API 클라이언트"""

    SCOPES = ['https://www.googleapis.com/auth/webmasters.readonly']

    def __init__(self, client_config: Dict[str, Any]):
        """
        초기화
        Args:
            client_config: OAuth 2.0 클라이언트 설정 (JSON 형태)
        """
        self.client_config = client_config
        self.service = None
        self.credentials = None

    def get_authorization_url(self, redirect_uri: str, state: str = None) -> str:
        """
        OAuth 2.0 인증 URL 생성
        Args:
            redirect_uri: 콜백 URL
            state: OAuth state 파라미터
        Returns:
            str: 인증 URL
        """
        flow = Flow.from_client_config(
            self.client_config,
            scopes=self.SCOPES,
            redirect_uri=redirect_uri
        )

        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            state=state
        )

        return auth_url

    def exchange_code_for_token(self, code: str, redirect_uri: str) -> Dict[str, Any]:
        """
        인증 코드를 액세스 토큰으로 교환
        Args:
            code: 인증 코드
            redirect_uri: 콜백 URL
        Returns:
            Dict: 토큰 정보
        """
        flow = Flow.from_client_config(
            self.client_config,
            scopes=self.SCOPES,
            redirect_uri=redirect_uri
        )

        flow.fetch_token(code=code)

        credentials = flow.credentials

        return {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes
        }

    def set_credentials(self, token_data: Dict[str, Any]):
        """
        저장된 토큰으로 인증 설정
        Args:
            token_data: 토큰 정보
        """
        self.credentials = Credentials(
            token=token_data['token'],
            refresh_token=token_data.get('refresh_token'),
            token_uri=token_data['token_uri'],
            client_id=token_data['client_id'],
            client_secret=token_data['client_secret'],
            scopes=token_data['scopes']
        )

        # API 서비스 빌드
        self.service = build('searchconsole', 'v1', credentials=self.credentials)

    async def get_sites(self) -> List[Dict[str, Any]]:
        """
        사용자가 접근 가능한 사이트 목록 조회
        Returns:
            List[Dict]: 사이트 정보 목록
        """
        if not self.service:
            raise ValueError("인증이 필요합니다")

        try:
            result = self.service.sites().list().execute()
            return result.get('siteEntry', [])
        except HttpError as e:
            raise Exception(f"사이트 목록 조회 실패: {e}")

    async def get_search_analytics(
        self,
        site_url: str,
        start_date: str,
        end_date: str,
        dimensions: List[str] = None,
        row_limit: int = 1000
    ) -> Dict[str, Any]:
        """
        검색 분석 데이터 조회
        Args:
            site_url: 사이트 URL (예: https://example.com/)
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            dimensions: 차원 목록 (query, page, country, device, searchAppearance)
            row_limit: 최대 행 수
        Returns:
            Dict: 검색 분석 데이터
        """
        if not self.service:
            raise ValueError("인증이 필요합니다")

        if dimensions is None:
            dimensions = ['query']

        request_body = {
            'startDate': start_date,
            'endDate': end_date,
            'dimensions': dimensions,
            'rowLimit': row_limit
        }

        try:
            result = self.service.searchanalytics().query(
                siteUrl=site_url,
                body=request_body
            ).execute()

            return result
        except HttpError as e:
            raise Exception(f"검색 분석 데이터 조회 실패: {e}")

    async def get_page_performance(
        self,
        site_url: str,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        페이지별 검색 성능 데이터 조회
        Args:
            site_url: 사이트 URL
            days: 조회 기간 (일)
        Returns:
            List[Dict]: 페이지별 성능 데이터
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        result = await self.get_search_analytics(
            site_url=site_url,
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=end_date.strftime('%Y-%m-%d'),
            dimensions=['page'],
            row_limit=1000
        )

        pages = []
        for row in result.get('rows', []):
            pages.append({
                'page': row['keys'][0],
                'clicks': row['clicks'],
                'impressions': row['impressions'],
                'ctr': row['ctr'],
                'position': row['position']
            })

        return pages

    async def get_top_queries(
        self,
        site_url: str,
        days: int = 30,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        상위 검색 쿼리 조회
        Args:
            site_url: 사이트 URL
            days: 조회 기간 (일)
            limit: 최대 결과 수
        Returns:
            List[Dict]: 상위 쿼리 데이터
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        result = await self.get_search_analytics(
            site_url=site_url,
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=end_date.strftime('%Y-%m-%d'),
            dimensions=['query'],
            row_limit=limit
        )

        queries = []
        for row in result.get('rows', []):
            queries.append({
                'query': row['keys'][0],
                'clicks': row['clicks'],
                'impressions': row['impressions'],
                'ctr': row['ctr'],
                'position': row['position']
            })

        return queries

    async def get_device_performance(
        self,
        site_url: str,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        디바이스별 성능 데이터 조회
        Args:
            site_url: 사이트 URL
            days: 조회 기간 (일)
        Returns:
            List[Dict]: 디바이스별 성능 데이터
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        result = await self.get_search_analytics(
            site_url=site_url,
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=end_date.strftime('%Y-%m-%d'),
            dimensions=['device'],
            row_limit=10
        )

        devices = []
        for row in result.get('rows', []):
            devices.append({
                'device': row['keys'][0],
                'clicks': row['clicks'],
                'impressions': row['impressions'],
                'ctr': row['ctr'],
                'position': row['position']
            })

        return devices

class SearchConsoleDataProcessor:
    """Search Console 데이터 처리 및 분석"""

    @staticmethod
    def analyze_keyword_opportunities(
        queries: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        키워드 기회 분석
        Args:
            queries: 쿼리 데이터 목록
        Returns:
            Dict: 분석 결과
        """
        high_impression_low_ctr = []
        high_position_low_clicks = []

        for query in queries:
            # 노출은 많지만 CTR이 낮은 키워드 (개선 기회)
            if query['impressions'] > 100 and query['ctr'] < 0.05:
                high_impression_low_ctr.append(query)

            # 순위는 높지만 클릭이 적은 키워드 (제목 최적화 필요)
            if query['position'] <= 10 and query['clicks'] < query['impressions'] * 0.1:
                high_position_low_clicks.append(query)

        return {
            'high_impression_low_ctr': sorted(
                high_impression_low_ctr,
                key=lambda x: x['impressions'],
                reverse=True
            )[:20],
            'high_position_low_clicks': sorted(
                high_position_low_clicks,
                key=lambda x: x['position']
            )[:20],
            'total_queries': len(queries),
            'avg_position': sum(q['position'] for q in queries) / len(queries) if queries else 0,
            'total_clicks': sum(q['clicks'] for q in queries),
            'total_impressions': sum(q['impressions'] for q in queries)
        }

    @staticmethod
    def analyze_page_performance(
        pages: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        페이지 성능 분석
        Args:
            pages: 페이지 데이터 목록
        Returns:
            Dict: 분석 결과
        """
        underperforming_pages = []
        high_potential_pages = []

        for page in pages:
            # 성과가 저조한 페이지 (노출 대비 클릭 부족)
            if page['impressions'] > 50 and page['ctr'] < 0.02:
                underperforming_pages.append(page)

            # 잠재력 높은 페이지 (순위는 낮지만 클릭률 높음)
            if page['position'] > 10 and page['ctr'] > 0.05:
                high_potential_pages.append(page)

        return {
            'underperforming_pages': sorted(
                underperforming_pages,
                key=lambda x: x['impressions'],
                reverse=True
            )[:10],
            'high_potential_pages': sorted(
                high_potential_pages,
                key=lambda x: x['ctr'],
                reverse=True
            )[:10],
            'total_pages': len(pages),
            'avg_position': sum(p['position'] for p in pages) / len(pages) if pages else 0,
            'total_clicks': sum(p['clicks'] for p in pages),
            'total_impressions': sum(p['impressions'] for p in pages)
        }