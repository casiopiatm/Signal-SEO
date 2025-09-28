import React, { useState, useEffect, useCallback } from 'react';
import { Target, TrendingUp, AlertCircle, CheckCircle, Lightbulb, Zap, DollarSign, Clock, TrendingDown } from 'lucide-react';

interface Project {
  id: number;
  name: string;
  domain: string;
}

interface TrendingKeyword {
  keyword: string;
  average_trend: number;
  recent_trend: number;
  is_rising: boolean;
}

interface MatchedPage {
  page_url: string;
  page_title: string;
  score: number;
  keyword: string;
}

interface MissingOpportunity {
  keyword: string;
  reason: string;
  priority: string;
}

interface Recommendation {
  type: string;
  keyword: string;
  suggestion: string;
  alternative?: string;
}

interface TrendMatcherData {
  project: Project;
  trending_keywords: TrendingKeyword[];
  matched_pages: MatchedPage[];
  missing_opportunities: MissingOpportunity[];
  recommendations: Recommendation[];
  total_pages_analyzed: number;
  keywords_analyzed: string[];
}

interface TodoItem {
  id: string;
  title: string;
  type: string;
  priority: string;
  keyword: string;
  reason: string;
  estimated_traffic_gain: number;
  estimated_conversions: number;
  estimated_revenue: number;
  effort_hours: number;
  confidence: number;
  roi: number;
  roi_score: number;
  priority_score: number;
  steps: string[];
  meta_title?: string;
  meta_description?: string;
  suggested_h1?: string;
  suggested_publish_date?: string;
  target_url?: string;
}

interface TodoSummary {
  total_todos: number;
  priority_breakdown: {
    critical: number;
    high: number;
    medium: number;
    low: number;
  };
  total_estimated_revenue: number;
  total_estimated_traffic: number;
  total_effort_hours: number;
  average_roi: number;
  estimated_timeline_days: number;
}

interface AITodosData {
  project: Project;
  todos: TodoItem[];
  summary: TodoSummary;
  trend_context: any;
  generated_at: string;
}

const Strategy: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [trendMatcherData, setTrendMatcherData] = useState<TrendMatcherData | null>(null);
  const [aiTodosData, setAiTodosData] = useState<AITodosData | null>(null);
  const [keywords, setKeywords] = useState('');
  const [loading, setLoading] = useState(false);
  const [aiLoading, setAiLoading] = useState(false);
  const [selectedTodo, setSelectedTodo] = useState<TodoItem | null>(null);
  const [activeTab, setActiveTab] = useState<'trend' | 'aitodo'>('trend');

  const loadLatestAITodos = useCallback(async () => {
    if (!selectedProject) return;

    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/strategy/ai-todos/${selectedProject.id}/latest`,
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      if (response.ok) {
        const data = await response.json();
        if (data.has_data) {
          setAiTodosData(data);
        }
      }
    } catch (error) {
      console.error('최근 AI TODO 로드 실패:', error);
    }
  }, [selectedProject]);

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    if (selectedProject) {
      loadLatestAITodos();
    }
  }, [selectedProject, loadLatestAITodos]);

  const loadProjects = async () => {
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/projects`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const data = await response.json();
        setProjects(data);
        if (data.length > 0) {
          setSelectedProject(data[0]);
        }
      }
    } catch (error) {
      console.error('프로젝트 로드 실패:', error);
    }
  };

  const analyzeTrendMatcher = async () => {
    if (!selectedProject) return;

    setLoading(true);
    try {
      const token = localStorage.getItem('access_token');
      const queryParams = keywords ? `?keywords=${encodeURIComponent(keywords)}&period_months=3` : '?period_months=3';

      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/strategy/trend-matcher/${selectedProject.id}${queryParams}`,
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      if (response.ok) {
        const data = await response.json();
        setTrendMatcherData(data);
      } else {
        throw new Error('분석 실패');
      }
    } catch (error) {
      console.error('TrendMatcher 분석 실패:', error);
      alert('분석에 실패했습니다. 완료된 크롤링이 있는지 확인해주세요.');
    } finally {
      setLoading(false);
    }
  };

  const generateAITodos = async () => {
    if (!selectedProject) return;

    setAiLoading(true);
    try {
      const token = localStorage.getItem('access_token');
      const queryParams = keywords ? `?keywords=${encodeURIComponent(keywords)}&period_months=3` : '?period_months=3';

      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/strategy/ai-todos/${selectedProject.id}${queryParams}`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      );

      if (response.ok) {
        const data = await response.json();
        setAiTodosData(data);
        setActiveTab('aitodo');
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'AI TODO 생성 실패');
      }
    } catch (error: any) {
      console.error('AI TODO 생성 실패:', error);
      alert(error.message || 'AI TODO 생성에 실패했습니다.');
    } finally {
      setAiLoading(false);
    }
  };

  const getPriorityColor = (priority: string) => {
    switch(priority) {
      case 'critical': return '#DE350B';
      case 'high': return '#FF5630';
      case 'medium': return '#FFAB00';
      case 'low': return '#00875A';
      default: return '#8993A4';
    }
  };

  const getPriorityBgColor = (priority: string) => {
    switch(priority) {
      case 'critical': return '#FFEBE6';
      case 'high': return '#FFF0E8';
      case 'medium': return '#FFFAE6';
      case 'low': return '#E3FCEF';
      default: return '#F4F5F7';
    }
  };

  const formatCurrency = (amount: number) => {
    return `₩${amount.toLocaleString()}`;
  };

  return (
    <div>
      <div className="confluence-header" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h1 className="confluence-title">SEO Strategy</h1>
          <p className="confluence-subtitle">AI 기반 실행 가능한 SEO 전략</p>
        </div>
      </div>

      <div className="confluence-card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-end', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '250px' }}>
            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px', color: '#172B4D' }}>프로젝트 선택</label>
            <select
              value={selectedProject?.id || ''}
              onChange={(e) => {
                const project = projects.find(p => p.id === parseInt(e.target.value));
                setSelectedProject(project || null);
              }}
              style={{
                width: '100%',
                padding: '10px 12px',
                border: '1px solid #DFE1E6',
                borderRadius: '6px',
                fontSize: '14px',
                backgroundColor: '#FAFBFC',
              }}
            >
              <option value="">프로젝트를 선택하세요</option>
              {projects.map(project => (
                <option key={project.id} value={project.id}>
                  {project.name} ({project.domain})
                </option>
              ))}
            </select>
          </div>

          <div style={{ flex: 1, minWidth: '250px' }}>
            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px', color: '#172B4D' }}>분석 키워드 (선택)</label>
            <input
              type="text"
              placeholder="키워드1, 키워드2, ... (비워두면 프로젝트 기본값)"
              value={keywords}
              onChange={(e) => setKeywords(e.target.value)}
              style={{
                width: '100%',
                padding: '10px 12px',
                border: '1px solid #DFE1E6',
                borderRadius: '6px',
                fontSize: '14px',
              }}
            />
          </div>

          <button
            className="confluence-btn confluence-btn-primary"
            onClick={analyzeTrendMatcher}
            disabled={!selectedProject || loading}
            style={{ minWidth: '150px' }}
          >
            <Target size={18} />
            {loading ? '분석 중...' : 'Trend 분석'}
          </button>

          <button
            className="confluence-btn"
            onClick={generateAITodos}
            disabled={!selectedProject || aiLoading}
            style={{
              minWidth: '200px',
              backgroundColor: '#00875A',
              color: 'white',
              border: 'none'
            }}
          >
            <Zap size={18} />
            {aiLoading ? 'AI 생성 중...' : '🤖 AI TODO 생성'}
          </button>
        </div>
      </div>

      <div style={{ marginBottom: '24px', display: 'flex', gap: '12px', borderBottom: '2px solid #DFE1E6' }}>
        <button
          onClick={() => setActiveTab('trend')}
          style={{
            padding: '12px 24px',
            border: 'none',
            backgroundColor: 'transparent',
            borderBottom: activeTab === 'trend' ? '3px solid #0052CC' : '3px solid transparent',
            color: activeTab === 'trend' ? '#0052CC' : '#5E6C84',
            fontWeight: activeTab === 'trend' ? '600' : '400',
            cursor: 'pointer',
            fontSize: '14px'
          }}
        >
          <TrendingUp size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
          Trend Matcher
        </button>
        <button
          onClick={() => setActiveTab('aitodo')}
          style={{
            padding: '12px 24px',
            border: 'none',
            backgroundColor: 'transparent',
            borderBottom: activeTab === 'aitodo' ? '3px solid #00875A' : '3px solid transparent',
            color: activeTab === 'aitodo' ? '#00875A' : '#5E6C84',
            fontWeight: activeTab === 'aitodo' ? '600' : '400',
            cursor: 'pointer',
            fontSize: '14px'
          }}
        >
          <Zap size={16} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
          AI TODO List
          {aiTodosData && (
            <span style={{
              marginLeft: '8px',
              padding: '2px 8px',
              backgroundColor: '#00875A',
              color: 'white',
              borderRadius: '12px',
              fontSize: '12px'
            }}>
              {aiTodosData.todos.length}
            </span>
          )}
        </button>
      </div>

      {activeTab === 'trend' && trendMatcherData && (
        <>
          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <TrendingUp size={20} style={{ color: '#0052CC' }} />
                트렌딩 키워드
              </h2>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: '12px' }}>
              {trendMatcherData.trending_keywords.map((trend, idx) => (
                <div key={idx} style={{
                  padding: '12px',
                  border: '1px solid #DFE1E6',
                  borderRadius: '6px',
                  backgroundColor: trend.is_rising ? '#E3FCEF' : '#F4F5F7'
                }}>
                  <div style={{ fontWeight: '600', marginBottom: '4px', color: '#172B4D' }}>{trend.keyword}</div>
                  <div style={{ fontSize: '12px', color: '#5E6C84' }}>
                    평균: {trend.average_trend} | 최근: {trend.recent_trend}
                    {trend.is_rising && <span style={{ color: '#00875A', marginLeft: '8px' }}>📈 상승</span>}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <CheckCircle size={20} style={{ color: '#00875A' }} />
                매칭된 페이지 ({trendMatcherData.matched_pages.length})
              </h2>
            </div>
            <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
              <table style={{
                width: '100%',
                borderCollapse: 'collapse',
                fontSize: '14px'
              }}>
                <thead>
                  <tr style={{ borderBottom: '2px solid #DFE1E6' }}>
                    <th style={{ padding: '12px', textAlign: 'left', fontWeight: '600', color: '#172B4D' }}>키워드</th>
                    <th style={{ padding: '12px', textAlign: 'left', fontWeight: '600', color: '#172B4D' }}>페이지</th>
                    <th style={{ padding: '12px', textAlign: 'left', fontWeight: '600', color: '#172B4D' }}>제목</th>
                    <th style={{ padding: '12px', textAlign: 'left', fontWeight: '600', color: '#172B4D' }}>점수</th>
                  </tr>
                </thead>
                <tbody>
                  {trendMatcherData.matched_pages.map((match, idx) => (
                    <tr key={idx} style={{ borderBottom: '1px solid #DFE1E6' }}>
                      <td style={{ padding: '12px' }}><span className="confluence-badge">{match.keyword}</span></td>
                      <td style={{ padding: '12px', fontSize: '12px', color: '#5E6C84' }}>{match.page_url}</td>
                      <td style={{ padding: '12px', color: '#172B4D' }}>{match.page_title}</td>
                      <td style={{ padding: '12px' }}><span className="confluence-badge confluence-badge-completed">{match.score}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <AlertCircle size={20} style={{ color: '#FF5630' }} />
                놓친 기회 ({trendMatcherData.missing_opportunities.length})
              </h2>
            </div>
            <div className="confluence-card-body">
              {trendMatcherData.missing_opportunities.map((opp, idx) => (
                <div key={idx} style={{
                  padding: '16px',
                  backgroundColor: '#FFEBE6',
                  border: '1px solid #FF8F73',
                  borderRadius: '6px',
                  marginBottom: '12px'
                }}>
                  <div style={{ fontWeight: '600', marginBottom: '4px', color: '#172B4D' }}>키워드: {opp.keyword}</div>
                  <div style={{ fontSize: '14px', color: '#5E6C84' }}>{opp.reason}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="confluence-card">
            <div className="confluence-card-header">
              <h2 className="confluence-card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Lightbulb size={20} style={{ color: '#FFAB00' }} />
                추천 액션 ({trendMatcherData.recommendations.length})
              </h2>
            </div>
            <div className="confluence-card-body">
              {trendMatcherData.recommendations.map((rec, idx) => (
                <div key={idx} style={{
                  padding: '16px',
                  backgroundColor: '#FFFAE6',
                  border: '1px solid #FFC400',
                  borderRadius: '6px',
                  marginBottom: '12px'
                }}>
                  <div style={{ fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
                    키워드: <span className="confluence-badge">{rec.keyword}</span>
                  </div>
                  <div style={{ marginBottom: '4px', color: '#172B4D' }}>{rec.suggestion}</div>
                  {rec.alternative && (
                    <div style={{ fontSize: '14px', color: '#5E6C84', marginTop: '8px' }}>
                      💡 대안: {rec.alternative}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div style={{ marginTop: '24px', padding: '16px', backgroundColor: '#F4F5F7', borderRadius: '6px', fontSize: '14px', color: '#5E6C84' }}>
            분석된 페이지: <strong style={{ color: '#172B4D' }}>{trendMatcherData.total_pages_analyzed}개</strong> |
            분석 키워드: <strong style={{ color: '#172B4D' }}>{trendMatcherData.keywords_analyzed.join(', ')}</strong>
          </div>
        </>
      )}

      {activeTab === 'aitodo' && aiTodosData && (
        <>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px' }}>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#E3FCEF' }}>
              <div style={{ fontSize: '12px', color: '#00875A', fontWeight: '600', marginBottom: '8px' }}>총 예상 매출</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {formatCurrency(aiTodosData.summary.total_estimated_revenue)}
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#DEEBFF' }}>
              <div style={{ fontSize: '12px', color: '#0052CC', fontWeight: '600', marginBottom: '8px' }}>예상 트래픽 증가</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                +{aiTodosData.summary.total_estimated_traffic.toLocaleString()}
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#FFF0E8' }}>
              <div style={{ fontSize: '12px', color: '#FF5630', fontWeight: '600', marginBottom: '8px' }}>평균 ROI</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {aiTodosData.summary.average_roi.toFixed(1)}x
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#F4F5F7' }}>
              <div style={{ fontSize: '12px', color: '#5E6C84', fontWeight: '600', marginBottom: '8px' }}>예상 소요 시간</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {aiTodosData.summary.estimated_timeline_days}일
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px', padding: '20px', backgroundColor: '#FFFAE6', border: '2px solid #FFC400' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '12px' }}>
              <Zap size={24} style={{ color: '#FF8B00' }} />
              <div>
                <div style={{ fontWeight: '600', fontSize: '16px', color: '#172B4D' }}>우선순위 요약</div>
                <div style={{ fontSize: '14px', color: '#5E6C84' }}>
                  긴급 {aiTodosData.summary.priority_breakdown.critical}개 |
                  높음 {aiTodosData.summary.priority_breakdown.high}개 |
                  보통 {aiTodosData.summary.priority_breakdown.medium}개 |
                  낮음 {aiTodosData.summary.priority_breakdown.low}개
                </div>
              </div>
            </div>
          </div>

          <div style={{ display: 'grid', gap: '16px' }}>
            {aiTodosData.todos.map((todo, idx) => (
              <div
                key={todo.id}
                className="confluence-card"
                style={{
                  padding: '24px',
                  border: `2px solid ${getPriorityColor(todo.priority)}`,
                  backgroundColor: getPriorityBgColor(todo.priority),
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
                onClick={() => setSelectedTodo(selectedTodo?.id === todo.id ? null : todo)}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                      <span style={{
                        padding: '4px 12px',
                        backgroundColor: getPriorityColor(todo.priority),
                        color: 'white',
                        borderRadius: '4px',
                        fontSize: '12px',
                        fontWeight: '600',
                        textTransform: 'uppercase'
                      }}>
                        {todo.priority}
                      </span>
                      <span className="confluence-badge">{todo.type}</span>
                      <span style={{ fontSize: '14px', color: '#5E6C84' }}>#{idx + 1}</span>
                    </div>
                    <h3 style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D', marginBottom: '8px' }}>
                      {todo.title}
                    </h3>
                    <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '12px' }}>
                      <span className="confluence-badge" style={{ marginRight: '8px' }}>{todo.keyword}</span>
                      {todo.reason}
                    </div>
                  </div>
                  <div style={{ textAlign: 'right', minWidth: '120px' }}>
                    <div style={{ fontSize: '12px', color: '#5E6C84' }}>ROI</div>
                    <div style={{ fontSize: '24px', fontWeight: '700', color: '#00875A' }}>{todo.roi.toFixed(0)}x</div>
                    <div style={{ fontSize: '11px', color: '#8993A4', marginTop: '4px' }}>
                      신뢰도: {(todo.confidence * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '12px', marginBottom: '16px' }}>
                  <div style={{ padding: '12px', backgroundColor: 'white', borderRadius: '6px' }}>
                    <div style={{ fontSize: '11px', color: '#5E6C84', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <TrendingUp size={14} />
                      예상 트래픽
                    </div>
                    <div style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D' }}>
                      +{todo.estimated_traffic_gain.toLocaleString()}
                    </div>
                  </div>
                  <div style={{ padding: '12px', backgroundColor: 'white', borderRadius: '6px' }}>
                    <div style={{ fontSize: '11px', color: '#5E6C84', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <CheckCircle size={14} />
                      예상 전환
                    </div>
                    <div style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D' }}>
                      {todo.estimated_conversions.toFixed(1)}건
                    </div>
                  </div>
                  <div style={{ padding: '12px', backgroundColor: 'white', borderRadius: '6px' }}>
                    <div style={{ fontSize: '11px', color: '#5E6C84', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <DollarSign size={14} />
                      예상 매출
                    </div>
                    <div style={{ fontSize: '16px', fontWeight: '600', color: '#00875A' }}>
                      {formatCurrency(todo.estimated_revenue)}
                    </div>
                  </div>
                  <div style={{ padding: '12px', backgroundColor: 'white', borderRadius: '6px' }}>
                    <div style={{ fontSize: '11px', color: '#5E6C84', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <Clock size={14} />
                      작업 시간
                    </div>
                    <div style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D' }}>
                      {todo.effort_hours}시간
                    </div>
                  </div>
                </div>

                {selectedTodo?.id === todo.id && (
                  <div style={{
                    marginTop: '20px',
                    padding: '20px',
                    backgroundColor: 'white',
                    borderRadius: '8px',
                    border: '1px solid #DFE1E6'
                  }}>
                    <div style={{ marginBottom: '16px' }}>
                      <h4 style={{ fontSize: '14px', fontWeight: '600', color: '#172B4D', marginBottom: '8px' }}>
                        <Lightbulb size={16} style={{ marginRight: '6px', verticalAlign: 'middle', color: '#FFAB00' }} />
                        실행 단계
                      </h4>
                      <ol style={{ marginLeft: '20px', color: '#5E6C84', fontSize: '14px' }}>
                        {todo.steps.map((step, stepIdx) => (
                          <li key={stepIdx} style={{ marginBottom: '8px' }}>{step}</li>
                        ))}
                      </ol>
                    </div>

                    {todo.meta_title && (
                      <div style={{ marginBottom: '12px' }}>
                        <div style={{ fontSize: '12px', fontWeight: '600', color: '#5E6C84', marginBottom: '4px' }}>
                          최적화된 메타 타이틀
                        </div>
                        <div style={{ padding: '8px 12px', backgroundColor: '#F4F5F7', borderRadius: '4px', fontSize: '14px', color: '#172B4D' }}>
                          {todo.meta_title}
                        </div>
                      </div>
                    )}

                    {todo.meta_description && (
                      <div style={{ marginBottom: '12px' }}>
                        <div style={{ fontSize: '12px', fontWeight: '600', color: '#5E6C84', marginBottom: '4px' }}>
                          최적화된 메타 설명
                        </div>
                        <div style={{ padding: '8px 12px', backgroundColor: '#F4F5F7', borderRadius: '4px', fontSize: '14px', color: '#172B4D' }}>
                          {todo.meta_description}
                        </div>
                      </div>
                    )}

                    {todo.suggested_h1 && (
                      <div style={{ marginBottom: '12px' }}>
                        <div style={{ fontSize: '12px', fontWeight: '600', color: '#5E6C84', marginBottom: '4px' }}>
                          추천 H1 태그
                        </div>
                        <div style={{ padding: '8px 12px', backgroundColor: '#F4F5F7', borderRadius: '4px', fontSize: '14px', color: '#172B4D', fontWeight: '600' }}>
                          {todo.suggested_h1}
                        </div>
                      </div>
                    )}

                    <div style={{ display: 'flex', gap: '8px', fontSize: '13px', color: '#5E6C84', marginTop: '16px' }}>
                      {todo.suggested_publish_date && (
                        <span>📅 권장 발행일: {todo.suggested_publish_date}</span>
                      )}
                      {todo.target_url && (
                        <span>🔗 URL: {todo.target_url}</span>
                      )}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </>
      )}

      {activeTab === 'trend' && !trendMatcherData && !loading && (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <Target size={64} style={{ color: '#C1C7D0', margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            TrendMatcher 분석 시작
          </h2>
          <p style={{ color: '#8993A4' }}>
            프로젝트를 선택하고 Trend 분석 버튼을 클릭하세요
          </p>
        </div>
      )}

      {activeTab === 'aitodo' && !aiTodosData && !aiLoading && (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <Zap size={64} style={{ color: '#00875A', margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            AI TODO 생성 시작
          </h2>
          <p style={{ color: '#8993A4', marginBottom: '24px' }}>
            프로젝트를 선택하고 AI TODO 생성 버튼을 클릭하세요
          </p>
          <div style={{
            padding: '20px',
            backgroundColor: '#E3FCEF',
            borderRadius: '8px',
            maxWidth: '500px',
            margin: '0 auto',
            textAlign: 'left'
          }}>
            <div style={{ fontWeight: '600', marginBottom: '12px', color: '#00875A' }}>AI TODO는 다음을 제공합니다:</div>
            <ul style={{ color: '#5E6C84', fontSize: '14px', lineHeight: '1.8' }}>
              <li>✅ 우선순위화된 실행 가능한 작업 목록</li>
              <li>💰 ROI 및 예상 매출 계산</li>
              <li>📈 트래픽 및 전환 예측</li>
              <li>⏱️ 작업 시간 추정</li>
              <li>📝 최적화된 메타 태그 제안</li>
              <li>🎯 구체적인 실행 단계</li>
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};

export default Strategy;