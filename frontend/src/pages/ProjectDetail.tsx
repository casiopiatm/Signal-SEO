import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Play, BarChart3, AlertTriangle, CheckCircle, Clock, TrendingUp, ExternalLink } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { projectsAPI, crawlsAPI } from '../services/api';
import { Project, CrawlReport, Issue, PageDetail } from '../types';

const ProjectDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [project, setProject] = useState<Project | null>(null);
  const [report, setReport] = useState<CrawlReport | null>(null);
  const [issues, setIssues] = useState<Issue[]>([]);
  const [pages, setPages] = useState<PageDetail[]>([]);
  const [statistics, setStatistics] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [crawling, setCrawling] = useState(false);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'issues' | 'pages' | 'action'>('dashboard');
  const [sortBy, setSortBy] = useState<'score' | 'traffic' | 'issues'>('score');
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 20;

  useEffect(() => {
    if (id) {
      loadProjectData(parseInt(id));
    }
  }, [id]);

  useEffect(() => {
    let interval: NodeJS.Timeout;

    if (crawling && id) {
      interval = setInterval(async () => {
        try {
          const latestCrawl = await projectsAPI.getLatestCrawl(parseInt(id));
          if (latestCrawl.status === 'completed' || latestCrawl.status === 'failed') {
            setCrawling(false);
            loadProjectData(parseInt(id));
          }
        } catch (error) {
          console.log('Error polling crawl status');
        }
      }, 3000);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [crawling, id]);

  const loadProjectData = async (projectId: number) => {
    try {
      const projectData = await projectsAPI.getById(projectId);
      setProject(projectData);

      try {
        const latestCrawl = await projectsAPI.getLatestCrawl(projectId);

        if (latestCrawl.status === 'running') {
          setCrawling(true);
        } else if (latestCrawl.status === 'completed') {
          setCrawling(false);
          const reportData = await crawlsAPI.getReport(latestCrawl.id);
          setReport(reportData);

          const issuesData = await crawlsAPI.getIssues(latestCrawl.id);
          setIssues(issuesData);

          const pagesData = await crawlsAPI.getPages(latestCrawl.id);
          setPages(pagesData);

          const statsData = await crawlsAPI.getStatistics(latestCrawl.id);
          setStatistics(statsData);
        }
      } catch (error) {
        console.log('No crawl data available');
      }
    } catch (error) {
      console.error('Failed to load project:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStartCrawl = async () => {
    if (!project) return;

    try {
      await projectsAPI.startCrawl(project.id);
      setCrawling(true);
    } catch (error) {
      console.error('Failed to start crawl:', error);
      alert('Failed to start crawl');
    }
  };

  if (loading) {
    return (
      <div className="confluence-card">
        <p>Loading project...</p>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="confluence-card">
        <p>Project not found</p>
      </div>
    );
  }

  const severityData = report ? [
    { name: 'critical', label: 'Critical', value: report.issues_by_severity.critical || 0, color: '#DE350B' },
    { name: 'high', label: 'High', value: report.issues_by_severity.high || 0, color: '#FF8B00' },
    { name: 'medium', label: 'Medium', value: report.issues_by_severity.medium || 0, color: '#0052CC' },
    { name: 'low', label: 'Low', value: report.issues_by_severity.low || 0, color: '#00875A' },
  ] : [];

  const getSeverityCount = (severity: string) => {
    return severityData.find(s => s.name === severity)?.value || 0;
  };

  const topIssuesData = report?.top_issues?.map(issue => ({
    name: issue.type,
    count: issue.count,
  })) || [];

  return (
    <div>
      <div className="confluence-header" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <Link to="/projects" className="confluence-btn confluence-btn-secondary" style={{ padding: '8px' }}>
            <ArrowLeft size={18} />
          </Link>
          <div>
            <h1 className="confluence-title">{project.name}</h1>
            <p className="confluence-subtitle">{project.domain}</p>
          </div>
        </div>
        <button
          onClick={handleStartCrawl}
          className="confluence-btn confluence-btn-primary"
          disabled={crawling}
        >
          <Play size={18} />
          {crawling ? 'Crawling...' : 'Start New Crawl'}
        </button>
      </div>

      {crawling && (
        <div className="confluence-card" style={{ marginBottom: '24px', backgroundColor: '#E3FCEF', border: '1px solid #00875A' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <Clock size={20} color="#00875A" />
            <div>
              <div style={{ fontWeight: '600', color: '#006644', marginBottom: '4px' }}>
                크롤링 진행 중
              </div>
              <div style={{ fontSize: '14px', color: '#006644' }}>
                페이지를 크롤링하고 SEO 분석을 수행하고 있습니다. 잠시만 기다려주세요...
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="confluence-grid confluence-grid-4" style={{ marginBottom: '32px' }}>
        <div className="confluence-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Pages Crawled
              </div>
              <div style={{ fontSize: '32px', fontWeight: '600', color: '#172B4D' }}>
                {report?.pages_crawled || 0}
              </div>
            </div>
            <div style={{ padding: '12px', backgroundColor: '#DEEBFF', borderRadius: '8px' }}>
              <BarChart3 size={24} color="#0052CC" />
            </div>
          </div>
        </div>

        <div className="confluence-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Total Issues
              </div>
              <div style={{ fontSize: '32px', fontWeight: '600', color: '#172B4D' }}>
                {report?.total_issues || 0}
              </div>
            </div>
            <div style={{ padding: '12px', backgroundColor: '#FFEBE6', borderRadius: '8px' }}>
              <AlertTriangle size={24} color="#DE350B" />
            </div>
          </div>
        </div>

        <div className="confluence-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Status
              </div>
              <div style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D' }}>
                {project.is_active ? (
                  <span className="confluence-badge confluence-badge-completed">
                    <CheckCircle size={16} style={{ display: 'inline', marginRight: '4px' }} />
                    Active
                  </span>
                ) : (
                  <span className="confluence-badge" style={{ backgroundColor: '#F4F5F7', color: '#8993A4' }}>
                    Inactive
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="confluence-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Last Crawled
              </div>
              <div style={{ fontSize: '14px', fontWeight: '500', color: '#172B4D' }}>
                {project.last_crawled_at ? (
                  <>
                    <Clock size={14} style={{ display: 'inline', marginRight: '4px' }} />
                    {new Date(project.last_crawled_at).toLocaleDateString()}
                  </>
                ) : (
                  'Never'
                )}
              </div>
            </div>
          </div>
        </div>
      </div>

      {report && (
        <div style={{ borderBottom: '2px solid #DFE1E6', marginBottom: '32px' }}>
          <div style={{ display: 'flex', gap: '8px' }}>
            {[
              { id: 'dashboard', label: '📊 대시보드' },
              { id: 'issues', label: '⚠️ 이슈 분석' },
              { id: 'pages', label: '📄 페이지 분석' },
              { id: 'action', label: '🎯 개선 계획' }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                style={{
                  padding: '12px 24px',
                  border: 'none',
                  backgroundColor: 'transparent',
                  borderBottom: activeTab === tab.id ? '3px solid #0052CC' : '3px solid transparent',
                  color: activeTab === tab.id ? '#0052CC' : '#6B778C',
                  fontWeight: activeTab === tab.id ? '600' : '500',
                  fontSize: '15px',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'dashboard' && statistics && (
        <div style={{ marginBottom: '32px' }}>
          <div className="confluence-card">
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">📈 전체 SEO 분석 리포트 ({statistics.total_pages}페이지)</h2>
            </div>
            <div className="confluence-card-body">
              <div className="confluence-grid confluence-grid-4" style={{ marginBottom: '24px' }}>
                <div style={{ padding: '20px', backgroundColor: '#E3FCEF', borderRadius: '8px' }}>
                  <div style={{ fontSize: '12px', color: '#006644', marginBottom: '8px', fontWeight: '600' }}>평균 SEO 점수</div>
                  <div style={{ fontSize: '32px', fontWeight: '700', color: '#006644' }}>{statistics.avg_seo_score}점</div>
                  <div style={{ fontSize: '11px', color: '#00875A', marginTop: '4px' }}>
                    {statistics.score_distribution.excellent}개 우수
                  </div>
                </div>
                <div style={{ padding: '20px', backgroundColor: '#DEEBFF', borderRadius: '8px' }}>
                  <div style={{ fontSize: '12px', color: '#0747A6', marginBottom: '8px', fontWeight: '600' }}>예상 월간 트래픽</div>
                  <div style={{ fontSize: '32px', fontWeight: '700', color: '#0052CC' }}>{(statistics.total_estimated_traffic / 1000).toFixed(1)}K</div>
                  <div style={{ fontSize: '11px', color: '#0052CC', marginTop: '4px' }}>
                    {statistics.total_estimated_traffic.toLocaleString()} 방문/월
                  </div>
                </div>
                <div style={{ padding: '20px', backgroundColor: '#FFF0E1', borderRadius: '8px' }}>
                  <div style={{ fontSize: '12px', color: '#974F0C', marginBottom: '8px', fontWeight: '600' }}>평균 로딩 속도</div>
                  <div style={{ fontSize: '32px', fontWeight: '700', color: '#FF8B00' }}>{(statistics.avg_load_time / 1000).toFixed(1)}s</div>
                  <div style={{ fontSize: '11px', color: '#FF8B00', marginTop: '4px' }}>
                    {statistics.avg_load_time}ms
                  </div>
                </div>
                <div style={{ padding: '20px', backgroundColor: '#FFEBE6', borderRadius: '8px' }}>
                  <div style={{ fontSize: '12px', color: '#BF2600', marginBottom: '8px', fontWeight: '600' }}>이슈 발견 페이지</div>
                  <div style={{ fontSize: '32px', fontWeight: '700', color: '#DE350B' }}>{statistics.pages_with_issues}</div>
                  <div style={{ fontSize: '11px', color: '#DE350B', marginTop: '4px' }}>
                    {Math.round((statistics.pages_with_issues / statistics.total_pages) * 100)}% of pages
                  </div>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', marginBottom: '24px' }}>
                <div>
                  <div style={{ fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>🎯 SEO 점수 분포</div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{ width: '12px', height: '12px', backgroundColor: '#00875A', borderRadius: '50%' }} />
                        <span style={{ fontSize: '13px' }}>우수 (90-100점)</span>
                      </div>
                      <span style={{ fontWeight: '600', fontSize: '14px' }}>{statistics.score_distribution.excellent}개</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{ width: '12px', height: '12px', backgroundColor: '#0052CC', borderRadius: '50%' }} />
                        <span style={{ fontSize: '13px' }}>양호 (80-89점)</span>
                      </div>
                      <span style={{ fontWeight: '600', fontSize: '14px' }}>{statistics.score_distribution.good}개</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{ width: '12px', height: '12px', backgroundColor: '#FF8B00', borderRadius: '50%' }} />
                        <span style={{ fontSize: '13px' }}>보통 (60-79점)</span>
                      </div>
                      <span style={{ fontWeight: '600', fontSize: '14px' }}>{statistics.score_distribution.fair}개</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{ width: '12px', height: '12px', backgroundColor: '#DE350B', borderRadius: '50%' }} />
                        <span style={{ fontSize: '13px' }}>미흡 (60점 미만)</span>
                      </div>
                      <span style={{ fontWeight: '600', fontSize: '14px' }}>{statistics.score_distribution.poor}개</span>
                    </div>
                  </div>
                </div>

                <div>
                  <div style={{ fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>📊 카테고리별 점수</div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                    {[
                      { name: '타이틀 최적화', score: statistics.score_breakdown.title_optimization, key: 'title' },
                      { name: '메타 디스크립션', score: statistics.score_breakdown.meta_description, key: 'meta' },
                      { name: '콘텐츠 품질', score: statistics.score_breakdown.content_quality, key: 'content' },
                      { name: '기술적 SEO', score: statistics.score_breakdown.technical_seo, key: 'technical' },
                      { name: '성능', score: statistics.score_breakdown.performance, key: 'performance' }
                    ].map((item) => (
                      <div key={item.key}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px', fontSize: '12px' }}>
                          <span>{item.name}</span>
                          <span style={{ fontWeight: '600' }}>{item.score}점</span>
                        </div>
                        <div style={{ width: '100%', height: '6px', backgroundColor: '#F4F5F7', borderRadius: '3px', overflow: 'hidden' }}>
                          <div
                            style={{
                              width: `${item.score}%`,
                              height: '100%',
                              backgroundColor: item.score >= 80 ? '#00875A' : item.score >= 60 ? '#0052CC' : item.score >= 40 ? '#FF8B00' : '#DE350B',
                              borderRadius: '3px'
                            }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {statistics.top_keywords && statistics.top_keywords.length > 0 && (
                <div style={{ marginTop: '24px' }}>
                  <div style={{ fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>🔑 상위 키워드 (전체 페이지)</div>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    {statistics.top_keywords.slice(0, 15).map((kw: any, idx: number) => (
                      <div
                        key={idx}
                        style={{
                          padding: '6px 12px',
                          backgroundColor: '#DEEBFF',
                          color: '#0052CC',
                          borderRadius: '16px',
                          fontSize: '13px',
                          fontWeight: '500',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '6px'
                        }}
                      >
                        <span>{kw.keyword}</span>
                        <span style={{ backgroundColor: '#0052CC', color: 'white', padding: '2px 6px', borderRadius: '10px', fontSize: '11px' }}>
                          {kw.count}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="confluence-grid confluence-grid-2" style={{ marginTop: '24px' }}>
            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">📊 SEO 점수 추세</h2>
              </div>
              <div className="confluence-card-body">
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={[
                    { name: '우수', count: statistics.score_distribution.excellent, color: '#00875A' },
                    { name: '양호', count: statistics.score_distribution.good, color: '#0052CC' },
                    { name: '보통', count: statistics.score_distribution.fair, color: '#FF8B00' },
                    { name: '미흡', count: statistics.score_distribution.poor, color: '#DE350B' }
                  ]}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#0052CC">
                      {[
                        { color: '#00875A' },
                        { color: '#0052CC' },
                        { color: '#FF8B00' },
                        { color: '#DE350B' }
                      ].map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">🎯 카테고리별 성능</h2>
              </div>
              <div className="confluence-card-body">
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart
                    data={[
                      { name: '타이틀', score: statistics.score_breakdown.title_optimization },
                      { name: '메타', score: statistics.score_breakdown.meta_description },
                      { name: '콘텐츠', score: statistics.score_breakdown.content_quality },
                      { name: '기술', score: statistics.score_breakdown.technical_seo },
                      { name: '성능', score: statistics.score_breakdown.performance }
                    ]}
                    layout="vertical"
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" domain={[0, 100]} />
                    <YAxis type="category" dataKey="name" />
                    <Tooltip />
                    <Bar dataKey="score" fill="#0052CC" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginTop: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">💡 주요 인사이트</h2>
            </div>
            <div className="confluence-card-body">
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                {statistics.avg_seo_score >= 80 ? (
                  <div style={{ padding: '16px', backgroundColor: '#E3FCEF', borderLeft: '4px solid #00875A', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>✅</span>
                      <strong style={{ color: '#006644' }}>전반적인 SEO 상태 우수</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      평균 SEO 점수가 {statistics.avg_seo_score}점으로 우수한 수준입니다. 현재 최적화 상태를 유지하면서 지속적으로 콘텐츠를 업데이트하세요.
                    </p>
                  </div>
                ) : statistics.avg_seo_score >= 60 ? (
                  <div style={{ padding: '16px', backgroundColor: '#FFF0E1', borderLeft: '4px solid #FF8B00', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>⚠️</span>
                      <strong style={{ color: '#974F0C' }}>개선 여지 있음</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      평균 SEO 점수가 {statistics.avg_seo_score}점으로 보통 수준입니다. 개선 계획 탭의 권장사항을 따라 점진적으로 개선하세요.
                    </p>
                  </div>
                ) : (
                  <div style={{ padding: '16px', backgroundColor: '#FFEBE6', borderLeft: '4px solid #DE350B', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>🚨</span>
                      <strong style={{ color: '#BF2600' }}>긴급 개선 필요</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      평균 SEO 점수가 {statistics.avg_seo_score}점으로 낮은 수준입니다. 이슈 분석 탭에서 우선순위 높은 문제부터 즉시 해결하세요.
                    </p>
                  </div>
                )}

                {statistics.avg_load_time > 3000 && (
                  <div style={{ padding: '16px', backgroundColor: '#FFEBE6', borderLeft: '4px solid #DE350B', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>🐌</span>
                      <strong style={{ color: '#BF2600' }}>페이지 로딩 속도 느림</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      평균 로딩 시간이 {(statistics.avg_load_time / 1000).toFixed(1)}초로 권장치(3초)를 초과합니다. 이미지 최적화, 캐싱, CDN 사용을 검토하세요.
                    </p>
                  </div>
                )}

                {statistics.avg_load_time <= 2000 && (
                  <div style={{ padding: '16px', backgroundColor: '#E3FCEF', borderLeft: '4px solid #00875A', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>⚡</span>
                      <strong style={{ color: '#006644' }}>페이지 로딩 속도 우수</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      평균 로딩 시간이 {(statistics.avg_load_time / 1000).toFixed(1)}초로 우수합니다. 빠른 로딩 속도는 사용자 경험과 SEO에 긍정적인 영향을 줍니다.
                    </p>
                  </div>
                )}

                {statistics.avg_word_count < 500 && (
                  <div style={{ padding: '16px', backgroundColor: '#FFF0E1', borderLeft: '4px solid #FF8B00', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>📝</span>
                      <strong style={{ color: '#974F0C' }}>콘텐츠 양 부족</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      평균 단어 수가 {statistics.avg_word_count}개로 부족합니다. 최소 500단어 이상의 양질의 콘텐츠로 페이지를 보강하세요.
                    </p>
                  </div>
                )}

                {(statistics.pages_with_issues / statistics.total_pages) > 0.7 && (
                  <div style={{ padding: '16px', backgroundColor: '#FFEBE6', borderLeft: '4px solid #DE350B', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>⚠️</span>
                      <strong style={{ color: '#BF2600' }}>다수 페이지에서 이슈 발견</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      전체 {statistics.total_pages}페이지 중 {statistics.pages_with_issues}페이지({Math.round((statistics.pages_with_issues / statistics.total_pages) * 100)}%)에서 이슈가 발견되었습니다. 체계적인 개선 작업이 필요합니다.
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'issues' && report && (
        <div>
          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">🎯 이슈 요약</h2>
            </div>
            <div className="confluence-card-body">
              <div className="confluence-grid confluence-grid-4">
                {[
                  { severity: 'critical', label: 'Critical', desc: '즉시 해결 필요', bg: '#FFEBE6', color: '#DE350B', subColor: '#BF2600' },
                  { severity: 'high', label: 'High', desc: '우선 해결 권장', bg: '#FFF0E1', color: '#FF8B00', subColor: '#974F0C' },
                  { severity: 'medium', label: 'Medium', desc: '계획적 개선', bg: '#DEEBFF', color: '#0052CC', subColor: '#0747A6' },
                  { severity: 'low', label: 'Low', desc: '개선 고려', bg: '#E3FCEF', color: '#00875A', subColor: '#006644' }
                ].map(item => (
                  <div key={item.severity} style={{ padding: '16px', backgroundColor: item.bg, borderRadius: '8px', textAlign: 'center' }}>
                    <div style={{ fontSize: '28px', fontWeight: '700', color: item.color, marginBottom: '8px' }}>
                      {getSeverityCount(item.severity)}
                    </div>
                    <div style={{ fontSize: '12px', color: item.subColor, fontWeight: '600' }}>{item.label}</div>
                    <div style={{ fontSize: '11px', color: '#6B778C', marginTop: '4px' }}>{item.desc}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="confluence-grid confluence-grid-2">
            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">📊 심각도별 이슈 분포</h2>
              </div>
              <div className="confluence-card-body">
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={severityData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={120}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {severityData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div style={{ display: 'flex', justifyContent: 'center', gap: '16px', marginTop: '16px' }}>
                  {severityData.map((item) => (
                    <div key={item.name} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <div
                        style={{
                          width: '12px',
                          height: '12px',
                          backgroundColor: item.color,
                          borderRadius: '50%',
                        }}
                      />
                      <span style={{ fontSize: '12px', color: '#5E6C84' }}>
                        {item.label}: {item.value}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">🔝 상위 10개 이슈</h2>
              </div>
              <div className="confluence-card-body">
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={topIssuesData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#0052CC" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginTop: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">🔍 이슈 상세 분석</h2>
            </div>
            <div className="confluence-card-body">
              {report.top_issues.map((issue, idx) => (
                <div
                  key={idx}
                  style={{
                    padding: '16px',
                    backgroundColor: '#FAFBFC',
                    borderRadius: '6px',
                    border: '1px solid #DFE1E6',
                    marginBottom: '16px'
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                        <span style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D' }}>
                          {issue.type}
                        </span>
                        <span
                          style={{
                            padding: '4px 8px',
                            backgroundColor: '#FFEBE6',
                            color: '#DE350B',
                            fontSize: '11px',
                            fontWeight: '600',
                            borderRadius: '4px',
                          }}
                        >
                          {issue.count}개 페이지 영향
                        </span>
                      </div>
                      <div style={{ fontSize: '13px', color: '#6B778C', marginBottom: '12px' }}>
                        이 이슈는 사이트 전체에서 {issue.count}번 발견되었습니다.
                      </div>
                    </div>
                  </div>

                  <div style={{ marginTop: '12px', paddingTop: '12px', borderTop: '1px solid #DFE1E6' }}>
                    <div style={{ fontWeight: '600', fontSize: '13px', color: '#172B4D', marginBottom: '8px' }}>
                      📄 주요 영향 페이지 ({Math.min(5, issue.affected_pages.length)}개)
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                      {issue.affected_pages.slice(0, 5).map((url, urlIdx) => (
                        <a
                          key={urlIdx}
                          href={url}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{
                            fontSize: '12px',
                            color: '#0052CC',
                            textDecoration: 'none',
                            padding: '6px 10px',
                            backgroundColor: 'white',
                            borderRadius: '4px',
                            border: '1px solid #DFE1E6',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px'
                          }}
                        >
                          <ExternalLink size={12} />
                          {url.length > 80 ? url.substring(0, 80) + '...' : url}
                        </a>
                      ))}
                    </div>
                  </div>

                  {issue.count > 5 && (
                    <div style={{ marginTop: '8px', fontSize: '12px', color: '#6B778C', fontStyle: 'italic' }}>
                      + 외 {issue.count - 5}개 페이지에서 동일한 이슈 발견
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="confluence-card" style={{ marginTop: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">💡 개선 우선순위 권장</h2>
            </div>
            <div className="confluence-card-body">
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                {getSeverityCount('critical') > 0 && (
                  <div style={{ padding: '16px', backgroundColor: '#FFEBE6', borderLeft: '4px solid #DE350B', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>🚨</span>
                      <strong style={{ color: '#BF2600' }}>Critical 이슈 우선 해결</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      {getSeverityCount('critical')}개의 Critical 이슈가 발견되었습니다.
                      이 이슈들은 SEO 랭킹에 치명적인 영향을 미치므로 즉시 해결이 필요합니다.
                    </p>
                  </div>
                )}

                {getSeverityCount('high') > 0 && (
                  <div style={{ padding: '16px', backgroundColor: '#FFF0E1', borderLeft: '4px solid #FF8B00', borderRadius: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                      <span style={{ fontSize: '20px' }}>⚠️</span>
                      <strong style={{ color: '#974F0C' }}>High 이슈 조기 대응</strong>
                    </div>
                    <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                      {getSeverityCount('high')}개의 High 이슈가 있습니다.
                      Critical 이슈 해결 후 우선적으로 개선하여 SEO 성능을 향상시키세요.
                    </p>
                  </div>
                )}

                <div style={{ padding: '16px', backgroundColor: '#DEEBFF', borderLeft: '4px solid #0052CC', borderRadius: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                    <span style={{ fontSize: '20px' }}>📋</span>
                    <strong style={{ color: '#0747A6' }}>체계적인 개선 계획 수립</strong>
                  </div>
                  <p style={{ margin: 0, color: '#42526E', fontSize: '14px' }}>
                    Medium 및 Low 이슈는 장기적인 개선 계획을 수립하여 단계적으로 해결하세요.
                    '개선 계획' 탭에서 구체적인 로드맵을 확인할 수 있습니다.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'pages' && pages.length > 0 && (
        <div className="confluence-card" style={{ marginTop: '32px' }}>
          <div className="confluence-card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2 className="confluence-card-title">📊 페이지별 SEO 분석 (총 {pages.length}페이지)</h2>
            <div style={{ display: 'flex', gap: '12px' }}>
              <select
                value={sortBy}
                onChange={(e) => { setSortBy(e.target.value as any); setCurrentPage(1); }}
                style={{ padding: '8px 12px', borderRadius: '6px', border: '1px solid #DFE1E6', fontSize: '14px' }}
              >
                <option value="score">SEO 점수 높은 순</option>
                <option value="traffic">예상 트래픽 높은 순</option>
                <option value="issues">개선 필요 순</option>
              </select>
            </div>
          </div>
          <div className="confluence-card-body">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {(() => {
                let sortedPages = [...pages];
                if (sortBy === 'score') {
                  sortedPages.sort((a, b) => (b.seo_score || 0) - (a.seo_score || 0));
                } else if (sortBy === 'traffic') {
                  sortedPages.sort((a, b) => (b.estimated_traffic || 0) - (a.estimated_traffic || 0));
                } else if (sortBy === 'issues') {
                  sortedPages.sort((a, b) => (a.seo_score || 0) - (b.seo_score || 0));
                }

                const startIndex = (currentPage - 1) * itemsPerPage;
                const endIndex = startIndex + itemsPerPage;
                const displayPages = sortedPages.slice(startIndex, endIndex);

                return displayPages.map((page) => (
                <div
                  key={page.id}
                  style={{
                    padding: '20px',
                    border: '1px solid #DFE1E6',
                    borderRadius: '8px',
                    backgroundColor: '#FAFBFC',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                        <a
                          href={page.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{ fontSize: '16px', fontWeight: '600', color: '#0052CC', textDecoration: 'none' }}
                        >
                          {page.title || page.url}
                        </a>
                        <ExternalLink size={14} color="#0052CC" />
                      </div>
                      <div style={{ fontSize: '12px', color: '#6B778C', marginBottom: '8px' }}>
                        {page.url}
                      </div>
                      {page.keywords && page.keywords.length > 0 && (
                        <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                          {page.keywords.slice(0, 5).map((keyword, idx) => (
                            <span
                              key={idx}
                              style={{
                                padding: '4px 8px',
                                backgroundColor: '#DEEBFF',
                                color: '#0052CC',
                                borderRadius: '4px',
                                fontSize: '12px',
                              }}
                            >
                              {keyword}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '8px' }}>
                      <div
                        style={{
                          padding: '8px 16px',
                          backgroundColor: page.seo_score && page.seo_score >= 80 ? '#E3FCEF' : page.seo_score && page.seo_score >= 60 ? '#FFF7E6' : '#FFEBE6',
                          color: page.seo_score && page.seo_score >= 80 ? '#006644' : page.seo_score && page.seo_score >= 60 ? '#974F0C' : '#BF2600',
                          borderRadius: '6px',
                          fontWeight: '600',
                          fontSize: '18px',
                        }}
                      >
                        {page.seo_score ? Math.round(page.seo_score) : 0}점
                      </div>
                      <div style={{ fontSize: '12px', color: '#6B778C' }}>
                        예상 트래픽: {page.estimated_traffic?.toLocaleString() || 0}/월
                      </div>
                    </div>
                  </div>

                  {page.action_items && page.action_items.length > 0 && (
                    <div style={{ marginTop: '12px', paddingTop: '12px', borderTop: '1px solid #DFE1E6' }}>
                      <div style={{ fontWeight: '600', marginBottom: '8px', fontSize: '14px', color: '#172B4D' }}>
                        🎯 개선 액션 아이템
                      </div>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                        {page.action_items.slice(0, 3).map((action, idx) => (
                          <div
                            key={idx}
                            style={{
                              padding: '8px 12px',
                              backgroundColor: 'white',
                              borderRadius: '4px',
                              border: `1px solid ${action.priority === 'critical' ? '#DE350B' : action.priority === 'high' ? '#FF8B00' : action.priority === 'medium' ? '#0052CC' : '#00875A'}`,
                              borderLeft: `4px solid ${action.priority === 'critical' ? '#DE350B' : action.priority === 'high' ? '#FF8B00' : action.priority === 'medium' ? '#0052CC' : '#00875A'}`,
                            }}
                          >
                            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
                              <span
                                style={{
                                  padding: '2px 6px',
                                  fontSize: '10px',
                                  fontWeight: '600',
                                  backgroundColor: action.priority === 'critical' ? '#FFEBE6' : action.priority === 'high' ? '#FFF0E1' : action.priority === 'medium' ? '#DEEBFF' : '#E3FCEF',
                                  color: action.priority === 'critical' ? '#DE350B' : action.priority === 'high' ? '#FF8B00' : action.priority === 'medium' ? '#0052CC' : '#00875A',
                                  borderRadius: '3px',
                                  textTransform: 'uppercase',
                                }}
                              >
                                {action.priority}
                              </span>
                              <div style={{ flex: 1 }}>
                                <div style={{ fontSize: '13px', fontWeight: '600', color: '#172B4D', marginBottom: '4px' }}>
                                  {action.issue}
                                </div>
                                <div style={{ fontSize: '12px', color: '#6B778C' }}>
                                  {action.recommendation}
                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ));
              })()}
            </div>

            {pages.length > itemsPerPage && (
              <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', marginTop: '24px', paddingTop: '24px', borderTop: '1px solid #DFE1E6' }}>
                <button
                  onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                  style={{
                    padding: '8px 16px',
                    borderRadius: '6px',
                    border: '1px solid #DFE1E6',
                    backgroundColor: currentPage === 1 ? '#F4F5F7' : 'white',
                    color: currentPage === 1 ? '#8993A4' : '#172B4D',
                    cursor: currentPage === 1 ? 'not-allowed' : 'pointer',
                    fontSize: '14px',
                    fontWeight: '500'
                  }}
                >
                  이전
                </button>

                <div style={{ display: 'flex', gap: '4px' }}>
                  {Array.from({ length: Math.ceil(pages.length / itemsPerPage) }, (_, i) => i + 1).map(page => (
                    <button
                      key={page}
                      onClick={() => setCurrentPage(page)}
                      style={{
                        padding: '8px 12px',
                        borderRadius: '6px',
                        border: currentPage === page ? '2px solid #0052CC' : '1px solid #DFE1E6',
                        backgroundColor: currentPage === page ? '#DEEBFF' : 'white',
                        color: currentPage === page ? '#0052CC' : '#172B4D',
                        cursor: 'pointer',
                        fontSize: '14px',
                        fontWeight: currentPage === page ? '600' : '500'
                      }}
                    >
                      {page}
                    </button>
                  ))}
                </div>

                <button
                  onClick={() => setCurrentPage(p => Math.min(Math.ceil(pages.length / itemsPerPage), p + 1))}
                  disabled={currentPage === Math.ceil(pages.length / itemsPerPage)}
                  style={{
                    padding: '8px 16px',
                    borderRadius: '6px',
                    border: '1px solid #DFE1E6',
                    backgroundColor: currentPage === Math.ceil(pages.length / itemsPerPage) ? '#F4F5F7' : 'white',
                    color: currentPage === Math.ceil(pages.length / itemsPerPage) ? '#8993A4' : '#172B4D',
                    cursor: currentPage === Math.ceil(pages.length / itemsPerPage) ? 'not-allowed' : 'pointer',
                    fontSize: '14px',
                    fontWeight: '500'
                  }}
                >
                  다음
                </button>

                <div style={{ marginLeft: '16px', fontSize: '14px', color: '#6B778C' }}>
                  {currentPage} / {Math.ceil(pages.length / itemsPerPage)} 페이지
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {activeTab === 'action' && statistics && (
        <div className="confluence-card">
          <div className="confluence-card-header">
            <h2 className="confluence-card-title">🎯 개선 계획 및 기대 효과</h2>
          </div>
          <div className="confluence-card-body">
            <div style={{ marginBottom: '32px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D', marginBottom: '16px' }}>
                📋 우선순위별 개선 계획
              </h3>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div style={{ padding: '20px', backgroundColor: '#FFEBE6', borderLeft: '4px solid #DE350B', borderRadius: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                    <span style={{ padding: '4px 8px', backgroundColor: '#DE350B', color: 'white', fontSize: '12px', fontWeight: '600', borderRadius: '4px' }}>
                      CRITICAL
                    </span>
                    <h4 style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D', margin: 0 }}>
                      긴급 개선 필요 항목
                    </h4>
                  </div>
                  <ul style={{ marginLeft: '20px', color: '#42526E' }}>
                    {statistics.score_breakdown.title_optimization < 70 && (
                      <li style={{ marginBottom: '8px' }}>
                        <strong>페이지 타이틀 최적화:</strong> 현재 평균 {statistics.score_breakdown.title_optimization}점 → 목표 90점 (검색 노출 30% 개선 예상)
                      </li>
                    )}
                    {statistics.score_breakdown.meta_description < 70 && (
                      <li style={{ marginBottom: '8px' }}>
                        <strong>메타 설명 개선:</strong> 현재 평균 {statistics.score_breakdown.meta_description}점 → 목표 90점 (클릭률 25% 증가 예상)
                      </li>
                    )}
                    {statistics.score_breakdown.technical_seo < 70 && (
                      <li style={{ marginBottom: '8px' }}>
                        <strong>기술적 SEO 개선:</strong> 현재 평균 {statistics.score_breakdown.technical_seo}점 → 목표 85점 (크롤링 효율성 40% 향상)
                      </li>
                    )}
                  </ul>
                </div>

                <div style={{ padding: '20px', backgroundColor: '#FFF0E1', borderLeft: '4px solid #FF8B00', borderRadius: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                    <span style={{ padding: '4px 8px', backgroundColor: '#FF8B00', color: 'white', fontSize: '12px', fontWeight: '600', borderRadius: '4px' }}>
                      HIGH
                    </span>
                    <h4 style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D', margin: 0 }}>
                      중요 개선 항목
                    </h4>
                  </div>
                  <ul style={{ marginLeft: '20px', color: '#42526E' }}>
                    {statistics.score_breakdown.content_quality < 75 && (
                      <li style={{ marginBottom: '8px' }}>
                        <strong>콘텐츠 품질 향상:</strong> 현재 평균 {statistics.score_breakdown.content_quality}점 → 목표 85점 (체류시간 20% 증가 예상)
                      </li>
                    )}
                    {statistics.score_breakdown.performance < 75 && (
                      <li style={{ marginBottom: '8px' }}>
                        <strong>페이지 성능 최적화:</strong> 현재 평균 {statistics.score_breakdown.performance}점 → 목표 90점 (이탈률 15% 감소 예상)
                      </li>
                    )}
                    <li style={{ marginBottom: '8px' }}>
                      <strong>이미지 최적화:</strong> ALT 텍스트 추가 및 용량 최적화 (접근성 및 검색 노출 개선)
                    </li>
                  </ul>
                </div>

                <div style={{ padding: '20px', backgroundColor: '#DEEBFF', borderLeft: '4px solid #0052CC', borderRadius: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                    <span style={{ padding: '4px 8px', backgroundColor: '#0052CC', color: 'white', fontSize: '12px', fontWeight: '600', borderRadius: '4px' }}>
                      MEDIUM
                    </span>
                    <h4 style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D', margin: 0 }}>
                      장기 개선 항목
                    </h4>
                  </div>
                  <ul style={{ marginLeft: '20px', color: '#42526E' }}>
                    <li style={{ marginBottom: '8px' }}>
                      <strong>구조화된 데이터 추가:</strong> Schema.org 마크업으로 검색 결과 노출 강화
                    </li>
                    <li style={{ marginBottom: '8px' }}>
                      <strong>내부 링크 구조 개선:</strong> 페이지 간 연결성 강화로 크롤링 효율 향상
                    </li>
                    <li style={{ marginBottom: '8px' }}>
                      <strong>모바일 최적화 강화:</strong> 반응형 디자인 및 모바일 UX 개선
                    </li>
                  </ul>
                </div>
              </div>
            </div>

            <div style={{ marginBottom: '32px', paddingTop: '32px', borderTop: '2px solid #DFE1E6' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D', marginBottom: '16px' }}>
                📈 예상 개선 효과
              </h3>

              <div className="confluence-grid confluence-grid-3">
                <div style={{ padding: '20px', backgroundColor: '#E3FCEF', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '36px', fontWeight: '700', color: '#00875A', marginBottom: '8px' }}>
                    {Math.round((100 - statistics.avg_seo_score) * 0.5)}%
                  </div>
                  <div style={{ fontSize: '14px', color: '#006644', fontWeight: '600' }}>
                    SEO 점수 향상 예상
                  </div>
                  <div style={{ fontSize: '12px', color: '#42526E', marginTop: '8px' }}>
                    평균 {statistics.avg_seo_score}점 → {Math.min(95, statistics.avg_seo_score + Math.round((100 - statistics.avg_seo_score) * 0.5))}점
                  </div>
                </div>

                <div style={{ padding: '20px', backgroundColor: '#DEEBFF', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '36px', fontWeight: '700', color: '#0052CC', marginBottom: '8px' }}>
                    +{Math.round(statistics.total_estimated_traffic * 0.35).toLocaleString()}
                  </div>
                  <div style={{ fontSize: '14px', color: '#0747A6', fontWeight: '600' }}>
                    월간 트래픽 증가 예상
                  </div>
                  <div style={{ fontSize: '12px', color: '#42526E', marginTop: '8px' }}>
                    현재 {statistics.total_estimated_traffic.toLocaleString()} → {(statistics.total_estimated_traffic * 1.35).toLocaleString()}
                  </div>
                </div>

                <div style={{ padding: '20px', backgroundColor: '#FFF0E1', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '36px', fontWeight: '700', color: '#FF8B00', marginBottom: '8px' }}>
                    3-6개월
                  </div>
                  <div style={{ fontSize: '14px', color: '#974F0C', fontWeight: '600' }}>
                    효과 가시화 예상 기간
                  </div>
                  <div style={{ fontSize: '12px', color: '#42526E', marginTop: '8px' }}>
                    지속적인 개선 및 모니터링 필요
                  </div>
                </div>
              </div>
            </div>

            <div style={{ paddingTop: '32px', borderTop: '2px solid #DFE1E6' }}>
              <h3 style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D', marginBottom: '16px' }}>
                🔍 핵심 키워드 전략
              </h3>

              {statistics.top_keywords && statistics.top_keywords.length > 0 ? (
                <div>
                  <p style={{ color: '#42526E', marginBottom: '16px' }}>
                    현재 사이트에서 추출된 상위 키워드를 기반으로 콘텐츠 최적화 전략을 수립하세요.
                  </p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                    {statistics.top_keywords.slice(0, 15).map((kw: any, idx: number) => (
                      <div
                        key={idx}
                        style={{
                          padding: '8px 16px',
                          backgroundColor: '#F4F5F7',
                          borderRadius: '6px',
                          border: '1px solid #DFE1E6',
                        }}
                      >
                        <span style={{ fontWeight: '600', color: '#172B4D' }}>{kw.keyword}</span>
                        <span style={{ color: '#6B778C', marginLeft: '8px', fontSize: '12px' }}>
                          ({kw.count}회)
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <p style={{ color: '#6B778C' }}>키워드 데이터를 수집 중입니다...</p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ProjectDetail;