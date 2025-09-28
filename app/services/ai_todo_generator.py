"""
AI 기반 TODO 생성기
트렌드 데이터, 크롤링 결과, 히스토리 데이터를 기반으로
우선순위화된 실행 가능한 TODO 리스트 생성
"""

import google.generativeai as genai
import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta


class AITodoGenerator:
    """AI 기반 실행 가능한 TODO 생성기"""

    def __init__(self, gemini_api_key: str):
        """
        초기화
        Args:
            gemini_api_key: Google Gemini API 키
        """
        self.api_key = gemini_api_key
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('gemini-pro')

    async def generate_todos(
        self,
        trend_data: Dict[str, Any],
        crawl_data: Dict[str, Any],
        project_info: Dict[str, Any],
        historical_metrics: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        우선순위화된 TODO 리스트 생성

        Args:
            trend_data: 트렌드 키워드 데이터
            crawl_data: 크롤링된 페이지 데이터
            project_info: 프로젝트 정보
            historical_metrics: 과거 메트릭 (CTR, 전환율, AOV 등)

        Returns:
            List[Dict]: 우선순위화된 TODO 리스트
        """
        if not historical_metrics:
            historical_metrics = {
                "avg_ctr": 0.02,
                "conversion_rate": 0.01,
                "avg_order_value": 50000
            }

        prompt = self._create_todo_generation_prompt(
            trend_data,
            crawl_data,
            project_info,
            historical_metrics
        )

        try:
            response = await self._generate_content_async(prompt)

            todos = self._parse_ai_response(response)

            return todos

        except Exception as e:
            print(f"AI TODO 생성 실패: {str(e)}")
            return self._generate_fallback_todos(trend_data, crawl_data)

    def _create_todo_generation_prompt(
        self,
        trend_data: Dict[str, Any],
        crawl_data: Dict[str, Any],
        project_info: Dict[str, Any],
        historical_metrics: Dict[str, Any]
    ) -> str:
        """TODO 생성용 AI 프롬프트 생성"""

        trending_keywords = trend_data.get('trending_keywords', [])
        missing_opportunities = trend_data.get('missing_opportunities', [])
        matched_pages = trend_data.get('matched_pages', [])
        total_pages = crawl_data.get('total_pages', 0)

        trending_keywords_str = json.dumps(trending_keywords, ensure_ascii=False, indent=2)
        missing_opportunities_str = json.dumps(missing_opportunities, ensure_ascii=False, indent=2)
        matched_pages_str = json.dumps(matched_pages[:5], ensure_ascii=False, indent=2) if matched_pages else "[]"

        prompt = f"""
당신은 SEO 전략 전문가입니다. 다음 데이터를 기반으로 실행 가능한 TODO 리스트를 생성하세요.

## 프로젝트 정보
- 도메인: {project_info.get('domain', 'N/A')}
- 프로젝트명: {project_info.get('name', 'N/A')}
- 총 페이지 수: {total_pages}

## 트렌딩 키워드
{trending_keywords_str}

## 놓친 기회 (Missing Opportunities)
{missing_opportunities_str}

## 현재 매칭된 페이지 (일부)
{matched_pages_str}

## 히스토리 메트릭
- 평균 CTR: {historical_metrics['avg_ctr'] * 100}%
- 전환율: {historical_metrics['conversion_rate'] * 100}%
- 평균 주문 금액: ₩{historical_metrics['avg_order_value']:,}

## 요구사항
다음 JSON 형식으로 우선순위화된 TODO 리스트를 생성하세요:

```json
[
  {{
    "id": "todo_1",
    "title": "구체적이고 실행 가능한 작업 제목",
    "type": "create_page | update_meta | improve_content | add_schema | fix_technical",
    "priority": "critical | high | medium | low",
    "keyword": "타겟 키워드",
    "reason": "왜 이 작업을 해야 하는지 명확한 이유",
    "estimated_traffic_gain": 1200,
    "estimated_conversions": 12,
    "estimated_revenue": 600000,
    "effort_hours": 4,
    "confidence": 0.85,
    "roi_score": 150,
    "steps": [
      "1단계: 구체적 실행 단계",
      "2단계: 다음 실행 단계",
      "3단계: 마지막 실행 단계"
    ],
    "meta_title": "최적화된 메타 타이틀 (50-60자)",
    "meta_description": "최적화된 메타 설명 (120-160자)",
    "suggested_h1": "제안된 H1 태그",
    "suggested_publish_date": "2025-10-05",
    "target_url": "/blog/suggested-slug"
  }}
]
```

## 중요 규칙
1. 최소 5개, 최대 15개의 TODO 생성
2. priority는 ROI와 긴급성 기반으로 결정
3. estimated_traffic_gain = (키워드 검색량 × 예상 순위 점유율 × CTR)
4. estimated_conversions = estimated_traffic_gain × conversion_rate
5. estimated_revenue = estimated_conversions × avg_order_value
6. effort_hours는 현실적으로 추정 (1-40시간)
7. roi_score = (estimated_revenue / (effort_hours × 시간당 비용 50000원))
8. confidence는 0-1 사이 (데이터 확실성)
9. steps는 구체적이고 실행 가능해야 함
10. meta_title, meta_description은 SEO 최적화되어야 함

우선순위 결정 기준:
- critical: ROI > 100, traffic_gain > 2000, effort < 8시간
- high: ROI > 50, traffic_gain > 1000
- medium: ROI > 20, traffic_gain > 500
- low: 나머지

반드시 유효한 JSON 형식으로만 응답하세요. 추가 설명 없이 JSON만 반환하세요.
"""
        return prompt

    def _parse_ai_response(self, response: str) -> List[Dict[str, Any]]:
        """AI 응답 파싱"""
        try:
            response_clean = response.strip()

            if response_clean.startswith('```json'):
                response_clean = response_clean[7:]
            if response_clean.startswith('```'):
                response_clean = response_clean[3:]
            if response_clean.endswith('```'):
                response_clean = response_clean[:-3]

            response_clean = response_clean.strip()

            todos = json.loads(response_clean)

            if not isinstance(todos, list):
                todos = [todos]

            for todo in todos:
                if 'id' not in todo:
                    todo['id'] = f"todo_{hash(todo.get('title', ''))}"
                if 'confidence' not in todo:
                    todo['confidence'] = 0.7
                if 'roi_score' not in todo:
                    todo['roi_score'] = 10

            return todos

        except json.JSONDecodeError as e:
            print(f"JSON 파싱 실패: {str(e)}")
            print(f"응답 내용: {response[:500]}")
            return []

    def _generate_fallback_todos(
        self,
        trend_data: Dict[str, Any],
        crawl_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """AI 실패 시 폴백 TODO 생성"""
        todos = []

        missing_opportunities = trend_data.get('missing_opportunities', [])

        for i, opp in enumerate(missing_opportunities[:5]):
            keyword = opp.get('keyword', '')
            todo = {
                "id": f"fallback_todo_{i+1}",
                "title": f"'{keyword}' 키워드 기반 신규 페이지 작성",
                "type": "create_page",
                "priority": "high",
                "keyword": keyword,
                "reason": f"트렌딩 키워드 '{keyword}'를 다루는 페이지가 없습니다",
                "estimated_traffic_gain": 800,
                "estimated_conversions": 8,
                "estimated_revenue": 400000,
                "effort_hours": 4,
                "confidence": 0.7,
                "roi_score": 20,
                "steps": [
                    f"1. '{keyword}' 키워드 리서치 수행",
                    f"2. 1000-1500단어 콘텐츠 작성",
                    "3. 메타 태그 최적화",
                    "4. 내부 링크 3개 이상 추가",
                    "5. 이미지 최적화 및 alt 텍스트 추가"
                ],
                "meta_title": f"{keyword} 완벽 가이드 2025",
                "meta_description": f"{keyword}에 대한 완벽한 가이드입니다. 최신 트렌드와 실전 팁을 확인하세요.",
                "suggested_h1": f"{keyword} 시작하기",
                "suggested_publish_date": (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
                "target_url": f"/blog/{keyword.lower().replace(' ', '-')}"
            }
            todos.append(todo)

        return todos

    async def _generate_content_async(self, prompt: str) -> str:
        """비동기적으로 Gemini AI 콘텐츠 생성"""
        loop = asyncio.get_event_loop()

        def _generate_sync():
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                raise e

        return await loop.run_in_executor(None, _generate_sync)


class TodoEnhancer:
    """생성된 TODO를 추가 데이터로 강화"""

    @staticmethod
    def enhance_with_search_volume(
        todos: List[Dict[str, Any]],
        search_volume_data: Dict[str, int]
    ) -> List[Dict[str, Any]]:
        """검색량 데이터로 TODO 강화"""
        for todo in todos:
            keyword = todo.get('keyword', '')
            if keyword in search_volume_data:
                volume = search_volume_data[keyword]
                todo['search_volume'] = volume
                todo['estimated_traffic_gain'] = int(volume * 0.1)

        return todos

    @staticmethod
    def enhance_with_competition_data(
        todos: List[Dict[str, Any]],
        competition_data: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """경쟁 강도 데이터로 TODO 강화"""
        for todo in todos:
            keyword = todo.get('keyword', '')
            if keyword in competition_data:
                competition = competition_data[keyword]
                todo['competition'] = competition

                if competition < 0.3:
                    todo['priority'] = 'high'
                    todo['confidence'] = min(todo.get('confidence', 0.7) + 0.15, 1.0)

        return todos

    @staticmethod
    def sort_by_priority(todos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """우선순위 기준으로 TODO 정렬"""
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}

        return sorted(
            todos,
            key=lambda x: (
                priority_order.get(x.get('priority', 'low'), 3),
                -x.get('roi_score', 0),
                -x.get('estimated_revenue', 0)
            )
        )