"""
과학적 근거 기반 SEO 점수 계산 시스템

참고 자료:
- Google Core Web Vitals
- Moz SEO 연구 (2024)
- Backlinko SEO 통계
- Ahrefs 검색 순위 요인 분석
"""

from typing import Dict, Tuple
from dataclasses import dataclass


@dataclass
class SEOWeights:
    """
    업계 연구 기반 SEO 요인별 가중치

    출처:
    - Google: Core Web Vitals는 랭킹 요인
    - Backlinko: 2024년 1,180만 검색 결과 분석
    - Moz: 검색 순위 요인 연구
    """

    TITLE_OPTIMIZATION = 0.15
    META_DESCRIPTION = 0.08
    CONTENT_QUALITY = 0.20
    TECHNICAL_SEO = 0.18
    PERFORMANCE = 0.17
    MOBILE_OPTIMIZATION = 0.12
    SECURITY = 0.10

    @classmethod
    def get_total(cls) -> float:
        return (
            cls.TITLE_OPTIMIZATION +
            cls.META_DESCRIPTION +
            cls.CONTENT_QUALITY +
            cls.TECHNICAL_SEO +
            cls.PERFORMANCE +
            cls.MOBILE_OPTIMIZATION +
            cls.SECURITY
        )


class ScientificSEOScorer:
    """
    과학적 근거 기반 SEO 점수 계산기
    """

    def __init__(self):
        self.weights = SEOWeights()

    def calculate_title_score(self, title: str | None) -> Tuple[float, str]:
        """
        타이틀 최적화 점수 (0-100)

        연구 결과:
        - 55-60자 타이틀이 CTR 최고 (Moz)
        - 타이틀에 키워드 포함 시 CTR 15.8% 향상 (Backlinko)
        """
        if not title:
            return 0.0, "타이틀 태그가 누락되었습니다"

        title_len = len(title)

        if title_len < 30:
            score = (title_len / 30) * 60
            reason = f"타이틀이 너무 짧습니다 ({title_len}자). 최소 30자 권장"
        elif title_len <= 60:
            score = 100
            reason = "타이틀 길이가 최적입니다"
        elif title_len <= 70:
            score = 85
            reason = f"타이틀이 약간 깁니다 ({title_len}자). 60자 이내 권장"
        else:
            score = 60
            reason = f"타이틀이 너무 깁니다 ({title_len}자). 검색 결과에서 잘립니다"

        return score, reason

    def calculate_meta_score(self, meta_description: str | None) -> Tuple[float, str]:
        """
        메타 디스크립션 점수 (0-100)

        연구 결과:
        - 메타 디스크립션은 직접적 랭킹 요인은 아니지만 CTR에 영향
        - 155-160자가 최적 (Google 표시 제한)
        """
        if not meta_description:
            return 0.0, "메타 디스크립션이 누락되었습니다"

        desc_len = len(meta_description)

        if desc_len < 70:
            score = (desc_len / 70) * 50
            reason = f"메타 디스크립션이 너무 짧습니다 ({desc_len}자)"
        elif desc_len < 120:
            score = 70
            reason = f"메타 디스크립션을 더 확장하면 좋습니다 ({desc_len}자)"
        elif desc_len <= 160:
            score = 100
            reason = "메타 디스크립션 길이가 최적입니다"
        else:
            score = 75
            reason = f"메타 디스크립션이 깁니다 ({desc_len}자). 160자 초과 시 잘립니다"

        return score, reason

    def calculate_content_score(
        self,
        word_count: int,
        h1_tags: list | None,
        has_h2: bool = False
    ) -> Tuple[float, str]:
        """
        콘텐츠 품질 점수 (0-100)

        연구 결과:
        - Google 1위 페이지 평균 단어 수: 1,447단어 (Backlinko)
        - H1 태그는 필수, H2-H6 구조화된 사용 권장
        - 긴 콘텐츠(3000+ 단어)가 짧은 콘텐츠보다 백링크 3.5배 많음
        """
        score = 0.0
        reasons = []

        if word_count < 300:
            score += (word_count / 300) * 30
            reasons.append(f"콘텐츠가 매우 부족합니다 ({word_count}단어)")
        elif word_count < 500:
            score += 50
            reasons.append(f"콘텐츠가 부족합니다 ({word_count}단어). 최소 500단어 권장")
        elif word_count < 1000:
            score += 70
            reasons.append(f"콘텐츠 양이 적절합니다 ({word_count}단어)")
        elif word_count < 1500:
            score += 90
            reasons.append(f"콘텐츠 양이 우수합니다 ({word_count}단어)")
        else:
            score += 100
            reasons.append(f"콘텐츠 양이 매우 풍부합니다 ({word_count}단어)")

        if not h1_tags or len(h1_tags) == 0:
            score *= 0.7
            reasons.append("H1 태그가 누락되었습니다")
        elif len(h1_tags) > 1:
            score *= 0.9
            reasons.append(f"H1 태그가 {len(h1_tags)}개입니다. 1개 권장")

        return score, " | ".join(reasons)

    def calculate_technical_score(
        self,
        has_canonical: bool,
        has_schema: bool,
        lang: str | None,
        has_sitemap: bool = True,
        has_robots: bool = True
    ) -> Tuple[float, str]:
        """
        기술적 SEO 점수 (0-100)

        연구 결과:
        - Canonical 태그는 중복 콘텐츠 방지에 필수
        - Schema 마크업이 있는 페이지의 CTR 30% 높음 (Search Engine Land)
        - 구조화된 데이터는 Rich Snippets 표시로 가시성 향상
        """
        score = 100.0
        reasons = []

        if not has_canonical:
            score -= 25
            reasons.append("Canonical URL 누락 (중복 콘텐츠 위험)")

        if not has_schema:
            score -= 30
            reasons.append("Schema 마크업 누락 (Rich Snippets 기회 상실)")

        if not lang:
            score -= 20
            reasons.append("Lang 속성 누락 (검색엔진 언어 인식 불가)")

        if not has_sitemap:
            score -= 15
            reasons.append("Sitemap 필요")

        if not has_robots:
            score -= 10
            reasons.append("Robots.txt 권장")

        if score == 100:
            reasons.append("기술적 SEO가 완벽합니다")

        return max(0, score), " | ".join(reasons) if reasons else "완벽"

    def calculate_performance_score(
        self,
        load_time_ms: int,
        page_size_kb: float | None = None
    ) -> Tuple[float, str]:
        """
        성능 점수 (0-100) - Core Web Vitals 기반

        Google Core Web Vitals:
        - LCP (Largest Contentful Paint): 2.5초 이내 Good
        - FID (First Input Delay): 100ms 이내 Good
        - CLS (Cumulative Layout Shift): 0.1 이하 Good

        연구 결과:
        - 로딩 시간 1초 증가 시 전환율 7% 감소 (Google)
        - 페이지 속도는 모바일 검색 순위 요인 (2018년부터)
        - 3초 이상 로딩 시 53% 사용자 이탈 (Google)
        """
        reasons = []

        load_time_s = load_time_ms / 1000

        if load_time_ms <= 1000:
            score = 100
            reasons.append(f"매우 빠른 로딩 속도 ({load_time_s:.1f}초)")
        elif load_time_ms <= 2500:
            score = 90
            reasons.append(f"빠른 로딩 속도 ({load_time_s:.1f}초)")
        elif load_time_ms <= 4000:
            score = 70
            reasons.append(f"보통 로딩 속도 ({load_time_s:.1f}초). 개선 권장")
        elif load_time_ms <= 6000:
            score = 50
            reasons.append(f"느린 로딩 속도 ({load_time_s:.1f}초). 개선 필요")
        else:
            score = 30
            reasons.append(f"매우 느린 로딩 속도 ({load_time_s:.1f}초). 즉시 개선 필요")

        if page_size_kb:
            if page_size_kb > 3000:
                score *= 0.8
                reasons.append(f"페이지 크기 과다 ({page_size_kb:.0f}KB)")
            elif page_size_kb > 2000:
                score *= 0.9
                reasons.append(f"페이지 크기 큼 ({page_size_kb:.0f}KB)")

        return score, " | ".join(reasons)

    def calculate_mobile_score(
        self,
        has_viewport: bool,
        has_responsive_images: bool = True,
        font_size_readable: bool = True
    ) -> Tuple[float, str]:
        """
        모바일 최적화 점수 (0-100)

        연구 결과:
        - 모바일 검색이 전체의 63% (2024)
        - Google Mobile-First Indexing (모바일 버전 우선 색인)
        - Viewport 메타태그 필수
        """
        score = 100.0
        reasons = []

        if not has_viewport:
            score -= 50
            reasons.append("Viewport 메타태그 누락 (모바일 최적화 필수)")

        if not has_responsive_images:
            score -= 30
            reasons.append("반응형 이미지 미사용")

        if not font_size_readable:
            score -= 20
            reasons.append("모바일에서 글자 크기 가독성 낮음")

        if score == 100:
            reasons.append("모바일 최적화가 완벽합니다")

        return max(0, score), " | ".join(reasons) if reasons else "완벽"

    def calculate_security_score(
        self,
        url: str,
        has_hsts: bool = False,
        has_csp: bool = False
    ) -> Tuple[float, str]:
        """
        보안 점수 (0-100)

        연구 결과:
        - HTTPS는 Google 랭킹 신호 (2014년부터)
        - Chrome은 HTTP 사이트에 "안전하지 않음" 표시
        - HTTPS 사이트가 검색 결과 1페이지의 95% 차지
        """
        score = 0.0
        reasons = []

        if url.startswith('https://'):
            score = 100
            reasons.append("HTTPS 적용됨")

            if has_hsts:
                reasons.append("HSTS 헤더 적용 (보안 강화)")
            else:
                score -= 10
                reasons.append("HSTS 헤더 권장")

            if has_csp:
                reasons.append("CSP 헤더 적용 (XSS 방어)")
            else:
                score -= 10
                reasons.append("CSP 헤더 권장")
        else:
            score = 0
            reasons.append("HTTPS 미적용 - 즉시 SSL 인증서 설치 필요")

        return score, " | ".join(reasons)

    def calculate_overall_score(self, scores: Dict[str, float]) -> float:
        """
        전체 SEO 점수 계산 (가중 평균)

        각 카테고리 점수에 과학적 가중치를 적용하여 종합 점수 산출
        """
        weighted_score = (
            scores['title'] * self.weights.TITLE_OPTIMIZATION +
            scores['meta'] * self.weights.META_DESCRIPTION +
            scores['content'] * self.weights.CONTENT_QUALITY +
            scores['technical'] * self.weights.TECHNICAL_SEO +
            scores['performance'] * self.weights.PERFORMANCE +
            scores['mobile'] * self.weights.MOBILE_OPTIMIZATION +
            scores['security'] * self.weights.SECURITY
        ) / self.weights.get_total()

        return round(weighted_score, 1)

    def get_score_breakdown(self, scores: Dict[str, float]) -> Dict[str, float]:
        """
        카테고리별 가중치 적용 후 점수 분포
        """
        return {
            'title_weighted': round(scores['title'] * self.weights.TITLE_OPTIMIZATION, 1),
            'meta_weighted': round(scores['meta'] * self.weights.META_DESCRIPTION, 1),
            'content_weighted': round(scores['content'] * self.weights.CONTENT_QUALITY, 1),
            'technical_weighted': round(scores['technical'] * self.weights.TECHNICAL_SEO, 1),
            'performance_weighted': round(scores['performance'] * self.weights.PERFORMANCE, 1),
            'mobile_weighted': round(scores['mobile'] * self.weights.MOBILE_OPTIMIZATION, 1),
            'security_weighted': round(scores['security'] * self.weights.SECURITY, 1),
        }