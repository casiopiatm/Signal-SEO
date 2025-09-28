"""
Task Prioritizer
TODO 항목의 우선순위를 과학적으로 계산하고 정렬
"""

from typing import List, Dict, Any
import math


class TaskPrioritizer:
    """TODO 작업 우선순위 계산 엔진"""

    def __init__(
        self,
        hourly_cost: int = 50000,
        traffic_weight: float = 0.6,
        conversion_weight: float = 0.3,
        momentum_weight: float = 0.1
    ):
        """
        초기화
        Args:
            hourly_cost: 시간당 작업 비용 (원)
            traffic_weight: 트래픽 증가 가중치
            conversion_weight: 전환 증가 가중치
            momentum_weight: 트렌드 모멘텀 가중치
        """
        self.hourly_cost = hourly_cost
        self.traffic_weight = traffic_weight
        self.conversion_weight = conversion_weight
        self.momentum_weight = momentum_weight

    def calculate_priority_score(self, todo: Dict[str, Any]) -> float:
        """
        TODO 항목의 우선순위 점수 계산

        Args:
            todo: TODO 항목

        Returns:
            float: 우선순위 점수 (높을수록 우선순위 높음)
        """
        impact_score = self._calculate_impact_score(todo)
        effort_cost = self._calculate_effort_cost(todo)

        priority_score = impact_score / (effort_cost + 0.01)

        return round(priority_score, 2)

    def _calculate_impact_score(self, todo: Dict[str, Any]) -> float:
        """
        임팩트 점수 계산

        Args:
            todo: TODO 항목

        Returns:
            float: 임팩트 점수
        """
        traffic_gain = todo.get('estimated_traffic_gain', 0)
        conversions = todo.get('estimated_conversions', 0)
        momentum = todo.get('momentum', 0.5)

        traffic_normalized = self._normalize(traffic_gain, max_value=5000)
        conversion_normalized = self._normalize(conversions, max_value=100)
        momentum_normalized = momentum

        impact_score = (
            traffic_normalized * self.traffic_weight +
            conversion_normalized * self.conversion_weight +
            momentum_normalized * self.momentum_weight
        )

        return impact_score

    def _calculate_effort_cost(self, todo: Dict[str, Any]) -> float:
        """
        작업 비용 계산

        Args:
            todo: TODO 항목

        Returns:
            float: 작업 비용
        """
        effort_hours = todo.get('effort_hours', 1)
        complexity_factor = self._get_complexity_factor(todo.get('type', 'update_meta'))

        effort_cost = effort_hours * complexity_factor

        return effort_cost

    def _get_complexity_factor(self, task_type: str) -> float:
        """
        작업 타입별 복잡도 계수

        Args:
            task_type: 작업 타입

        Returns:
            float: 복잡도 계수 (1.0 ~ 3.0)
        """
        complexity_map = {
            'update_meta': 1.0,
            'fix_technical': 1.5,
            'improve_content': 2.0,
            'create_page': 2.5,
            'add_schema': 1.2
        }

        return complexity_map.get(task_type, 2.0)

    def _normalize(self, value: float, max_value: float = 1.0, min_value: float = 0.0) -> float:
        """
        값을 0-1 범위로 정규화

        Args:
            value: 정규화할 값
            max_value: 최대값
            min_value: 최소값

        Returns:
            float: 정규화된 값 (0-1)
        """
        if max_value == min_value:
            return 0.5

        normalized = (value - min_value) / (max_value - min_value)
        return max(0.0, min(1.0, normalized))

    def calculate_roi(self, todo: Dict[str, Any]) -> float:
        """
        ROI (투자 대비 수익) 계산

        Args:
            todo: TODO 항목

        Returns:
            float: ROI 비율
        """
        estimated_revenue = todo.get('estimated_revenue', 0)
        effort_hours = todo.get('effort_hours', 1)
        complexity_factor = self._get_complexity_factor(todo.get('type', 'update_meta'))

        investment = effort_hours * complexity_factor * self.hourly_cost

        if investment == 0:
            return 0.0

        roi = (estimated_revenue - investment) / investment

        return round(roi, 2)

    def assign_priority_level(self, todo: Dict[str, Any]) -> str:
        """
        TODO 항목에 우선순위 레벨 할당

        Args:
            todo: TODO 항목

        Returns:
            str: 우선순위 레벨 (critical/high/medium/low)
        """
        roi = self.calculate_roi(todo)
        traffic_gain = todo.get('estimated_traffic_gain', 0)
        effort_hours = todo.get('effort_hours', 1)

        if roi > 100 and traffic_gain > 2000 and effort_hours < 8:
            return 'critical'
        elif roi > 50 and traffic_gain > 1000:
            return 'high'
        elif roi > 20 and traffic_gain > 500:
            return 'medium'
        else:
            return 'low'

    def enrich_todos_with_priority(self, todos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        TODO 리스트에 우선순위 정보 추가

        Args:
            todos: TODO 리스트

        Returns:
            List[Dict]: 우선순위 정보가 추가된 TODO 리스트
        """
        for todo in todos:
            todo['priority_score'] = self.calculate_priority_score(todo)
            todo['roi'] = self.calculate_roi(todo)

            if 'priority' not in todo or not todo['priority']:
                todo['priority'] = self.assign_priority_level(todo)

            todo['impact_score'] = self._calculate_impact_score(todo)
            todo['effort_cost'] = self._calculate_effort_cost(todo)

        return todos

    def sort_todos(self, todos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        TODO 리스트를 우선순위 순으로 정렬

        Args:
            todos: TODO 리스트

        Returns:
            List[Dict]: 정렬된 TODO 리스트
        """
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}

        sorted_todos = sorted(
            todos,
            key=lambda x: (
                priority_order.get(x.get('priority', 'low'), 3),
                -x.get('priority_score', 0),
                -x.get('roi', 0),
                -x.get('estimated_revenue', 0)
            )
        )

        return sorted_todos

    def filter_by_priority(
        self,
        todos: List[Dict[str, Any]],
        priority_levels: List[str]
    ) -> List[Dict[str, Any]]:
        """
        우선순위 레벨로 TODO 필터링

        Args:
            todos: TODO 리스트
            priority_levels: 필터링할 우선순위 레벨 리스트

        Returns:
            List[Dict]: 필터링된 TODO 리스트
        """
        return [
            todo for todo in todos
            if todo.get('priority', 'low') in priority_levels
        ]

    def get_priority_summary(self, todos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        TODO 리스트의 우선순위 요약 통계

        Args:
            todos: TODO 리스트

        Returns:
            Dict: 요약 통계
        """
        priority_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        total_estimated_revenue = 0
        total_estimated_traffic = 0
        total_effort_hours = 0

        for todo in todos:
            priority = todo.get('priority', 'low')
            priority_counts[priority] = priority_counts.get(priority, 0) + 1

            total_estimated_revenue += todo.get('estimated_revenue', 0)
            total_estimated_traffic += todo.get('estimated_traffic_gain', 0)
            total_effort_hours += todo.get('effort_hours', 0)

        avg_roi = sum(todo.get('roi', 0) for todo in todos) / len(todos) if todos else 0

        return {
            'total_todos': len(todos),
            'priority_breakdown': priority_counts,
            'total_estimated_revenue': total_estimated_revenue,
            'total_estimated_traffic': total_estimated_traffic,
            'total_effort_hours': round(total_effort_hours, 1),
            'average_roi': round(avg_roi, 2),
            'estimated_timeline_days': math.ceil(total_effort_hours / 8)
        }


class ROICalculator:
    """ROI 계산 전용 클래스"""

    @staticmethod
    def calculate_traffic_value(
        traffic_gain: int,
        conversion_rate: float = 0.01,
        avg_order_value: float = 50000
    ) -> Dict[str, Any]:
        """
        트래픽 증가의 가치 계산

        Args:
            traffic_gain: 예상 트래픽 증가량
            conversion_rate: 전환율
            avg_order_value: 평균 주문 금액

        Returns:
            Dict: 트래픽 가치 분석
        """
        conversions = traffic_gain * conversion_rate
        revenue = conversions * avg_order_value

        return {
            'traffic_gain': traffic_gain,
            'estimated_conversions': round(conversions, 1),
            'estimated_revenue': int(revenue),
            'conversion_rate_used': conversion_rate,
            'avg_order_value_used': avg_order_value
        }

    @staticmethod
    def calculate_keyword_value(
        search_volume: int,
        expected_rank_position: int = 5,
        ctr_by_position: Dict[int, float] = None
    ) -> int:
        """
        키워드 검색량 기반 예상 트래픽 계산

        Args:
            search_volume: 월간 검색량
            expected_rank_position: 예상 순위
            ctr_by_position: 순위별 CTR 맵

        Returns:
            int: 예상 월간 트래픽
        """
        if ctr_by_position is None:
            ctr_by_position = {
                1: 0.316,
                2: 0.158,
                3: 0.108,
                4: 0.077,
                5: 0.059,
                6: 0.045,
                7: 0.037,
                8: 0.031,
                9: 0.027,
                10: 0.024
            }

        ctr = ctr_by_position.get(expected_rank_position, 0.01)
        estimated_traffic = int(search_volume * ctr)

        return estimated_traffic

    @staticmethod
    def calculate_effort_cost(
        effort_hours: float,
        hourly_rate: float = 50000,
        complexity_multiplier: float = 1.0
    ) -> int:
        """
        작업 비용 계산

        Args:
            effort_hours: 예상 작업 시간
            hourly_rate: 시간당 비용
            complexity_multiplier: 복잡도 배수

        Returns:
            int: 총 작업 비용
        """
        total_cost = effort_hours * hourly_rate * complexity_multiplier
        return int(total_cost)