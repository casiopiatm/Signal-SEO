"""
Google Gemini AI API 연동 서비스
SEO 분석 결과에 대한 AI 기반 개선 추천 및 콘텐츠 최적화 제안
"""

import google.generativeai as genai
import asyncio
from typing import List, Dict, Optional, Any
import json
from datetime import datetime

class GeminiAIService:
    """Google Gemini AI 클라이언트"""

    def __init__(self, api_key: str):
        """
        초기화
        Args:
            api_key: Google Gemini API 키
        """
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')

    async def generate_seo_recommendations(
        self,
        seo_analysis: Dict[str, Any],
        project_domain: str,
        project_description: str = ""
    ) -> Dict[str, Any]:
        """
        SEO 분석 결과를 바탕으로 AI 개선 추천사항 생성
        Args:
            seo_analysis: SEO 분석 결과 데이터
            project_domain: 프로젝트 도메인
            project_description: 프로젝트 설명
        Returns:
            Dict: AI 추천사항
        """
        prompt = self._create_seo_analysis_prompt(
            seo_analysis, project_domain, project_description
        )

        try:
            response = await self._generate_content_async(prompt)

            # JSON 형태로 응답을 파싱하려고 시도
            try:
                recommendations = json.loads(response)
            except json.JSONDecodeError:
                # JSON 파싱에 실패하면 텍스트로 처리
                recommendations = {
                    "priority_actions": [response[:500] + "..." if len(response) > 500 else response],
                    "content_improvements": [],
                    "technical_fixes": [],
                    "keyword_suggestions": [],
                    "performance_optimizations": [],
                    "ai_analysis_summary": response
                }

            return recommendations

        except Exception as e:
            return {
                "error": f"Gemini AI 호출 실패: {str(e)}",
                "priority_actions": ["AI 추천 기능이 일시적으로 사용할 수 없습니다."],
                "content_improvements": [],
                "technical_fixes": [],
                "keyword_suggestions": [],
                "performance_optimizations": [],
                "ai_analysis_summary": "AI 분석을 수행할 수 없습니다."
            }

    async def generate_content_suggestions(
        self,
        current_content: str,
        target_keywords: List[str],
        content_type: str = "webpage"
    ) -> Dict[str, Any]:
        """
        현재 콘텐츠를 분석하여 SEO 최적화된 콘텐츠 제안
        Args:
            current_content: 현재 콘텐츠
            target_keywords: 타겟 키워드 목록
            content_type: 콘텐츠 타입 (webpage, blog, product 등)
        Returns:
            Dict: 콘텐츠 개선 제안
        """
        prompt = f"""
        당신은 SEO 전문가입니다. 다음 콘텐츠를 분석하고 개선사항을 제안해주세요.

        현재 콘텐츠:
        {current_content[:2000]}...

        타겟 키워드: {', '.join(target_keywords)}
        콘텐츠 타입: {content_type}

        다음 형식으로 JSON 응답을 제공해주세요:
        {{
            "title_suggestions": ["개선된 제목 1", "개선된 제목 2", "개선된 제목 3"],
            "meta_description_suggestions": ["개선된 메타 설명 1", "개선된 메타 설명 2"],
            "content_improvements": [
                {{"section": "섹션명", "current": "현재 내용", "improved": "개선된 내용", "reason": "개선 이유"}}
            ],
            "keyword_integration": [
                {{"keyword": "키워드", "current_usage": 현재_사용_횟수, "recommended_usage": 권장_사용_횟수, "placement_suggestions": ["배치 제안"]}}
            ],
            "heading_structure": [
                {{"level": "H1", "current": "현재 제목", "improved": "개선된 제목"}},
                {{"level": "H2", "current": "현재 부제목", "improved": "개선된 부제목"}}
            ],
            "readability_improvements": ["가독성 개선 제안"],
            "internal_linking_opportunities": ["내부 링크 기회"],
            "content_gaps": ["누락된 주요 주제들"]
        }}
        """

        try:
            response = await self._generate_content_async(prompt)
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {
                    "title_suggestions": ["AI 분석 중 오류 발생"],
                    "meta_description_suggestions": ["AI 분석 중 오류 발생"],
                    "content_improvements": [],
                    "keyword_integration": [],
                    "heading_structure": [],
                    "readability_improvements": [],
                    "internal_linking_opportunities": [],
                    "content_gaps": [],
                    "raw_response": response
                }

        except Exception as e:
            return {
                "error": f"Gemini AI 호출 실패: {str(e)}",
                "title_suggestions": [],
                "meta_description_suggestions": [],
                "content_improvements": [],
                "keyword_integration": [],
                "heading_structure": [],
                "readability_improvements": [],
                "internal_linking_opportunities": [],
                "content_gaps": []
            }

    async def analyze_competitor_content(
        self,
        your_content: str,
        competitor_contents: List[Dict[str, str]],
        target_keywords: List[str]
    ) -> Dict[str, Any]:
        """
        경쟁사 콘텐츠 분석 및 차별화 전략 제안
        Args:
            your_content: 자사 콘텐츠
            competitor_contents: 경쟁사 콘텐츠 목록 [{"domain": "", "content": ""}]
            target_keywords: 타겟 키워드
        Returns:
            Dict: 경쟁사 분석 및 차별화 전략
        """
        competitor_summary = "\n\n".join([
            f"경쟁사 {comp['domain']}:\n{comp['content'][:500]}..."
            for comp in competitor_contents[:3]  # 최대 3개까지만
        ])

        prompt = f"""
        SEO 전문가로서 경쟁사 분석을 수행하고 차별화 전략을 제안해주세요.

        자사 콘텐츠:
        {your_content[:1000]}...

        경쟁사 콘텐츠:
        {competitor_summary}

        타겟 키워드: {', '.join(target_keywords)}

        JSON 형식으로 분석 결과를 제공해주세요:
        {{
            "content_gaps": ["경쟁사가 다루지 않는 주제들"],
            "competitive_advantages": ["자사의 강점"],
            "improvement_opportunities": ["개선 기회"],
            "unique_angles": ["차별화된 접근 방법"],
            "keyword_opportunities": ["경쟁사가 놓친 키워드 기회"],
            "content_length_analysis": {{"your_length": 0, "competitor_avg": 0, "recommendation": ""}},
            "differentiation_strategy": ["차별화 전략 제안"]
        }}
        """

        try:
            response = await self._generate_content_async(prompt)
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {
                    "content_gaps": [],
                    "competitive_advantages": [],
                    "improvement_opportunities": [],
                    "unique_angles": [],
                    "keyword_opportunities": [],
                    "content_length_analysis": {"recommendation": "분석 실패"},
                    "differentiation_strategy": [],
                    "raw_response": response
                }

        except Exception as e:
            return {
                "error": f"Gemini AI 호출 실패: {str(e)}",
                "content_gaps": [],
                "competitive_advantages": [],
                "improvement_opportunities": [],
                "unique_angles": [],
                "keyword_opportunities": [],
                "content_length_analysis": {"recommendation": "AI 분석 실패"},
                "differentiation_strategy": []
            }

    def _create_seo_analysis_prompt(
        self,
        seo_analysis: Dict[str, Any],
        project_domain: str,
        project_description: str
    ) -> str:
        """SEO 분석 결과를 바탕으로 AI 프롬프트 생성"""

        analysis_summary = f"""
        웹사이트: {project_domain}
        프로젝트 설명: {project_description}

        SEO 분석 결과:
        - 전체 점수: {seo_analysis.get('overall_score', 'N/A')}점
        - 크롤링된 페이지 수: {seo_analysis.get('total_pages', 0)}개
        - 발견된 이슈 수: {seo_analysis.get('total_issues', 0)}개

        주요 이슈:
        """

        # 이슈 정보 추가
        issues = seo_analysis.get('issues', [])
        for issue in issues[:10]:  # 상위 10개 이슈만
            analysis_summary += f"\n- {issue.get('type', 'Unknown')}: {issue.get('description', 'No description')}"

        prompt = f"""
        당신은 SEO 전문가입니다. 다음 웹사이트의 SEO 분석 결과를 바탕으로 구체적이고 실행 가능한 개선 방안을 제안해주세요.

        {analysis_summary}

        다음 JSON 형식으로 응답해주세요:
        {{
            "priority_actions": [
                "가장 우선순위가 높은 개선사항 3-5개 (구체적인 액션 아이템)"
            ],
            "content_improvements": [
                {{"issue": "문제점", "solution": "해결방법", "impact": "예상 효과", "difficulty": "쉬움/보통/어려움"}}
            ],
            "technical_fixes": [
                {{"issue": "기술적 문제", "solution": "해결방법", "priority": "높음/보통/낮음"}}
            ],
            "keyword_suggestions": [
                {{"keyword": "추천 키워드", "reason": "추천 이유", "difficulty": "경쟁도"}}
            ],
            "performance_optimizations": [
                {{"area": "성능 개선 영역", "action": "수행할 작업", "expected_improvement": "예상 개선 효과"}}
            ],
            "estimated_timeline": "전체 개선작업 예상 소요시간",
            "expected_score_improvement": "예상 점수 향상폭 (점수 범위)",
            "ai_analysis_summary": "전체 분석 요약 및 추가 조언"
        }}

        모든 제안은 구체적이고 실행 가능해야 하며, 한국어로 작성해주세요.
        """

        return prompt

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

class SEOAIAnalyzer:
    """SEO 분석과 AI 추천을 결합하는 통합 분석기"""

    def __init__(self, gemini_service: GeminiAIService):
        self.gemini_service = gemini_service

    async def create_comprehensive_report(
        self,
        seo_analysis: Dict[str, Any],
        project_domain: str,
        project_description: str = ""
    ) -> Dict[str, Any]:
        """
        SEO 분석 결과와 AI 추천을 결합한 종합 리포트 생성
        Args:
            seo_analysis: SEO 분석 결과
            project_domain: 프로젝트 도메인
            project_description: 프로젝트 설명
        Returns:
            Dict: 종합 분석 리포트
        """
        # AI 추천사항 생성
        ai_recommendations = await self.gemini_service.generate_seo_recommendations(
            seo_analysis, project_domain, project_description
        )

        # 종합 리포트 구성
        comprehensive_report = {
            "analysis_summary": {
                "domain": project_domain,
                "analysis_date": datetime.now().isoformat(),
                "overall_score": seo_analysis.get('overall_score', 0),
                "total_issues": seo_analysis.get('total_issues', 0),
                "pages_analyzed": seo_analysis.get('total_pages', 0)
            },
            "seo_analysis": seo_analysis,
            "ai_recommendations": ai_recommendations,
            "action_plan": self._create_action_plan(seo_analysis, ai_recommendations),
            "report_metadata": {
                "generated_by": "Signal SEO + Gemini AI",
                "version": "1.0",
                "language": "ko"
            }
        }

        return comprehensive_report

    def _create_action_plan(
        self,
        seo_analysis: Dict[str, Any],
        ai_recommendations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """SEO 분석과 AI 추천을 바탕으로 실행 계획 수립"""

        action_plan = {
            "immediate_actions": [],  # 즉시 실행 가능한 작업
            "short_term_goals": [],   # 1-2주 내 완료 목표
            "long_term_goals": [],    # 1-3개월 내 완료 목표
            "resource_requirements": {
                "technical_expertise": "필요한 기술적 전문성",
                "estimated_hours": "예상 작업 시간",
                "tools_needed": ["필요한 도구들"]
            }
        }

        # AI 추천사항에서 우선순위 작업 추출
        priority_actions = ai_recommendations.get('priority_actions', [])
        for i, action in enumerate(priority_actions):
            if i < 2:  # 상위 2개는 즉시 실행
                action_plan["immediate_actions"].append(action)
            elif i < 4:  # 3-4번째는 단기 목표
                action_plan["short_term_goals"].append(action)
            else:  # 나머지는 장기 목표
                action_plan["long_term_goals"].append(action)

        return action_plan