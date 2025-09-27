from typing import List, Dict, Any, Tuple
from app.services.crawler import PageData
from app.services.seo_scoring import ScientificSEOScorer
from sqlalchemy.orm import Session
from app.models.issue_type import IssueType
import re
from collections import Counter

class SEOAnalyzer:
    def __init__(self, db: Session):
        self.db = db
        self.issue_types_cache = {}
        self.scorer = ScientificSEOScorer()
        self._load_issue_types()

    def _load_issue_types(self):
        issue_types = self.db.query(IssueType).filter(IssueType.is_active == True).all()
        for issue_type in issue_types:
            self.issue_types_cache[issue_type.code] = issue_type

    def extract_keywords(self, page_data: PageData) -> List[str]:
        text = ""
        if page_data.title:
            text += page_data.title + " "
        if page_data.h1_tags:
            text += " ".join(page_data.h1_tags) + " "
        if page_data.meta_description:
            text += page_data.meta_description + " "

        words = re.findall(r'\b[가-힣a-zA-Z]{2,}\b', text.lower())

        stopwords = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'a', 'an',
                     '이', '그', '저', '것', '등', '및', '를', '을', '가', '이', '에', '의', '는', '은'}
        filtered_words = [w for w in words if w not in stopwords and len(w) > 2]

        word_freq = Counter(filtered_words)
        keywords = [word for word, freq in word_freq.most_common(10)]

        return keywords

    def calculate_seo_score(self, page_data: PageData, issues: List[Dict]) -> float:
        """
        과학적 근거 기반 SEO 점수 계산
        """
        title_score, _ = self.scorer.calculate_title_score(page_data.title)
        meta_score, _ = self.scorer.calculate_meta_score(page_data.meta_description)
        content_score, _ = self.scorer.calculate_content_score(
            page_data.word_count,
            page_data.h1_tags
        )
        technical_score, _ = self.scorer.calculate_technical_score(
            bool(page_data.canonical_url),
            page_data.has_schema_markup,
            page_data.lang
        )
        performance_score, _ = self.scorer.calculate_performance_score(
            page_data.load_time_ms,
            page_data.page_size_kb
        )
        mobile_score, _ = self.scorer.calculate_mobile_score(
            page_data.has_viewport_meta
        )
        security_score, _ = self.scorer.calculate_security_score(page_data.url)

        scores = {
            'title': title_score,
            'meta': meta_score,
            'content': content_score,
            'technical': technical_score,
            'performance': performance_score,
            'mobile': mobile_score,
            'security': security_score
        }

        overall_score = self.scorer.calculate_overall_score(scores)

        return overall_score

    def estimate_traffic(self, seo_score: float, keywords: List[str]) -> int:
        base_traffic = int((seo_score / 100) * 5000)

        keyword_bonus = len(keywords) * 200

        estimated = base_traffic + keyword_bonus

        return max(0, estimated)

    def generate_action_items(self, page_data: PageData, seo_score: float) -> List[Dict[str, Any]]:
        actions = []

        if not page_data.title:
            actions.append({
                'priority': 'critical',
                'category': 'title',
                'issue': '타이틀 태그 누락',
                'recommendation': '페이지 내용을 설명하는 30-60자 길이의 타이틀을 추가하세요.',
                'impact': 'high'
            })
        elif len(page_data.title) < 30:
            actions.append({
                'priority': 'high',
                'category': 'title',
                'issue': f'타이틀이 너무 짧습니다 ({len(page_data.title)}자)',
                'recommendation': f'타이틀을 30-60자로 확장하세요. 현재: "{page_data.title}"',
                'impact': 'medium'
            })
        elif len(page_data.title) > 60:
            actions.append({
                'priority': 'medium',
                'category': 'title',
                'issue': f'타이틀이 너무 깁니다 ({len(page_data.title)}자)',
                'recommendation': f'타이틀을 60자 이내로 축소하세요. 검색 결과에서 잘릴 수 있습니다.',
                'impact': 'medium'
            })

        if not page_data.meta_description:
            actions.append({
                'priority': 'high',
                'category': 'meta',
                'issue': '메타 디스크립션 누락',
                'recommendation': '페이지를 요약하는 120-160자의 메타 디스크립션을 추가하세요.',
                'impact': 'high'
            })
        elif len(page_data.meta_description) < 120:
            actions.append({
                'priority': 'medium',
                'category': 'meta',
                'issue': f'메타 디스크립션이 너무 짧습니다 ({len(page_data.meta_description)}자)',
                'recommendation': '120-160자로 확장하여 더 많은 정보를 제공하세요.',
                'impact': 'medium'
            })

        if not page_data.h1_tags:
            actions.append({
                'priority': 'high',
                'category': 'heading',
                'issue': 'H1 태그 누락',
                'recommendation': '페이지의 주제를 나타내는 H1 태그를 추가하세요.',
                'impact': 'high'
            })
        elif len(page_data.h1_tags) > 1:
            actions.append({
                'priority': 'medium',
                'category': 'heading',
                'issue': f'H1 태그가 {len(page_data.h1_tags)}개 있습니다',
                'recommendation': 'H1 태그는 페이지당 1개만 사용하는 것이 권장됩니다.',
                'impact': 'low'
            })

        if page_data.word_count < 300:
            actions.append({
                'priority': 'high',
                'category': 'content',
                'issue': f'콘텐츠가 부족합니다 ({page_data.word_count}단어)',
                'recommendation': '최소 300단어 이상의 의미있는 콘텐츠를 추가하세요.',
                'impact': 'high'
            })

        if page_data.load_time_ms > 3000:
            actions.append({
                'priority': 'critical',
                'category': 'performance',
                'issue': f'페이지 로딩 속도가 느립니다 ({page_data.load_time_ms}ms)',
                'recommendation': '이미지 최적화, 캐싱, CDN 사용을 검토하세요. 3초 이내 로딩 권장.',
                'impact': 'high'
            })
        elif page_data.load_time_ms > 2000:
            actions.append({
                'priority': 'medium',
                'category': 'performance',
                'issue': f'페이지 로딩 속도 개선 필요 ({page_data.load_time_ms}ms)',
                'recommendation': '2초 이내 로딩을 목표로 최적화하세요.',
                'impact': 'medium'
            })

        if page_data.images_without_alt > 0:
            actions.append({
                'priority': 'high',
                'category': 'accessibility',
                'issue': f'{page_data.images_without_alt}개의 이미지에 alt 속성이 없습니다',
                'recommendation': '모든 이미지에 설명적인 alt 텍스트를 추가하세요.',
                'impact': 'medium'
            })

        if not page_data.url.startswith('https://'):
            actions.append({
                'priority': 'critical',
                'category': 'security',
                'issue': 'HTTPS가 적용되지 않았습니다',
                'recommendation': 'SSL 인증서를 설치하고 HTTPS로 전환하세요.',
                'impact': 'high'
            })

        if not page_data.has_viewport_meta:
            actions.append({
                'priority': 'high',
                'category': 'mobile',
                'issue': 'viewport 메타 태그 누락',
                'recommendation': '<meta name="viewport" content="width=device-width, initial-scale=1">를 추가하세요.',
                'impact': 'high'
            })

        if not page_data.canonical_url:
            actions.append({
                'priority': 'medium',
                'category': 'seo',
                'issue': 'Canonical URL 누락',
                'recommendation': '중복 콘텐츠 문제를 방지하기 위해 canonical 태그를 추가하세요.',
                'impact': 'medium'
            })

        if not page_data.has_schema_markup:
            actions.append({
                'priority': 'low',
                'category': 'schema',
                'issue': '구조화된 데이터(Schema.org) 누락',
                'recommendation': 'JSON-LD 형식의 구조화된 데이터를 추가하여 검색 결과를 향상시키세요.',
                'impact': 'low'
            })

        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        actions.sort(key=lambda x: priority_order[x['priority']])

        return actions

    def analyze_page(self, page_data: PageData) -> List[Dict[str, Any]]:
        issues = []

        if not page_data.title:
            issues.append(self._create_issue('MISSING_TITLE', {}))
        elif len(page_data.title) < 30:
            issues.append(self._create_issue('SHORT_TITLE', {'title': page_data.title, 'length': len(page_data.title)}))
        elif len(page_data.title) > 60:
            issues.append(self._create_issue('LONG_TITLE', {'title': page_data.title, 'length': len(page_data.title)}))

        if not page_data.meta_description:
            issues.append(self._create_issue('MISSING_META_DESC', {}))
        elif len(page_data.meta_description) < 120:
            issues.append(self._create_issue('SHORT_META_DESC', {'length': len(page_data.meta_description)}))
        elif len(page_data.meta_description) > 160:
            issues.append(self._create_issue('LONG_META_DESC', {'length': len(page_data.meta_description)}))

        if not page_data.h1_tags:
            issues.append(self._create_issue('MISSING_H1', {}))
        elif len(page_data.h1_tags) > 1:
            issues.append(self._create_issue('MULTIPLE_H1', {'h1_count': len(page_data.h1_tags), 'h1_tags': page_data.h1_tags}))

        if page_data.images_without_alt > 0:
            issues.append(self._create_issue('MISSING_ALT', {
                'total_images': page_data.total_images,
                'images_without_alt': page_data.images_without_alt
            }))

        if page_data.broken_links > 0:
            issues.append(self._create_issue('BROKEN_LINK', {'broken_links_count': page_data.broken_links}))

        if page_data.load_time_ms > 3000:
            issues.append(self._create_issue('SLOW_LOAD', {'load_time_ms': page_data.load_time_ms}))

        if not page_data.has_viewport_meta:
            issues.append(self._create_issue('NO_MOBILE_VIEWPORT', {}))

        if not page_data.canonical_url:
            issues.append(self._create_issue('NO_CANONICAL', {}))

        if not page_data.has_schema_markup:
            issues.append(self._create_issue('NO_SCHEMA', {}))

        if page_data.word_count < 300:
            issues.append(self._create_issue('THIN_CONTENT', {'word_count': page_data.word_count}))

        if not page_data.url.startswith('https://'):
            issues.append(self._create_issue('NO_HTTPS', {'url': page_data.url}))

        if page_data.internal_links + page_data.external_links > 100:
            issues.append(self._create_issue('TOO_MANY_LINKS', {
                'total_links': page_data.internal_links + page_data.external_links
            }))

        if not page_data.lang:
            issues.append(self._create_issue('MISSING_LANG', {}))

        return issues

    def _create_issue(self, code: str, details: Dict[str, Any]) -> Dict[str, Any]:
        issue_type = self.issue_types_cache.get(code)
        if not issue_type:
            return None

        return {
            'issue_type_id': issue_type.id,
            'details': details
        }