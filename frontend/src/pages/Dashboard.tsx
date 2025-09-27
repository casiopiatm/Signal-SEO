import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FolderKanban, Activity, AlertCircle, TrendingUp, CheckCircle, Plus } from 'lucide-react';
import { XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area, RadialBarChart, RadialBar } from 'recharts';
import { projectsAPI } from '../services/api';
import { Project } from '../types';
import ThemeToggle from '../components/ThemeToggle';

const Dashboard: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const data = await projectsAPI.getAll();
      setProjects(data);
    } catch (error) {
      console.error('Failed to load projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const stats = {
    totalProjects: projects.length,
    activeProjects: projects.filter(p => p.is_active).length,
    recentCrawls: projects.filter(p => p.last_crawled_at).length,
  };

  const crawlHistoryData = [
    { name: 'Mon', crawls: 4, issues: 24 },
    { name: 'Tue', crawls: 7, issues: 18 },
    { name: 'Wed', crawls: 3, issues: 32 },
    { name: 'Thu', crawls: 8, issues: 15 },
    { name: 'Fri', crawls: 6, issues: 28 },
    { name: 'Sat', crawls: 2, issues: 12 },
    { name: 'Sun', crawls: 5, issues: 20 },
  ];

  const issueDistribution = [
    { name: 'Critical', value: 8, color: '#DE350B' },
    { name: 'High', value: 24, color: '#FF8B00' },
    { name: 'Medium', value: 35, color: '#0052CC' },
    { name: 'Low', value: 18, color: '#00875A' },
  ];

  const recentActivity = [
    { id: 1, type: 'crawl', project: 'Main Website', time: '2 minutes ago', status: 'completed' },
    { id: 2, type: 'issue', project: 'Blog Site', time: '15 minutes ago', status: 'critical' },
    { id: 3, type: 'crawl', project: 'E-commerce', time: '1 hour ago', status: 'running' },
    { id: 4, type: 'project', project: 'Landing Page', time: '3 hours ago', status: 'created' },
  ];

  return (
    <div className="animate-fade-in-up">
      <div className="confluence-header" style={{ marginBottom: '40px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <h1 className="confluence-title" style={{ fontSize: '32px', marginBottom: '8px' }}>
              Dashboard
            </h1>
            <p className="confluence-subtitle" style={{ fontSize: '16px' }}>
              Welcome back! Here's what's happening with your SEO analytics
            </p>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <ThemeToggle />
            <Link to="/projects" className="confluence-btn confluence-btn-primary" style={{ fontSize: '16px', padding: '12px 24px' }}>
              <Plus size={20} />
              New Project
            </Link>
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="confluence-grid confluence-grid-4" style={{ marginBottom: '40px' }}>
        <div className="confluence-card confluence-card-interactive animate-slide-in-left">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Total Projects
              </div>
              <div className="animate-count-up" style={{ fontSize: '32px', fontWeight: '600', color: '#172B4D' }}>
                {stats.totalProjects}
              </div>
            </div>
            <div style={{ padding: '12px', backgroundColor: '#DEEBFF', borderRadius: '8px' }}>
              <FolderKanban size={24} color="#0052CC" />
            </div>
          </div>
        </div>

        <div className="confluence-card confluence-card-interactive animate-slide-in-left" style={{ animationDelay: '0.1s' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Active Projects
              </div>
              <div className="animate-count-up" style={{ fontSize: '32px', fontWeight: '600', color: '#172B4D' }}>
                {stats.activeProjects}
              </div>
            </div>
            <div style={{ padding: '12px', backgroundColor: '#E3FCEF', borderRadius: '8px' }}>
              <Activity size={24} color="#00875A" />
            </div>
          </div>
        </div>

        <div className="confluence-card confluence-card-interactive animate-slide-in-left" style={{ animationDelay: '0.2s' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Recent Crawls
              </div>
              <div className="animate-count-up" style={{ fontSize: '32px', fontWeight: '600', color: '#172B4D' }}>
                {stats.recentCrawls}
              </div>
            </div>
            <div style={{ padding: '12px', backgroundColor: '#FFF0B3', borderRadius: '8px' }}>
              <TrendingUp size={24} color="#FF8B00" />
            </div>
          </div>
        </div>

        <div className="confluence-card confluence-card-interactive animate-slide-in-left" style={{ animationDelay: '0.3s' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '8px' }}>
                Issues Found
              </div>
              <div className="animate-count-up" style={{ fontSize: '32px', fontWeight: '600', color: '#172B4D' }}>
                85
              </div>
            </div>
            <div style={{ padding: '12px', backgroundColor: '#FFEBE6', borderRadius: '8px' }}>
              <AlertCircle size={24} color="#DE350B" />
            </div>
          </div>
        </div>
      </div>

      {/* Charts and Analytics */}
      <div className="confluence-grid confluence-grid-3" style={{ marginBottom: '40px', gap: '24px' }}>
        <div className="confluence-card animate-fade-in-up" style={{ animationDelay: '0.4s', minHeight: '350px' }}>
          <div className="confluence-card-header">
            <h2 className="confluence-card-title">Crawl Activity & Issues</h2>
            <span className="confluence-subtitle">Last 7 days</span>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={200}>
              <AreaChart data={crawlHistoryData}>
                <defs>
                  <linearGradient id="colorCrawls" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#667eea" stopOpacity={0.9}/>
                    <stop offset="95%" stopColor="#667eea" stopOpacity={0.1}/>
                  </linearGradient>
                  <linearGradient id="colorIssues" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#f093fb" stopOpacity={0.9}/>
                    <stop offset="95%" stopColor="#f093fb" stopOpacity={0.1}/>
                  </linearGradient>
                  <filter id="glow">
                    <feDropShadow dx="0" dy="0" stdDeviation="3" floodColor="#667eea" floodOpacity="0.3"/>
                  </filter>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                <XAxis
                  dataKey="name"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fontSize: 12, fill: 'var(--confluence-text-secondary)' }}
                />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  tick={{ fontSize: 12, fill: 'var(--confluence-text-secondary)' }}
                />
                <Tooltip
                  contentStyle={{
                    background: 'var(--confluence-card-bg)',
                    border: '1px solid var(--confluence-border)',
                    borderRadius: '8px',
                    boxShadow: 'var(--confluence-shadow-lg)'
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="issues"
                  stroke="#f093fb"
                  strokeWidth={3}
                  fill="url(#colorIssues)"
                  filter="url(#glow)"
                />
                <Area
                  type="monotone"
                  dataKey="crawls"
                  stroke="#667eea"
                  strokeWidth={3}
                  fill="url(#colorCrawls)"
                  filter="url(#glow)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="confluence-card animate-fade-in-up" style={{ animationDelay: '0.5s', minHeight: '350px' }}>
          <div className="confluence-card-header">
            <h2 className="confluence-card-title">Issue Distribution</h2>
            <span className="confluence-subtitle">By severity</span>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={200}>
              <RadialBarChart
                cx="50%"
                cy="50%"
                innerRadius="20%"
                outerRadius="90%"
                data={issueDistribution.map((item) => ({
                  ...item,
                  fill: item.color,
                  uv: item.value,
                  pv: 100,
                }))}
                startAngle={90}
                endAngle={450}
              >
                <defs>
                  <filter id="shadow">
                    <feDropShadow dx="0" dy="4" stdDeviation="4" floodOpacity="0.3"/>
                  </filter>
                </defs>
                <RadialBar
                  dataKey="uv"
                  cornerRadius={8}
                  fill="url(#colorGradient)"
                  filter="url(#shadow)"
                />
                <Tooltip
                  contentStyle={{
                    background: 'var(--confluence-card-bg)',
                    border: '1px solid var(--confluence-border)',
                    borderRadius: '8px',
                    boxShadow: 'var(--confluence-shadow-lg)'
                  }}
                />
              </RadialBarChart>
            </ResponsiveContainer>
            <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', marginTop: '8px', flexWrap: 'wrap' }}>
              {issueDistribution.map((item) => (
                <div key={item.name} style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <div style={{
                    width: '12px',
                    height: '12px',
                    background: `linear-gradient(135deg, ${item.color}, ${item.color}CC)`,
                    borderRadius: '50%',
                    boxShadow: `0 2px 4px ${item.color}40`
                  }} />
                  <span style={{ fontSize: '11px', color: 'var(--confluence-text-secondary)', fontWeight: '500' }}>
                    {item.name} ({item.value})
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="confluence-card animate-fade-in-up" style={{ animationDelay: '0.6s' }}>
          <div className="confluence-card-header">
            <h2 className="confluence-card-title">Recent Activity</h2>
            <span className="confluence-subtitle">Live feed</span>
          </div>
          <div className="confluence-card-body">
            <div className="timeline">
              {recentActivity.map((activity, index) => (
                <div key={activity.id} className="timeline-item" style={{ animationDelay: `${0.7 + index * 0.1}s` }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <div>
                      <div style={{ fontSize: '14px', fontWeight: '500', color: '#172B4D', marginBottom: '2px' }}>
                        {activity.type === 'crawl' ? '🔄' : activity.type === 'issue' ? '⚠️' : '📁'} {activity.project}
                      </div>
                      <div style={{ fontSize: '12px', color: '#8993A4' }}>
                        {activity.time}
                      </div>
                    </div>
                    <span className={`confluence-badge confluence-badge-${activity.status}`}>
                      {activity.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Enhanced Project Cards */}
      <div className="confluence-grid confluence-grid-2" style={{ gap: '24px' }}>
        <div className="confluence-card animate-fade-in-up" style={{ animationDelay: '0.7s' }}>
          <div className="confluence-card-header">
            <h2 className="confluence-card-title">Recent Projects</h2>
            <Link to="/projects" className="confluence-btn confluence-btn-secondary" style={{ fontSize: '12px', padding: '6px 12px' }}>
              View All
            </Link>
          </div>
          <div className="confluence-card-body">
            {loading ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {[1, 2, 3].map((i) => (
                  <div key={i} className="skeleton" style={{ height: '60px', borderRadius: '8px' }}></div>
                ))}
              </div>
            ) : projects.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '32px' }}>
                <FolderKanban size={48} color="#C1C7D0" style={{ margin: '0 auto 16px' }} />
                <p style={{ color: '#8993A4', marginBottom: '16px' }}>No projects yet</p>
                <Link to="/projects" className="confluence-btn confluence-btn-primary">
                  Create Your First Project
                </Link>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {projects.slice(0, 4).map((project, index) => (
                  <Link
                    key={project.id}
                    to={`/projects/${project.id}`}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '16px',
                      background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
                      borderRadius: '12px',
                      textDecoration: 'none',
                      border: '1px solid #e0e6ed',
                      animationDelay: `${0.8 + index * 0.1}s`,
                    }}
                    className="confluence-card-interactive animate-slide-in-left"
                  >
                    <div>
                      <div style={{ fontWeight: '600', color: '#172B4D', marginBottom: '4px', fontSize: '16px' }}>
                        {project.name}
                      </div>
                      <div style={{ fontSize: '13px', color: '#5E6C84' }}>
                        🌐 {project.domain}
                      </div>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      {project.is_active ? (
                        <span className="confluence-badge confluence-badge-completed">
                          <CheckCircle size={12} style={{ display: 'inline', marginRight: '4px' }} />
                          Active
                        </span>
                      ) : (
                        <span className="confluence-badge" style={{ backgroundColor: '#F4F5F7', color: '#8993A4' }}>
                          Inactive
                        </span>
                      )}
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="confluence-card animate-fade-in-up" style={{ animationDelay: '0.8s' }}>
          <div className="confluence-card-header">
            <h2 className="confluence-card-title">Quick Actions</h2>
            <span className="confluence-subtitle">Get started</span>
          </div>
          <div className="confluence-card-body">
            <div style={{ display: 'grid', gap: '16px' }}>
              <Link
                to="/projects"
                className="confluence-btn confluence-btn-primary confluence-card-interactive"
                style={{
                  width: '100%',
                  justifyContent: 'center',
                  padding: '16px',
                  fontSize: '16px',
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  border: 'none',
                }}
              >
                <Plus size={20} />
                Create New Project
              </Link>
              <Link
                to="/issues"
                className="confluence-btn confluence-btn-secondary confluence-card-interactive"
                style={{
                  width: '100%',
                  justifyContent: 'center',
                  padding: '16px',
                  fontSize: '16px',
                }}
              >
                <AlertCircle size={20} />
                View All Issues
              </Link>
              <div className="confluence-card glass-card" style={{ padding: '16px', textAlign: 'center' }}>
                <div style={{ fontSize: '20px', marginBottom: '8px' }}>💡</div>
                <div style={{ fontSize: '14px', fontWeight: '500', color: '#172B4D', marginBottom: '4px' }}>
                  Pro Tip
                </div>
                <div style={{ fontSize: '12px', color: '#5E6C84' }}>
                  Regular crawls help maintain optimal SEO performance
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Floating Action Button */}
      <Link to="/projects" className="floating-action">
        <Plus size={24} />
      </Link>
    </div>
  );
};

export default Dashboard;