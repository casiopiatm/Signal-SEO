import React, { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { projectsAPI } from '../services/api';
import { Project, AIAnalysisData, NaverTrendData } from '../types';
import { Search, TrendingUp, Target, BarChart3, Globe, CheckCircle, Brain, Sparkles } from 'lucide-react';

const TrendAnalysis: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [googleConnected, setGoogleConnected] = useState(false);
  const [aiAnalysisLoading, setAiAnalysisLoading] = useState(false);
  const [aiRecommendations, setAiRecommendations] = useState<AIAnalysisData | null>(null);
  const [naverTrendLoading, setNaverTrendLoading] = useState(false);
  const [naverTrendData, setNaverTrendData] = useState<NaverTrendData | null>(null);
  const [keywordInput, setKeywordInput] = useState('웹 개발, SEO, 마케팅');
  const [showKeywordInput, setShowKeywordInput] = useState(false);
  const [googleDataLoading, setGoogleDataLoading] = useState(false);
  const [googleSearchData, setGoogleSearchData] = useState<any>(null);
  const [searchParams] = useSearchParams();

  useEffect(() => {
    loadProjects();

    // OAuth 인증 결과 확인
    const authStatus = searchParams.get('auth');
    if (authStatus === 'success') {
      setGoogleConnected(true);
      // 연동 성공 시 데이터 로드
      if (selectedProject) {
        loadGoogleSearchData();
      }
    }
  }, [searchParams]);

  useEffect(() => {
    console.log('프로젝트 또는 Google 연동 상태 변경:', { googleConnected, selectedProject: selectedProject?.id });
    if (googleConnected && selectedProject) {
      console.log('Google Search Console 데이터 로드 시작 (프로젝트 변경)');
      loadGoogleSearchData();
    }
  }, [googleConnected, selectedProject]);

  const loadProjects = async () => {
    try {
      const data = await projectsAPI.getAll();
      setProjects(data);
      if (data.length > 0) {
        setSelectedProject(data[0]);
      }
    } catch (error) {
      console.error('Failed to load projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleConnect = async () => {
    console.log('Google 연동 버튼 클릭됨');
    console.log('API URL:', process.env.REACT_APP_API_URL);

    try {
      const token = localStorage.getItem('access_token');
      if (!token) {
        alert('로그인이 필요합니다');
        return;
      }

      const apiUrl = `${process.env.REACT_APP_API_URL || 'http://localhost:8080'}/api/google/auth/url`;
      console.log('호출할 API URL:', apiUrl);

      const response = await fetch(apiUrl, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      console.log('API 응답 상태:', response.status);

      if (!response.ok) {
        if (response.status === 403) {
          throw new Error('Google Cloud Console에서 리다이렉트 URI를 등록해주세요: http://localhost:3000/auth/callback');
        }
        throw new Error(`API 호출 실패: ${response.status}`);
      }

      const data = await response.json();
      console.log('API 응답 데이터:', data);

      if (data.auth_url) {
        console.log('Google OAuth URL로 리디렉션:', data.auth_url);
        window.location.href = data.auth_url;
      } else {
        console.error('auth_url이 응답에 없습니다:', data);
      }
    } catch (error) {
      console.error('Google 연동 실패:', error);
      const errorMessage = error instanceof Error ? error.message : String(error);
      alert(`Google 연동 실패: ${errorMessage}`);
    }
  };

  const handleAIAnalysis = async () => {
    if (!selectedProject) {
      alert('프로젝트를 선택해주세요');
      return;
    }

    setAiAnalysisLoading(true);
    console.log('AI 분석 시작:', selectedProject.id);

    try {
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8080'}/api/ai/seo-recommendations/${selectedProject.id}`);
      console.log('AI API 응답 상태:', response.status);

      if (!response.ok) {
        throw new Error(`AI 분석 API 호출 실패: ${response.status}`);
      }

      const data = await response.json();
      console.log('AI 분석 결과:', data);

      setAiRecommendations(data);
    } catch (error) {
      console.error('AI 분석 실패:', error);
      const errorMessage = error instanceof Error ? error.message : String(error);
      alert(`AI 분석 실패: ${errorMessage}`);
    } finally {
      setAiAnalysisLoading(false);
    }
  };

  const handleNaverTrendAnalysis = async () => {
    if (!selectedProject) {
      alert('프로젝트를 선택해주세요');
      return;
    }

    if (!showKeywordInput) {
      setShowKeywordInput(true);
      return;
    }

    if (!keywordInput.trim()) {
      alert('키워드를 입력해주세요');
      return;
    }

    const keywords = keywordInput.trim();

    setNaverTrendLoading(true);
    console.log('네이버 트렌드 분석 시작:', keywords);

    try {
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:8080'}/api/naver/trend-analysis/${selectedProject.id}?keywords=${encodeURIComponent(keywords)}&period_months=12`);
      console.log('네이버 API 응답 상태:', response.status);

      if (!response.ok) {
        throw new Error(`네이버 트렌드 API 호출 실패: ${response.status}`);
      }

      const data = await response.json();
      console.log('네이버 트렌드 결과:', data);

      setNaverTrendData(data);
      setShowKeywordInput(false);
    } catch (error) {
      console.error('네이버 트렌드 분석 실패:', error);
      const errorMessage = error instanceof Error ? error.message : String(error);
      alert(`네이버 트렌드 분석 실패: ${errorMessage}`);
    } finally {
      setNaverTrendLoading(false);
    }
  };

  const loadGoogleSearchData = async () => {
    if (!selectedProject) return;

    setGoogleDataLoading(true);
    console.log('Google Search Console 데이터 로드 시작:', selectedProject.id);

    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(
        `${process.env.REACT_APP_API_URL || 'http://localhost:8080'}/api/google/search-analytics/${selectedProject.id}?days=30`,
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      console.log('Google API 응답 상태:', response.status);

      if (!response.ok) {
        if (response.status === 401) {
          setGoogleConnected(false);
          throw new Error('Google Search Console 연동이 필요합니다');
        }
        throw new Error(`API 호출 실패: ${response.status}`);
      }

      const data = await response.json();
      console.log('Google Search Console 데이터:', data);

      setGoogleSearchData(data);
    } catch (error) {
      console.error('Google Search Console 데이터 로드 실패:', error);
      const errorMessage = error instanceof Error ? error.message : String(error);
      if (!errorMessage.includes('연동이 필요')) {
        alert(`Google Search Console 데이터 로드 실패: ${errorMessage}`);
      }
    } finally {
      setGoogleDataLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="confluence-card">
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="confluence-header">
        <div>
          <h1 className="confluence-title">Trend Analysis</h1>
          <p className="confluence-subtitle">
            검색엔진 데이터 기반 키워드 트렌드 및 경쟁사 분석
          </p>
        </div>
      </div>

      {projects.length === 0 ? (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <TrendingUp size={64} color="#C1C7D0" style={{ margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            분석할 프로젝트가 없습니다
          </h2>
          <p style={{ color: '#8993A4', marginBottom: '24px' }}>
            먼저 프로젝트를 생성하고 크롤링을 진행하세요
          </p>
          <Link to="/projects" className="confluence-btn confluence-btn-primary">
            프로젝트 생성하기
          </Link>
        </div>
      ) : (
        <div>
          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">프로젝트 선택</h2>
            </div>
            <div className="confluence-card-body">
              <select
                value={selectedProject?.id || ''}
                onChange={(e) => {
                  const project = projects.find(p => p.id === parseInt(e.target.value));
                  console.log('프로젝트 선택됨:', project);
                  setSelectedProject(project || null);
                }}
                style={{
                  width: '100%',
                  padding: '12px',
                  borderRadius: '6px',
                  border: '1px solid #DFE1E6',
                  fontSize: '14px'
                }}
              >
                {projects.map(project => (
                  <option key={project.id} value={project.id}>
                    {project.name} ({project.domain})
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="confluence-grid confluence-grid-2" style={{ marginBottom: '24px' }}>
            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">검색엔진 색인 데이터</h2>
              </div>
              <div className="confluence-card-body">
                <div style={{ padding: '32px', textAlign: 'center', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                  {googleConnected ? (
                    <>
                      <CheckCircle size={48} color="#00875A" style={{ margin: '0 auto 16px' }} />
                      <p style={{ color: '#172B4D', fontWeight: '600', marginBottom: '8px' }}>
                        Google Search Console 연동 완료
                      </p>
                      <p style={{ fontSize: '14px', color: '#6B778C', marginBottom: '16px' }}>
                        {googleDataLoading ? '검색 성능 데이터를 불러오는 중...' : '최근 30일 검색 성능 데이터'}
                      </p>

                      {googleSearchData && (
                        <div style={{ marginTop: '24px', textAlign: 'left', backgroundColor: '#FFFFFF', padding: '20px', borderRadius: '8px', border: '1px solid #DFE1E6' }}>
                          {/* 요약 정보 */}
                          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' }}>
                            <div style={{ padding: '16px', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                              <div style={{ fontSize: '12px', color: '#6B778C', marginBottom: '4px' }}>총 클릭수</div>
                              <div style={{ fontSize: '24px', fontWeight: '600', color: '#172B4D' }}>
                                {googleSearchData.summary.total_clicks.toLocaleString()}
                              </div>
                            </div>
                            <div style={{ padding: '16px', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                              <div style={{ fontSize: '12px', color: '#6B778C', marginBottom: '4px' }}>총 노출수</div>
                              <div style={{ fontSize: '24px', fontWeight: '600', color: '#172B4D' }}>
                                {googleSearchData.summary.total_impressions.toLocaleString()}
                              </div>
                            </div>
                            <div style={{ padding: '16px', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                              <div style={{ fontSize: '12px', color: '#6B778C', marginBottom: '4px' }}>평균 CTR</div>
                              <div style={{ fontSize: '24px', fontWeight: '600', color: '#172B4D' }}>
                                {googleSearchData.summary.average_ctr.toFixed(2)}%
                              </div>
                            </div>
                            <div style={{ padding: '16px', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                              <div style={{ fontSize: '12px', color: '#6B778C', marginBottom: '4px' }}>평균 순위</div>
                              <div style={{ fontSize: '24px', fontWeight: '600', color: '#172B4D' }}>
                                {googleSearchData.summary.average_position.toFixed(1)}위
                              </div>
                            </div>
                          </div>

                          {/* 상위 검색 쿼리 */}
                          {googleSearchData.top_queries && googleSearchData.top_queries.length > 0 && (
                            <div style={{ marginBottom: '24px' }}>
                              <h4 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>
                                상위 검색 쿼리 (Top 10)
                              </h4>
                              <div style={{ overflowX: 'auto' }}>
                                <table style={{ width: '100%', fontSize: '14px', borderCollapse: 'collapse' }}>
                                  <thead>
                                    <tr style={{ borderBottom: '2px solid #DFE1E6' }}>
                                      <th style={{ padding: '8px', textAlign: 'left', color: '#6B778C' }}>검색어</th>
                                      <th style={{ padding: '8px', textAlign: 'right', color: '#6B778C' }}>클릭</th>
                                      <th style={{ padding: '8px', textAlign: 'right', color: '#6B778C' }}>노출</th>
                                      <th style={{ padding: '8px', textAlign: 'right', color: '#6B778C' }}>CTR</th>
                                      <th style={{ padding: '8px', textAlign: 'right', color: '#6B778C' }}>순위</th>
                                    </tr>
                                  </thead>
                                  <tbody>
                                    {googleSearchData.top_queries.slice(0, 10).map((query: any, index: number) => (
                                      <tr key={index} style={{ borderBottom: '1px solid #F4F5F7' }}>
                                        <td style={{ padding: '8px', color: '#172B4D' }}>{query.query}</td>
                                        <td style={{ padding: '8px', textAlign: 'right', color: '#172B4D' }}>{query.clicks}</td>
                                        <td style={{ padding: '8px', textAlign: 'right', color: '#172B4D' }}>{query.impressions}</td>
                                        <td style={{ padding: '8px', textAlign: 'right', color: '#172B4D' }}>{(query.ctr * 100).toFixed(2)}%</td>
                                        <td style={{ padding: '8px', textAlign: 'right', color: '#172B4D' }}>{query.position.toFixed(1)}</td>
                                      </tr>
                                    ))}
                                  </tbody>
                                </table>
                              </div>
                            </div>
                          )}

                          {/* 개선 기회 */}
                          {googleSearchData.opportunities && (
                            <div>
                              <h4 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>
                                개선 기회
                              </h4>
                              {googleSearchData.opportunities.high_impression_low_ctr.length > 0 && (
                                <div style={{ marginBottom: '16px', padding: '12px', backgroundColor: '#FFF4E6', borderRadius: '8px' }}>
                                  <div style={{ fontSize: '14px', fontWeight: '600', color: '#FF8B00', marginBottom: '8px' }}>
                                    노출은 많지만 CTR이 낮은 키워드
                                  </div>
                                  {googleSearchData.opportunities.high_impression_low_ctr.slice(0, 3).map((opp: any, index: number) => (
                                    <div key={index} style={{ fontSize: '13px', color: '#172B4D', marginBottom: '4px' }}>
                                      • {opp.query} - 노출: {opp.impressions}, CTR: {(opp.ctr * 100).toFixed(2)}%
                                    </div>
                                  ))}
                                  <div style={{ fontSize: '12px', color: '#6B778C', marginTop: '8px' }}>
                                    💡 제목과 메타 설명을 개선하면 클릭률을 높일 수 있습니다.
                                  </div>
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      )}
                    </>
                  ) : (
                    <>
                      <Globe size={48} color="#6B778C" style={{ margin: '0 auto 16px' }} />
                      <p style={{ color: '#172B4D', fontWeight: '600', marginBottom: '8px' }}>
                        Google Search Console 연동 필요
                      </p>
                      <p style={{ fontSize: '14px', color: '#6B778C', marginBottom: '16px' }}>
                        OAuth 2.0 인증으로 검색 성능 데이터를 연동합니다
                      </p>
                      <button
                        onClick={handleGoogleConnect}
                        className="confluence-btn confluence-btn-primary"
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}
                      >
                        <Globe size={16} />
                        Google 연동하기
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>

            <div className="confluence-card">
              <div className="confluence-card-header">
                <h2 className="confluence-card-title">네이버 검색 트렌드</h2>
              </div>
              <div className="confluence-card-body">
                <div style={{ padding: '32px', textAlign: 'center', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                  <BarChart3 size={48} color="#6B778C" style={{ margin: '0 auto 16px' }} />
                  <p style={{ color: '#172B4D', fontWeight: '600', marginBottom: '8px' }}>
                    네이버 데이터랩 검색 트렌드 분석
                  </p>
                  <p style={{ fontSize: '14px', color: '#6B778C', marginBottom: '16px' }}>
                    한국어 키워드의 검색 트렌드와 계절성 패턴을 분석합니다
                  </p>
                  {selectedProject ? (
                    <>
                      <button
                        onClick={handleNaverTrendAnalysis}
                        disabled={naverTrendLoading}
                        className="confluence-btn confluence-btn-secondary"
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '8px',
                          opacity: naverTrendLoading ? 0.6 : 1
                        }}
                      >
                        <TrendingUp size={16} />
                        {naverTrendLoading ? '검색어 트렌드 분석 중...' : showKeywordInput ? '분석 시작' : '검색어 트렌드 분석'}
                      </button>

                      {showKeywordInput && (
                        <div style={{ marginTop: '16px', padding: '16px', backgroundColor: '#F4F5F7', borderRadius: '8px', border: '1px solid #DFE1E6' }}>
                          <label style={{ display: 'block', fontSize: '14px', fontWeight: '600', color: '#172B4D', marginBottom: '8px' }}>
                            분석할 검색어를 입력하세요 (쉼표로 구분, 최대 5개)
                          </label>
                          <input
                            type="text"
                            value={keywordInput}
                            onChange={(e) => setKeywordInput(e.target.value)}
                            placeholder="예: 웹 개발, SEO, 마케팅, 온라인 광고"
                            style={{
                              width: '100%',
                              padding: '8px 12px',
                              border: '1px solid #DFE1E6',
                              borderRadius: '4px',
                              fontSize: '14px',
                              marginBottom: '12px'
                            }}
                          />
                          <div style={{ display: 'flex', gap: '8px' }}>
                            <button
                              onClick={handleNaverTrendAnalysis}
                              disabled={naverTrendLoading || !keywordInput.trim()}
                              className="confluence-btn confluence-btn-primary"
                              style={{
                                fontSize: '12px',
                                padding: '6px 12px',
                                opacity: naverTrendLoading || !keywordInput.trim() ? 0.6 : 1
                              }}
                            >
                              {naverTrendLoading ? '분석 중...' : '분석 시작'}
                            </button>
                            <button
                              onClick={() => setShowKeywordInput(false)}
                              className="confluence-btn"
                              style={{
                                fontSize: '12px',
                                padding: '6px 12px',
                                backgroundColor: '#F4F5F7',
                                color: '#42526E'
                              }}
                            >
                              취소
                            </button>
                          </div>
                        </div>
                      )}
                    </>
                  ) : (
                    <p style={{ fontSize: '14px', color: '#FF8B00' }}>
                      프로젝트를 선택하고 트렌드 분석을 시작하세요
                    </p>
                  )}

                  {naverTrendData && (
                    <div style={{ marginTop: '24px', textAlign: 'left', backgroundColor: '#FFFFFF', padding: '16px', borderRadius: '8px', border: '1px solid #DFE1E6' }}>
                      <h4 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>
                        검색어 트렌드 분석 결과
                      </h4>

                      {naverTrendData.analysis_summary && (
                        <div style={{ marginBottom: '16px' }}>
                          <h5 style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: '#42526E' }}>
                            분석 요약:
                          </h5>
                          <p style={{ fontSize: '14px', color: '#172B4D', marginBottom: '8px' }}>
                            • 분석 키워드: {naverTrendData.analysis_summary.keywords_analyzed}개
                          </p>
                          <p style={{ fontSize: '14px', color: '#172B4D', marginBottom: '8px' }}>
                            • 분석 기간: {naverTrendData.analysis_summary.period_months}개월
                          </p>
                          <p style={{ fontSize: '14px', color: '#172B4D' }}>
                            • 트렌드 요약: {naverTrendData.analysis_summary.trend_summary || '안정적 트렌드'}
                          </p>
                        </div>
                      )}

                      {naverTrendData.growth_trends && naverTrendData.growth_trends.length > 0 && (
                        <div style={{ marginBottom: '16px' }}>
                          <h5 style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: '#42526E' }}>
                            성장 트렌드:
                          </h5>
                          {naverTrendData.growth_trends.slice(0, 3).map((trend, index) => (
                            <div key={index} style={{ fontSize: '14px', color: '#172B4D', marginBottom: '4px' }}>
                              • {trend.keyword}: {trend.growth_rate > 0 ? '+' : ''}{trend.growth_rate}%
                              <span style={{ color: trend.growth_rate > 0 ? '#00875A' : '#DE350B', marginLeft: '4px' }}>
                                ({trend.growth_rate > 0 ? '증가' : trend.growth_rate < 0 ? '감소' : '안정'})
                              </span>
                            </div>
                          ))}
                        </div>
                      )}

                      {naverTrendData.recommendations && naverTrendData.recommendations.length > 0 && (
                        <div>
                          <h5 style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: '#42526E' }}>
                            키워드 추천:
                          </h5>
                          {naverTrendData.recommendations.slice(0, 3).map((rec, index) => (
                            <div key={index} style={{ fontSize: '14px', color: '#172B4D', marginBottom: '4px' }}>
                              • {rec.keyword} - {rec.recommendation}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">키워드 트렌드 분석</h2>
            </div>
            <div className="confluence-card-body">
              <div style={{ padding: '32px', textAlign: 'center', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                <TrendingUp size={48} color="#6B778C" style={{ margin: '0 auto 16px' }} />
                <p style={{ color: '#172B4D', fontWeight: '600', marginBottom: '8px' }}>
                  키워드 트렌드 분석 준비 중
                </p>
                <p style={{ fontSize: '14px', color: '#6B778C', marginBottom: '16px' }}>
                  검색량, 경쟁도, 계절성 트렌드를 분석합니다
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxWidth: '400px', margin: '0 auto', textAlign: 'left' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '8px', height: '8px', backgroundColor: '#00875A', borderRadius: '50%' }} />
                    <span style={{ fontSize: '14px', color: '#42526E' }}>검색량 추이 분석</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '8px', height: '8px', backgroundColor: '#0052CC', borderRadius: '50%' }} />
                    <span style={{ fontSize: '14px', color: '#42526E' }}>키워드 난이도 평가</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '8px', height: '8px', backgroundColor: '#FF8B00', borderRadius: '50%' }} />
                    <span style={{ fontSize: '14px', color: '#42526E' }}>계절성 트렌드 파악</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="confluence-card">
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">경쟁사 키워드 분석</h2>
            </div>
            <div className="confluence-card-body">
              <div style={{ padding: '32px', textAlign: 'center', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                <Target size={48} color="#6B778C" style={{ margin: '0 auto 16px' }} />
                <p style={{ color: '#172B4D', fontWeight: '600', marginBottom: '8px' }}>
                  경쟁사 분석 준비 중
                </p>
                <p style={{ fontSize: '14px', color: '#6B778C', marginBottom: '16px' }}>
                  유사 사이트의 상위 키워드와 전략을 분석합니다
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxWidth: '400px', margin: '0 auto', textAlign: 'left' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '8px', height: '8px', backgroundColor: '#00875A', borderRadius: '50%' }} />
                    <span style={{ fontSize: '14px', color: '#42526E' }}>경쟁사 상위 키워드 추출</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '8px', height: '8px', backgroundColor: '#0052CC', borderRadius: '50%' }} />
                    <span style={{ fontSize: '14px', color: '#42526E' }}>키워드 겹침률 분석</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '8px', height: '8px', backgroundColor: '#FF8B00', borderRadius: '50%' }} />
                    <span style={{ fontSize: '14px', color: '#42526E' }}>신규 기회 키워드 발굴</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginBottom: '24px' }}>
            <div className="confluence-card-header">
              <h2 className="confluence-card-title">AI 기반 SEO 분석</h2>
            </div>
            <div className="confluence-card-body">
              <div style={{ padding: '32px', textAlign: 'center', backgroundColor: '#F4F5F7', borderRadius: '8px' }}>
                <Brain size={48} color="#6B778C" style={{ margin: '0 auto 16px' }} />
                <p style={{ color: '#172B4D', fontWeight: '600', marginBottom: '8px' }}>
                  Google Gemini AI 기반 맞춤형 SEO 추천
                </p>
                <p style={{ fontSize: '14px', color: '#6B778C', marginBottom: '16px' }}>
                  현재 사이트 상태를 분석하여 AI가 개선방안을 제안합니다
                </p>
                {selectedProject ? (
                  <button
                    onClick={handleAIAnalysis}
                    disabled={aiAnalysisLoading}
                    className="confluence-btn confluence-btn-primary"
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '8px',
                      opacity: aiAnalysisLoading ? 0.6 : 1
                    }}
                  >
                    <Sparkles size={16} />
                    {aiAnalysisLoading ? 'AI 분석 중...' : 'AI 분석 시작'}
                  </button>
                ) : (
                  <p style={{ fontSize: '14px', color: '#FF8B00' }}>
                    프로젝트를 선택하고 AI 분석을 시작하세요
                  </p>
                )}

                {aiRecommendations && (
                  <div style={{ marginTop: '24px', textAlign: 'left', backgroundColor: '#FFFFFF', padding: '16px', borderRadius: '8px', border: '1px solid #DFE1E6' }}>
                    <h4 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px', color: '#172B4D' }}>
                      AI 분석 결과
                    </h4>
                    {aiRecommendations.ai_recommendations && aiRecommendations.ai_recommendations.length > 0 && (
                      <div style={{ marginBottom: '16px' }}>
                        <h5 style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: '#42526E' }}>
                          우선순위 개선사항:
                        </h5>
                        <ul style={{ margin: 0, paddingLeft: '20px' }}>
                          {aiRecommendations.ai_recommendations.slice(0, 3).map((recommendation, index) => (
                            <li key={index} style={{ fontSize: '14px', color: '#172B4D', marginBottom: '4px' }}>
                              {recommendation.title}: {recommendation.description}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {aiRecommendations.crawl_info && (
                      <div>
                        <h5 style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: '#42526E' }}>
                          프로젝트 정보:
                        </h5>
                        <p style={{ fontSize: '14px', color: '#172B4D', margin: 0, lineHeight: '1.4' }}>
                          • 크롤링된 페이지: {aiRecommendations.crawl_info.pages_crawled}개<br/>
                          • 전체 SEO 점수: {aiRecommendations.crawl_info.overall_score}점
                        </p>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="confluence-card" style={{ marginTop: '24px', backgroundColor: '#DEEBFF', border: '1px solid #0052CC' }}>
            <div className="confluence-card-body">
              <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                <Search size={24} color="#0052CC" />
                <div>
                  <h3 style={{ fontSize: '16px', fontWeight: '600', color: '#0052CC', marginBottom: '4px' }}>
                    API 연동 안내
                  </h3>
                  <p style={{ fontSize: '14px', color: '#0747A6', margin: 0 }}>
                    ✅ Google Search Console & Gemini AI 연동 완료!<br/>
                    네이버 검색어 트렌드 API를 추가하시면 더 정확한 한국어 검색 트렌드 분석이 가능합니다.
                    (<a href="https://developers.naver.com" target="_blank" rel="noopener noreferrer" style={{ color: '#0052CC' }}>네이버 개발자센터</a>에서 신청)
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TrendAnalysis;