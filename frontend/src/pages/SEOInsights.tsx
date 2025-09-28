import React, { useState, useEffect } from 'react';
import {
  DollarSign, TrendingUp, Zap, Users, Target, FileText,
  BarChart3, Award, Sparkles, ChevronRight
} from 'lucide-react';

interface Project {
  id: number;
  name: string;
  domain: string;
}

interface KeywordROI {
  keyword: string;
  estimated_revenue: number;
  estimated_conversions: number;
  conversion_potential: string;
}

const SEOInsights: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [activeTab, setActiveTab] = useState<string>('business');
  const [loading, setLoading] = useState(false);
  const [businessData, setBusinessData] = useState<any>(null);
  const [automationData, setAutomationData] = useState<any>(null);
  const [competitorData, setCompetitorData] = useState<any>(null);
  const [performanceData, setPerformanceData] = useState<any>(null);
  const [aiContentData, setAIContentData] = useState<any>(null);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/projects`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (response.ok) {
        const data = await response.json();
        setProjects(data);
        if (data.length > 0) setSelectedProject(data[0]);
      }
    } catch (error) {
      console.error('프로젝트 로드 실패:', error);
    }
  };

  const loadBusinessInsight = async () => {
    if (!selectedProject) return;
    setLoading(true);
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/seo-insights/business-insight/${selectedProject.id}`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );

      if (response.ok) {
        const data = await response.json();
        setBusinessData(data);
      }
    } catch (error) {
      console.error('비즈니스 인사이트 로드 실패:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadAutomation = async () => {
    if (!selectedProject) return;
    setLoading(true);
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/seo-insights/automation/meta-generator/${selectedProject.id}`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );

      if (response.ok) {
        const data = await response.json();
        setAutomationData(data);
      }
    } catch (error) {
      console.error('자동화 데이터 로드 실패:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadPerformance = async () => {
    if (!selectedProject) return;
    setLoading(true);
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/seo-insights/performance/${selectedProject.id}`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );

      if (response.ok) {
        const data = await response.json();
        setPerformanceData(data);
      }
    } catch (error) {
      console.error('성과 측정 로드 실패:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedProject && activeTab === 'business') {
      loadBusinessInsight();
    } else if (selectedProject && activeTab === 'automation') {
      loadAutomation();
    } else if (selectedProject && activeTab === 'performance') {
      loadPerformance();
    }
  }, [selectedProject, activeTab]);

  const formatCurrency = (amount: number) => `₩${amount.toLocaleString()}`;

  const tabs = [
    { id: 'business', label: '비즈니스 인사이트', icon: DollarSign, color: '#00875A' },
    { id: 'automation', label: '자동화 도구', icon: Zap, color: '#6554C0' },
    { id: 'competitor', label: '경쟁사 분석', icon: Users, color: '#FF5630' },
    { id: 'performance', label: '성과 측정', icon: BarChart3, color: '#0052CC' },
    { id: 'ai-content', label: 'AI 콘텐츠', icon: Sparkles, color: '#FFAB00' }
  ];

  return (
    <div>
      <div className="confluence-header" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <h1 className="confluence-title" style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <Award size={32} style={{ color: '#FFAB00' }} />
              SEO Insights Pro
            </h1>
            <p className="confluence-subtitle">프리미엄 SEO 분석 & 수익화 도구</p>
          </div>
          <div style={{
            padding: '8px 16px',
            backgroundColor: '#FFAB00',
            color: 'white',
            borderRadius: '20px',
            fontSize: '14px',
            fontWeight: '600'
          }}>
            💎 Premium
          </div>
        </div>
      </div>

      <div className="confluence-card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
          <div style={{ flex: 1 }}>
            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px', color: '#172B4D' }}>
              프로젝트 선택
            </label>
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
                backgroundColor: '#FAFBFC'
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
        </div>
      </div>

      <div style={{ marginBottom: '24px', display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '8px' }}>
        {tabs.map(tab => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                padding: '12px 20px',
                border: activeTab === tab.id ? `2px solid ${tab.color}` : '2px solid #DFE1E6',
                backgroundColor: activeTab === tab.id ? `${tab.color}15` : 'white',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '14px',
                fontWeight: activeTab === tab.id ? '600' : '400',
                color: activeTab === tab.id ? tab.color : '#5E6C84',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                whiteSpace: 'nowrap',
                transition: 'all 0.2s'
              }}
            >
              <Icon size={18} />
              {tab.label}
            </button>
          );
        })}
      </div>

      {activeTab === 'business' && businessData && (
        <div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px' }}>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#E3FCEF' }}>
              <div style={{ fontSize: '12px', color: '#00875A', fontWeight: '600', marginBottom: '8px' }}>총 예상 매출</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {formatCurrency(businessData.summary.total_estimated_monthly_revenue)}
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#DEEBFF' }}>
              <div style={{ fontSize: '12px', color: '#0052CC', fontWeight: '600', marginBottom: '8px' }}>고가치 키워드</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {businessData.summary.high_value_keywords}개
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#FFF0E8' }}>
              <div style={{ fontSize: '12px', color: '#FF5630', fontWeight: '600', marginBottom: '8px' }}>전환 기회</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {businessData.summary.conversion_opportunities}개
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">매출 연결 키워드 TOP 10</h2>
            </div>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid #DFE1E6' }}>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>키워드</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>예상 트래픽</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>예상 전환</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>예상 매출</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>영향도</th>
                </tr>
              </thead>
              <tbody>
                {businessData.keywords.slice(0, 10).map((kw: any, idx: number) => (
                  <tr key={idx} style={{ borderBottom: '1px solid #DFE1E6' }}>
                    <td style={{ padding: '12px', fontSize: '14px', fontWeight: '500' }}>{kw.keyword}</td>
                    <td style={{ padding: '12px', fontSize: '14px' }}>{kw.current_traffic_estimate}</td>
                    <td style={{ padding: '12px', fontSize: '14px' }}>{kw.estimated_conversions}</td>
                    <td style={{ padding: '12px', fontSize: '14px', color: '#00875A', fontWeight: '600' }}>
                      {formatCurrency(kw.estimated_revenue)}
                    </td>
                    <td style={{ padding: '12px' }}>
                      <span style={{
                        padding: '4px 8px',
                        backgroundColor: kw.revenue_impact === 'high' ? '#E3FCEF' : '#FFF0E8',
                        color: kw.revenue_impact === 'high' ? '#00875A' : '#FF5630',
                        borderRadius: '4px',
                        fontSize: '12px',
                        fontWeight: '600'
                      }}>
                        {kw.revenue_impact === 'high' ? '높음' : '보통'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {businessData.recommendations && (
            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">💡 수익화 추천</h2>
              </div>
              {businessData.recommendations.map((rec: any, idx: number) => (
                <div key={idx} style={{
                  padding: '16px',
                  backgroundColor: rec.priority === 'critical' ? '#FFEBE6' : '#FFF0E8',
                  borderLeft: `4px solid ${rec.priority === 'critical' ? '#DE350B' : '#FFAB00'}`,
                  marginBottom: '12px',
                  borderRadius: '4px'
                }}>
                  <div style={{ fontSize: '14px', fontWeight: '600', marginBottom: '4px', color: '#172B4D' }}>
                    {rec.type === 'focus_keyword' ? '🎯 핵심 키워드 집중' : '📈 전환율 최적화'}
                  </div>
                  <div style={{ fontSize: '14px', color: '#5E6C84' }}>{rec.message}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === 'automation' && automationData && (
        <div>
          <div className="confluence-card" style={{ marginBottom: '24px', padding: '20px', backgroundColor: '#EAE6FF' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
              <Zap size={40} style={{ color: '#6554C0' }} />
              <div>
                <div style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D', marginBottom: '4px' }}>
                  {automationData.pages_need_improvement}개 페이지 최적화 가능
                </div>
                <div style={{ fontSize: '14px', color: '#5E6C84' }}>
                  메타 태그 자동 생성으로 클릭률 15% 향상 가능
                </div>
              </div>
            </div>
          </div>

          <div className="confluence-card">
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">메타 태그 자동 생성 제안</h2>
            </div>
            {automationData.meta_suggestions.map((suggestion: any, idx: number) => (
              <div key={idx} style={{
                padding: '20px',
                borderBottom: idx < automationData.meta_suggestions.length - 1 ? '1px solid #DFE1E6' : 'none'
              }}>
                <div style={{ fontSize: '12px', color: '#5E6C84', marginBottom: '8px' }}>
                  📄 {suggestion.page_url}
                </div>
                <div style={{ marginBottom: '12px' }}>
                  <div style={{ fontSize: '12px', fontWeight: '600', color: '#5E6C84', marginBottom: '4px' }}>
                    제안된 메타 타이틀
                  </div>
                  <div style={{
                    padding: '8px 12px',
                    backgroundColor: '#E3FCEF',
                    borderRadius: '4px',
                    fontSize: '14px',
                    color: '#172B4D'
                  }}>
                    {suggestion.suggested_meta_title}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '12px', fontWeight: '600', color: '#5E6C84', marginBottom: '4px' }}>
                    제안된 메타 설명
                  </div>
                  <div style={{
                    padding: '8px 12px',
                    backgroundColor: '#E3FCEF',
                    borderRadius: '4px',
                    fontSize: '14px',
                    color: '#172B4D'
                  }}>
                    {suggestion.suggested_meta_description}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'performance' && performanceData && (
        <div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px' }}>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#E3FCEF' }}>
              <div style={{ fontSize: '12px', color: '#00875A', fontWeight: '600', marginBottom: '8px' }}>현재 트래픽</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {performanceData.current_metrics.organic_traffic?.toLocaleString()}
              </div>
              <div style={{ fontSize: '12px', color: '#00875A', marginTop: '4px' }}>
                ↑ {performanceData.changes.traffic_change_percentage}%
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#DEEBFF' }}>
              <div style={{ fontSize: '12px', color: '#0052CC', fontWeight: '600', marginBottom: '8px' }}>매출</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {formatCurrency(performanceData.current_metrics.revenue || 0)}
              </div>
              <div style={{ fontSize: '12px', color: '#0052CC', marginTop: '4px' }}>
                ↑ {performanceData.changes.revenue_change_percentage}%
              </div>
            </div>
            <div className="confluence-card" style={{ padding: '20px', backgroundColor: '#FFF0E8' }}>
              <div style={{ fontSize: '12px', color: '#FF5630', fontWeight: '600', marginBottom: '8px' }}>ROI</div>
              <div style={{ fontSize: '24px', fontWeight: '700', color: '#172B4D' }}>
                {performanceData.roi_summary.roi_percentage}%
              </div>
              <div style={{ fontSize: '12px', color: performanceData.roi_summary.payback_achieved ? '#00875A' : '#FF5630', marginTop: '4px' }}>
                {performanceData.roi_summary.payback_achieved ? '✓ 회수 완료' : '회수 진행중'}
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">성과 추이</h2>
            </div>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid #DFE1E6' }}>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>날짜</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>트래픽</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>전환</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>매출</th>
                  <th style={{ padding: '12px', textAlign: 'left', fontSize: '14px', fontWeight: '600' }}>평균 순위</th>
                </tr>
              </thead>
              <tbody>
                {performanceData.performance_trend.map((trend: any, idx: number) => (
                  <tr key={idx} style={{ borderBottom: '1px solid #DFE1E6' }}>
                    <td style={{ padding: '12px', fontSize: '14px' }}>{trend.date}</td>
                    <td style={{ padding: '12px', fontSize: '14px' }}>{trend.organic_traffic}</td>
                    <td style={{ padding: '12px', fontSize: '14px' }}>{trend.conversions}</td>
                    <td style={{ padding: '12px', fontSize: '14px', color: '#00875A', fontWeight: '600' }}>
                      {formatCurrency(trend.revenue)}
                    </td>
                    <td style={{ padding: '12px', fontSize: '14px' }}>{trend.avg_ranking}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="confluence-card">
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">최고 성과 페이지</h2>
            </div>
            {performanceData.top_performing_pages.map((page: any, idx: number) => (
              <div key={idx} style={{
                padding: '16px',
                borderBottom: idx < performanceData.top_performing_pages.length - 1 ? '1px solid #DFE1E6' : 'none',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}>
                <div>
                  <div style={{ fontSize: '14px', fontWeight: '600', color: '#172B4D', marginBottom: '4px' }}>
                    {page.url}
                  </div>
                  <div style={{ fontSize: '12px', color: '#5E6C84' }}>
                    트래픽: {page.traffic} | 전환: {page.conversions}
                  </div>
                </div>
                <div style={{ fontSize: '16px', fontWeight: '700', color: '#00875A' }}>
                  {formatCurrency(page.revenue)}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'competitor' && (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <Users size={64} style={{ color: '#FF5630', margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            경쟁사 분석
          </h2>
          <p style={{ color: '#8993A4', marginBottom: '24px' }}>
            경쟁사 URL을 입력하여 콘텐츠 갭과 기회를 발견하세요
          </p>
          <button className="confluence-btn confluence-btn-primary">
            경쟁사 분석 시작
          </button>
        </div>
      )}

      {activeTab === 'ai-content' && (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <Sparkles size={64} style={{ color: '#FFAB00', margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            AI 콘텐츠 생성
          </h2>
          <p style={{ color: '#8993A4', marginBottom: '24px' }}>
            AI가 SEO 최적화된 콘텐츠를 자동으로 생성합니다
          </p>
          <button className="confluence-btn confluence-btn-primary">
            콘텐츠 생성하기
          </button>
        </div>
      )}

      {!selectedProject && (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <Award size={64} style={{ color: '#FFAB00', margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            프로젝트를 선택하세요
          </h2>
          <p style={{ color: '#8993A4' }}>
            프리미엄 SEO 인사이트를 확인하려면 프로젝트를 선택해주세요
          </p>
        </div>
      )}
    </div>
  );
};

export default SEOInsights;