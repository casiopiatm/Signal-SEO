"""
구글 트렌드 API 연동 서비스
pytrends 라이브러리를 활용한 구글 검색 트렌드 데이터 수집
"""

from pytrends.request import TrendReq
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio
from concurrent.futures import ThreadPoolExecutor


class GoogleTrendsAPI:
    """구글 트렌드 API 클라이언트"""

    def __init__(self, hl='ko', tz=540):
        """
        초기화
        Args:
            hl: 언어 (한국어: ko)
            tz: 타임존 (한국: 540분 = UTC+9)
        """
        self.hl = hl
        self.tz = tz
        self.pytrends = None

    def _get_pytrends(self):
        """pytrends 인스턴스 생성 (지연 초기화)"""
        if self.pytrends is None:
            self.pytrends = TrendReq(hl=self.hl, tz=self.tz)
        return self.pytrends

    async def get_interest_over_time(
        self,
        keywords: List[str],
        timeframe: str = 'today 12-m',
        geo: str = 'KR'
    ) -> Dict[str, Any]:
        """
        키워드별 시간별 관심도 조회
        Args:
            keywords: 검색 키워드 목록 (최대 5개)
            timeframe: 기간 ('today 3-m', 'today 12-m', 'today 5-y', 'all')
            geo: 지역 코드 (한국: KR)
        Returns:
            Dict: 트렌드 데이터
        """
        def _fetch():
            pytrends = self._get_pytrends()
            pytrends.build_payload(keywords[:5], timeframe=timeframe, geo=geo)
            data = pytrends.interest_over_time()

            if data.empty:
                return {"results": [], "error": "데이터 없음"}

            results = []
            for keyword in keywords[:5]:
                if keyword in data.columns:
                    keyword_data = data[keyword].to_dict()
                    results.append({
                        "keyword": keyword,
                        "data": [
                            {
                                "date": str(date),
                                "value": int(value)
                            }
                            for date, value in keyword_data.items()
                        ]
                    })

            return {"results": results}

        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, _fetch)

        return result

    async def get_interest_by_region(
        self,
        keywords: List[str],
        resolution: str = 'COUNTRY',
        timeframe: str = 'today 12-m'
    ) -> Dict[str, Any]:
        """
        지역별 관심도 조회
        Args:
            keywords: 검색 키워드 목록
            resolution: 해상도 ('COUNTRY', 'REGION', 'CITY', 'DMA')
            timeframe: 기간
        Returns:
            Dict: 지역별 트렌드 데이터
        """
        def _fetch():
            pytrends = self._get_pytrends()
            pytrends.build_payload(keywords[:5], timeframe=timeframe, geo='KR')
            data = pytrends.interest_by_region(resolution=resolution)

            if data.empty:
                return {"results": []}

            results = []
            for keyword in keywords[:5]:
                if keyword in data.columns:
                    region_data = data[keyword].to_dict()
                    results.append({
                        "keyword": keyword,
                        "regions": [
                            {
                                "region": region,
                                "value": int(value)
                            }
                            for region, value in region_data.items()
                            if value > 0
                        ]
                    })

            return {"results": results}

        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, _fetch)

        return result

    async def get_related_queries(
        self,
        keywords: List[str],
        timeframe: str = 'today 12-m',
        geo: str = 'KR'
    ) -> Dict[str, Any]:
        """
        연관 검색어 조회
        Args:
            keywords: 검색 키워드 목록
            timeframe: 기간
            geo: 지역 코드
        Returns:
            Dict: 연관 검색어 데이터
        """
        def _fetch():
            pytrends = self._get_pytrends()
            pytrends.build_payload(keywords[:5], timeframe=timeframe, geo=geo)
            related_queries = pytrends.related_queries()

            results = []
            for keyword in keywords[:5]:
                if keyword in related_queries:
                    top_queries = related_queries[keyword].get('top')
                    rising_queries = related_queries[keyword].get('rising')

                    keyword_result = {"keyword": keyword, "top": [], "rising": []}

                    if top_queries is not None and not top_queries.empty:
                        keyword_result["top"] = [
                            {"query": row['query'], "value": int(row['value'])}
                            for _, row in top_queries.head(10).iterrows()
                        ]

                    if rising_queries is not None and not rising_queries.empty:
                        keyword_result["rising"] = [
                            {"query": row['query'], "value": str(row['value'])}
                            for _, row in rising_queries.head(10).iterrows()
                        ]

                    results.append(keyword_result)

            return {"results": results}

        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, _fetch)

        return result

    async def get_trending_searches(
        self,
        geo: str = 'south_korea'
    ) -> Dict[str, Any]:
        """
        실시간 인기 검색어 조회
        Args:
            geo: 국가 (south_korea, united_states 등)
        Returns:
            Dict: 인기 검색어 리스트
        """
        def _fetch():
            pytrends = self._get_pytrends()
            trending = pytrends.trending_searches(pn=geo)

            if trending.empty:
                return {"trending": []}

            return {
                "trending": [
                    {"rank": idx + 1, "query": query}
                    for idx, query in enumerate(trending[0].tolist()[:20])
                ]
            }

        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(executor, _fetch)

        return result


class GoogleTrendsAnalyzer:
    """구글 트렌드 데이터 분석기"""

    @staticmethod
    def analyze_trend_patterns(trend_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        트렌드 패턴 분석
        Args:
            trend_data: 구글 트렌드 데이터
        Returns:
            Dict: 분석 결과
        """
        if not trend_data.get('results'):
            return {
                "trend_summary": "데이터 없음",
                "growth_trends": [],
                "peak_periods": [],
                "keyword_comparison": []
            }

        results = trend_data['results']
        analysis = {
            "trend_summary": "",
            "growth_trends": [],
            "peak_periods": [],
            "keyword_comparison": []
        }

        for result in results:
            keyword = result['keyword']
            data_points = result['data']

            if not data_points or len(data_points) < 2:
                continue

            values = [point['value'] for point in data_points]

            start_value = values[0]
            end_value = values[-1]
            avg_value = sum(values) / len(values)
            max_value = max(values)
            min_value = min(values)

            growth_rate = ((end_value - start_value) / start_value * 100) if start_value > 0 else 0

            analysis["growth_trends"].append({
                "keyword": keyword,
                "growth_rate": round(growth_rate, 2),
                "start_value": start_value,
                "end_value": end_value,
                "trend_direction": "상승" if growth_rate > 0 else "하락" if growth_rate < 0 else "보합"
            })

            max_point = max(data_points, key=lambda x: x['value'])
            if max_point['value'] > 50:
                analysis["peak_periods"].append({
                    "keyword": keyword,
                    "peak_date": max_point['date'],
                    "peak_value": max_point['value'],
                    "description": f"{keyword}의 최고 검색량 시기"
                })

            analysis["keyword_comparison"].append({
                "keyword": keyword,
                "average_interest": round(avg_value, 2),
                "max_interest": max_value,
                "min_interest": min_value,
                "volatility": round(max_value - min_value, 2)
            })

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