"""
네이버 검색광고 API 연동 서비스
네이버 비즈니스 플랫폼의 키워드 도구 및 성과 데이터 수집
"""

import aiohttp
import asyncio
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import hmac
import hashlib
import base64
import time

class NaverSearchAdAPI:
    """네이버 검색광고 API 클라이언트"""

    BASE_URL = "https://ncc.naver.com"

    def __init__(self, api_key: str, secret_key: str = None, customer_id: str = None):
        """
        초기화
        Args:
            api_key: 네이버 API 키
            secret_key: 네이버 시크릿 키 (선택)
            customer_id: 고객 ID (선택)
        """
        self.api_key = api_key
        self.secret_key = secret_key
        self.customer_id = customer_id

    def _generate_signature(self, timestamp: str, method: str, uri: str) -> str:
        """
        네이버 API 시그니처 생성
        Args:
            timestamp: 타임스탬프
            method: HTTP 메서드
            uri: API URI
        Returns:
            str: 생성된 시그니처
        """
        if not self.secret_key:
            return ""

        message = f"{timestamp}.{method}.{uri}"
        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.b64encode(signature).decode('utf-8')

    def _get_headers(self, method: str = "GET", uri: str = "/") -> Dict[str, str]:
        """
        API 요청 헤더 생성
        Args:
            method: HTTP 메서드
            uri: API URI
        Returns:
            Dict: 요청 헤더
        """
        timestamp = str(int(time.time() * 1000))

        headers = {
            "X-Timestamp": timestamp,
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json; charset=UTF-8"
        }

        if self.secret_key:
            signature = self._generate_signature(timestamp, method, uri)
            headers["X-Signature"] = signature

        if self.customer_id:
            headers["X-Customer"] = self.customer_id

        return headers

    async def get_keyword_list(
        self,
        keywords: List[str],
        hintKeywords: List[str] = None,
        showDetail: str = "1"
    ) -> Dict[str, Any]:
        """
        키워드 도구를 통한 연관 키워드 및 검색량 데이터 조회
        Args:
            keywords: 조회할 키워드 목록
            hintKeywords: 힌트 키워드 목록
            showDetail: 상세 정보 표시 여부
        Returns:
            Dict: 키워드 데이터
        """
        uri = "/keywordstool"

        payload = {
            "hintKeywords": hintKeywords or keywords,
            "showDetail": showDetail
        }

        headers = self._get_headers("GET", uri)

        async with aiohttp.ClientSession() as session:
            try:
                url = f"{self.BASE_URL}{uri}"
                async with session.get(url, headers=headers, params=payload) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        raise Exception(f"네이버 API 호출 실패: {response.status} - {error_text}")
            except aiohttp.ClientError as e:
                raise Exception(f"네이버 API 연결 실패: {str(e)}")

    async def get_keyword_performance(
        self,
        keywords: List[str],
        start_date: str = None,
        end_date: str = None
    ) -> Dict[str, Any]:
        """
        키워드 성과 데이터 조회 (실제 API는 광고주 권한 필요)
        Args:
            keywords: 조회할 키워드 목록
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
        Returns:
            Dict: 성과 데이터
        """
        if not start_date:
            end_date_obj = datetime.now()
            start_date_obj = end_date_obj - timedelta(days=30)
            start_date = start_date_obj.strftime('%Y-%m-%d')
            end_date = end_date_obj.strftime('%Y-%m-%d')

        # 실제 환경에서는 네이버 검색광고 API의 성과 조회 엔드포인트 사용
        # 여기서는 데모용 데이터 반환
        sample_data = {
            "keywords": [],
            "summary": {
                "total_impressions": 0,
                "total_clicks": 0,
                "total_cost": 0,
                "average_ctr": 0.0,
                "average_cpc": 0.0
            },
            "period": {
                "start_date": start_date,
                "end_date": end_date
            }
        }

        for keyword in keywords:
            sample_data["keywords"].append({
                "keyword": keyword,
                "impressions": 1500,
                "clicks": 45,
                "cost": 15000,
                "ctr": 3.0,
                "cpc": 333,
                "avg_position": 2.5
            })

        return sample_data

class NaverKeywordAnalyzer:
    """네이버 키워드 분석 도구"""

    @staticmethod
    def analyze_keyword_opportunities(
        keyword_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        키워드 기회 분석
        Args:
            keyword_data: 네이버 키워드 데이터
        Returns:
            Dict: 분석 결과
        """
        if not keyword_data.get('keywordList'):
            return {
                "high_volume_keywords": [],
                "low_competition_keywords": [],
                "trending_keywords": [],
                "long_tail_keywords": [],
                "analysis_summary": {
                    "total_keywords": 0,
                    "avg_monthly_search": 0,
                    "avg_competition": 0
                }
            }

        keywords = keyword_data['keywordList']

        # 고검색량 키워드 (월간 검색량 1000 이상)
        high_volume = [
            kw for kw in keywords
            if kw.get('monthlyMobileQcCnt', 0) + kw.get('monthlyPcQcCnt', 0) >= 1000
        ]

        # 저경쟁 키워드 (경쟁도 낮음)
        low_competition = [
            kw for kw in keywords
            if kw.get('compIdx', 'HIGH') in ['LOW', 'MEDIUM']
        ]

        # 롱테일 키워드 (3단어 이상)
        long_tail = [
            kw for kw in keywords
            if len(kw.get('relKeyword', '').split()) >= 3
        ]

        # 통계 계산
        total_keywords = len(keywords)
        avg_monthly_search = sum(
            kw.get('monthlyMobileQcCnt', 0) + kw.get('monthlyPcQcCnt', 0)
            for kw in keywords
        ) / total_keywords if total_keywords > 0 else 0

        competition_scores = {
            'LOW': 1, 'MEDIUM': 2, 'HIGH': 3
        }
        avg_competition = sum(
            competition_scores.get(kw.get('compIdx', 'HIGH'), 3)
            for kw in keywords
        ) / total_keywords if total_keywords > 0 else 0

        return {
            "high_volume_keywords": sorted(
                high_volume,
                key=lambda x: x.get('monthlyMobileQcCnt', 0) + x.get('monthlyPcQcCnt', 0),
                reverse=True
            )[:10],
            "low_competition_keywords": sorted(
                low_competition,
                key=lambda x: x.get('monthlyMobileQcCnt', 0) + x.get('monthlyPcQcCnt', 0),
                reverse=True
            )[:10],
            "trending_keywords": keywords[:5],  # 최신 순으로 상위 5개
            "long_tail_keywords": sorted(
                long_tail,
                key=lambda x: x.get('monthlyMobileQcCnt', 0) + x.get('monthlyPcQcCnt', 0),
                reverse=True
            )[:10],
            "analysis_summary": {
                "total_keywords": total_keywords,
                "avg_monthly_search": round(avg_monthly_search),
                "avg_competition": round(avg_competition, 1),
                "high_volume_count": len(high_volume),
                "low_competition_count": len(low_competition),
                "long_tail_count": len(long_tail)
            }
        }

    @staticmethod
    def get_keyword_suggestions(
        base_keyword: str,
        keyword_data: Dict[str, Any],
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        기본 키워드를 바탕으로 추천 키워드 생성
        Args:
            base_keyword: 기본 키워드
            keyword_data: 네이버 키워드 데이터
            limit: 반환할 키워드 수 제한
        Returns:
            List[Dict]: 추천 키워드 목록
        """
        if not keyword_data.get('keywordList'):
            return []

        keywords = keyword_data['keywordList']

        # 기본 키워드와 관련된 키워드 필터링
        related_keywords = [
            kw for kw in keywords
            if base_keyword.lower() in kw.get('relKeyword', '').lower()
        ]

        # 검색량 순으로 정렬
        sorted_keywords = sorted(
            related_keywords,
            key=lambda x: x.get('monthlyMobileQcCnt', 0) + x.get('monthlyPcQcCnt', 0),
            reverse=True
        )

        suggestions = []
        for kw in sorted_keywords[:limit]:
            total_search = kw.get('monthlyMobileQcCnt', 0) + kw.get('monthlyPcQcCnt', 0)
            suggestions.append({
                "keyword": kw.get('relKeyword', ''),
                "monthly_search_volume": total_search,
                "competition": kw.get('compIdx', 'UNKNOWN'),
                "mobile_search": kw.get('monthlyMobileQcCnt', 0),
                "pc_search": kw.get('monthlyPcQcCnt', 0)
            })

        return suggestions