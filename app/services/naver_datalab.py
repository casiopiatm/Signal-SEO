"""
네이버 데이터랩 검색어 트렌드 API 연동 서비스
네이버 검색어 트렌드 데이터 수집 및 분석
"""

import aiohttp
import asyncio
import json
import hashlib
import hmac
import base64
import time
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta

class NaverDatalabAPI:
    """네이버 데이터랩 API 클라이언트"""

    BASE_URL = "https://openapi.naver.com/v1/datalab"

    def __init__(self, client_id: str, client_secret: str):
        """
        초기화
        Args:
            client_id: 네이버 API 클라이언트 ID
            client_secret: 네이버 API 클라이언트 Secret
        """
        self.client_id = client_id
        self.client_secret = client_secret

    def _get_headers(self) -> Dict[str, str]:
        """
        API 요청 헤더 생성
        Returns:
            Dict: 요청 헤더
        """
        return {
            "X-Naver-Client-Id": self.client_id,
            "X-Naver-Client-Secret": self.client_secret,
            "Content-Type": "application/json; charset=UTF-8"
        }

    async def get_search_trends(
        self,
        keywords: List[str],
        start_date: str,
        end_date: str,
        time_unit: str = "month",
        device: str = "",
        ages: List[str] = None,
        gender: str = ""
    ) -> Dict[str, Any]:
        """
        검색어 트렌드 데이터 조회
        Args:
            keywords: 검색어 목록 (최대 5개)
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            time_unit: 시간 단위 (date, week, month)
            device: 기기 구분 (pc, mobile, "")
            ages: 연령대 목록 (1:0~12세, 2:13~18세, 3:19~24세, 4:25~29세, 5:30~34세, 6:35~39세, 7:40~44세, 8:45~49세, 9:50~54세, 10:55~59세, 11:60세 이상)
            gender: 성별 (m:남성, f:여성, "")
        Returns:
            Dict: 트렌드 데이터
        """

        # 키워드 그룹 생성 (각 키워드를 별도 그룹으로)
        keyword_groups = []
        for i, keyword in enumerate(keywords[:5]):  # 최대 5개까지
            keyword_groups.append({
                "groupName": f"키워드{i+1}",
                "keywords": [keyword]
            })

        request_body = {
            "startDate": start_date,
            "endDate": end_date,
            "timeUnit": time_unit,
            "keywordGroups": keyword_groups
        }

        # 선택적 매개변수 추가
        if device:
            request_body["device"] = device
        if ages:
            request_body["ages"] = ages
        if gender:
            request_body["gender"] = gender

        headers = self._get_headers()

        async with aiohttp.ClientSession() as session:
            try:
                url = f"{self.BASE_URL}/search"
                async with session.post(url, headers=headers, json=request_body) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        raise Exception(f"네이버 데이터랩 API 호출 실패: {response.status} - {error_text}")
            except aiohttp.ClientError as e:
                raise Exception(f"네이버 데이터랩 API 연결 실패: {str(e)}")

    async def get_shopping_trends(
        self,
        keywords: List[str],
        start_date: str,
        end_date: str,
        time_unit: str = "month",
        category: str = "",
        device: str = "",
        ages: List[str] = None,
        gender: str = ""
    ) -> Dict[str, Any]:
        """
        쇼핑 인사이트 트렌드 데이터 조회
        Args:
            keywords: 쇼핑 키워드 목록
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            time_unit: 시간 단위 (date, week, month)
            category: 카테고리 (선택사항)
            device: 기기 구분 (pc, mobile, "")
            ages: 연령대 목록
            gender: 성별 (m:남성, f:여성, "")
        Returns:
            Dict: 쇼핑 트렌드 데이터
        """

        keyword_groups = []
        for i, keyword in enumerate(keywords[:5]):
            keyword_groups.append({
                "groupName": f"상품{i+1}",
                "keywords": [keyword]
            })

        request_body = {
            "startDate": start_date,
            "endDate": end_date,
            "timeUnit": time_unit,
            "keywordGroups": keyword_groups
        }

        # 선택적 매개변수 추가
        if category:
            request_body["category"] = category
        if device:
            request_body["device"] = device
        if ages:
            request_body["ages"] = ages
        if gender:
            request_body["gender"] = gender

        headers = self._get_headers()

        async with aiohttp.ClientSession() as session:
            try:
                url = f"{self.BASE_URL}/shopping/category"
                async with session.post(url, headers=headers, json=request_body) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        raise Exception(f"네이버 쇼핑 인사이트 API 호출 실패: {response.status} - {error_text}")
            except aiohttp.ClientError as e:
                raise Exception(f"네이버 쇼핑 인사이트 API 연결 실패: {str(e)}")

class NaverTrendAnalyzer:
    """네이버 트렌드 데이터 분석기"""

    @staticmethod
    def analyze_trend_patterns(trend_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        트렌드 패턴 분석
        Args:
            trend_data: 네이버 트렌드 데이터
        Returns:
            Dict: 분석 결과
        """
        if not trend_data.get('results'):
            return {
                "trend_summary": "데이터 없음",
                "peak_periods": [],
                "growth_trends": [],
                "seasonal_patterns": [],
                "keyword_comparison": []
            }

        results = trend_data['results']
        analysis = {
            "trend_summary": "",
            "peak_periods": [],
            "growth_trends": [],
            "seasonal_patterns": [],
            "keyword_comparison": []
        }

        # 각 키워드별 분석
        for result in results:
            keyword_name = result['title']
            data_points = result['data']

            if not data_points:
                continue

            # 최고점과 최저점 찾기
            max_point = max(data_points, key=lambda x: x['ratio'])
            min_point = min(data_points, key=lambda x: x['ratio'])

            # 성장 트렌드 계산 (첫 번째와 마지막 데이터 비교)
            if len(data_points) >= 2:
                start_ratio = data_points[0]['ratio']
                end_ratio = data_points[-1]['ratio']
                growth_rate = ((end_ratio - start_ratio) / start_ratio * 100) if start_ratio > 0 else 0

                analysis["growth_trends"].append({
                    "keyword": keyword_name,
                    "growth_rate": round(growth_rate, 2),
                    "start_value": start_ratio,
                    "end_value": end_ratio,
                    "trend_direction": "상승" if growth_rate > 0 else "하락" if growth_rate < 0 else "보합"
                })

            # 피크 기간 기록
            if max_point['ratio'] > 50:  # 임계값 50 이상을 피크로 간주
                analysis["peak_periods"].append({
                    "keyword": keyword_name,
                    "peak_date": max_point['period'],
                    "peak_value": max_point['ratio'],
                    "description": f"{keyword_name}의 최고 검색량 시기"
                })

            # 키워드 비교 데이터
            avg_ratio = sum(point['ratio'] for point in data_points) / len(data_points)
            analysis["keyword_comparison"].append({
                "keyword": keyword_name,
                "average_search_ratio": round(avg_ratio, 2),
                "max_ratio": max_point['ratio'],
                "min_ratio": min_point['ratio'],
                "volatility": round(max_point['ratio'] - min_point['ratio'], 2)
            })

        # 전체 트렌드 요약
        if analysis["growth_trends"]:
            growing_keywords = [t for t in analysis["growth_trends"] if t["growth_rate"] > 10]
            declining_keywords = [t for t in analysis["growth_trends"] if t["growth_rate"] < -10]

            summary_parts = []
            if growing_keywords:
                summary_parts.append(f"{len(growing_keywords)}개 키워드 상승세")
            if declining_keywords:
                summary_parts.append(f"{len(declining_keywords)}개 키워드 하락세")

            analysis["trend_summary"] = ", ".join(summary_parts) if summary_parts else "안정적 트렌드"

        return analysis

    @staticmethod
    def get_keyword_recommendations(
        trend_analysis: Dict[str, Any],
        current_keywords: List[str]
    ) -> List[Dict[str, Any]]:
        """
        트렌드 분석을 바탕으로 키워드 추천
        Args:
            trend_analysis: 트렌드 분석 결과
            current_keywords: 현재 사용 중인 키워드
        Returns:
            List[Dict]: 키워드 추천 목록
        """
        recommendations = []

        # 성장하는 키워드 추천
        for trend in trend_analysis.get("growth_trends", []):
            if trend["growth_rate"] > 20:  # 20% 이상 성장
                recommendations.append({
                    "keyword": trend["keyword"],
                    "reason": f"최근 {trend['growth_rate']:.1f}% 성장하는 트렌드 키워드",
                    "trend_direction": "growing",
                    "priority": "high" if trend["growth_rate"] > 50 else "medium",
                    "search_volume_trend": "증가"
                })

        # 높은 검색 비율 키워드 추천
        for comparison in trend_analysis.get("keyword_comparison", []):
            if comparison["average_search_ratio"] > 30:  # 평균 검색 비율이 높음
                recommendations.append({
                    "keyword": comparison["keyword"],
                    "reason": f"평균 검색 비율 {comparison['average_search_ratio']:.1f}의 인기 키워드",
                    "trend_direction": "stable",
                    "priority": "medium",
                    "search_volume_trend": "안정적"
                })

        # 중복 제거 및 정렬
        unique_recommendations = []
        seen_keywords = set()

        for rec in recommendations:
            if rec["keyword"] not in seen_keywords:
                unique_recommendations.append(rec)
                seen_keywords.add(rec["keyword"])

        # 우선순위별 정렬
        priority_order = {"high": 1, "medium": 2, "low": 3}
        unique_recommendations.sort(key=lambda x: priority_order.get(x["priority"], 3))

        return unique_recommendations[:10]  # 상위 10개만 반환

    @staticmethod
    def detect_seasonal_patterns(trend_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        계절성 패턴 감지
        Args:
            trend_data: 네이버 트렌드 데이터
        Returns:
            List[Dict]: 계절성 패턴 목록
        """
        seasonal_patterns = []

        if not trend_data.get('results'):
            return seasonal_patterns

        for result in trend_data['results']:
            keyword_name = result['title']
            data_points = result['data']

            if len(data_points) < 12:  # 최소 12개월 데이터 필요
                continue

            # 월별 평균 계산 (간단한 계절성 감지)
            monthly_averages = {}
            for point in data_points:
                try:
                    # 날짜에서 월 추출 (YYYY-MM-DD 형식 가정)
                    month = point['period'].split('-')[1]
                    if month not in monthly_averages:
                        monthly_averages[month] = []
                    monthly_averages[month].append(point['ratio'])
                except (IndexError, ValueError):
                    continue

            # 각 월의 평균 계산
            month_avg = {}
            for month, ratios in monthly_averages.items():
                month_avg[month] = sum(ratios) / len(ratios)

            # 계절성 감지 (간단한 방법: 최고월과 최저월 비교)
            if month_avg:
                max_month = max(month_avg.items(), key=lambda x: x[1])
                min_month = min(month_avg.items(), key=lambda x: x[1])

                # 차이가 큰 경우 계절성 패턴으로 간주
                if max_month[1] - min_month[1] > 20:
                    seasonal_patterns.append({
                        "keyword": keyword_name,
                        "peak_month": max_month[0],
                        "peak_value": round(max_month[1], 2),
                        "low_month": min_month[0],
                        "low_value": round(min_month[1], 2),
                        "seasonality_strength": round(max_month[1] - min_month[1], 2),
                        "pattern_type": NaverTrendAnalyzer._classify_seasonal_pattern(max_month[0])
                    })

        return seasonal_patterns

    @staticmethod
    def _classify_seasonal_pattern(peak_month: str) -> str:
        """계절성 패턴 분류"""
        month_int = int(peak_month)

        if month_int in [12, 1, 2]:
            return "겨울 시즌"
        elif month_int in [3, 4, 5]:
            return "봄 시즌"
        elif month_int in [6, 7, 8]:
            return "여름 시즌"
        elif month_int in [9, 10, 11]:
            return "가을 시즌"
        else:
            return "기타"