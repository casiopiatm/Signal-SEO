import React, { useState, useEffect } from 'react';
import { Target, TrendingUp, AlertCircle, CheckCircle, Lightbulb } from 'lucide-react';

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

const Strategy: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [trendMatcherData, setTrendMatcherData] = useState<TrendMatcherData | null>(null);
  const [keywords, setKeywords] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadProjects();
  }, []);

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

  return (
    <div>
      <div className="confluence-header" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h1 className="confluence-title">SEO Strategy</h1>
          <p className="confluence-subtitle">트렌드 기반 SEO 전략 수립</p>
        </div>
      </div>

      <div className="confluence-card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-end' }}>
          <div style={{ flex: 1 }}>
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

          <div style={{ flex: 1 }}>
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
          >
            <Target size={18} />
            {loading ? '분석 중...' : 'TrendMatcher 분석'}
          </button>
        </div>
      </div>

      {trendMatcherData && (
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

      {!trendMatcherData && !loading && (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <Target size={64} style={{ color: '#C1C7D0', margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            TrendMatcher 분석 시작
          </h2>
          <p style={{ color: '#8993A4' }}>
            프로젝트를 선택하고 분석 버튼을 클릭하세요
          </p>
        </div>
      )}
    </div>
  );
};

export default Strategy;