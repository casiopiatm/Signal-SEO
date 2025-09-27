export interface User {
  id: number;
  email: string;
  name: string;
  created_at: string;
}

export interface Project {
  id: number;
  user_id: number;
  name: string;
  domain: string;
  start_url: string;
  max_pages: number;
  max_depth: number;
  crawl_frequency: string;
  is_active: boolean;
  last_crawled_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface Crawl {
  id: number;
  project_id: number;
  status: 'running' | 'completed' | 'failed';
  started_at: string;
  completed_at: string | null;
  pages_crawled: number;
  pages_found: number;
  total_issues: number;
  error_message: string | null;
  created_at: string;
}

export interface Issue {
  id: number;
  page_id: number;
  issue_type_id: number;
  details: Record<string, any>;
  status: 'open' | 'resolved' | 'ignored';
  resolved_at: string | null;
  created_at: string;
}

export interface IssueType {
  id: number;
  code: string;
  name: string;
  description: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  category: string;
}

export interface CrawlReport {
  crawl_id: number;
  status: string;
  pages_crawled: number;
  total_issues: number;
  issues_by_severity: Record<string, number>;
  top_issues: IssueStatistics[];
}

export interface IssueStatistics {
  type: string;
  count: number;
  affected_pages: string[];
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  name: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface ActionItem {
  priority: 'critical' | 'high' | 'medium' | 'low';
  category: string;
  issue: string;
  recommendation: string;
  impact: string;
}

export interface PageDetail {
  id: number;
  url: string;
  title: string | null;
  seo_score: number | null;
  keywords: string[] | null;
  estimated_traffic: number | null;
  action_items: ActionItem[] | null;
  status_code: number;
  load_time_ms: number;
  word_count: number;
}

// AI Recommendations types
export interface AIRecommendation {
  priority: 'critical' | 'high' | 'medium' | 'low';
  category: string;
  title: string;
  description: string;
  actionItems: string[];
  estimatedImpact: string;
  timeToImplement: string;
}

export interface AIAnalysisData {
  project_info: {
    id: number;
    name: string;
    domain: string;
  };
  crawl_info: {
    id: number;
    created_at: string;
    pages_crawled: number;
    overall_score: number;
  };
  ai_recommendations: AIRecommendation[];
}

// Naver Trends types
export interface NaverKeywordData {
  keyword: string;
  data: Array<{
    period: string;
    ratio: number;
  }>;
}

export interface NaverTrendData {
  project_id: number;
  analysis_summary: {
    keywords_analyzed: number;
    period_months: number;
    trend_summary: string;
    total_recommendations: number;
  };
  keyword_performance: Array<{
    keyword: string;
    average_ratio: number;
    trend_direction: 'increasing' | 'decreasing' | 'stable';
    peak_period: string;
  }>;
  growth_trends: Array<{
    keyword: string;
    growth_rate: number;
    period: string;
  }>;
  peak_periods: Array<{
    keyword: string;
    peak_date: string;
    peak_value: number;
  }>;
  seasonal_patterns: Array<{
    keyword: string;
    pattern: string;
    description: string;
  }>;
  recommendations: Array<{
    type: 'opportunity' | 'optimization' | 'monitoring';
    keyword: string;
    recommendation: string;
    priority: 'high' | 'medium' | 'low';
  }>;
  chart_data: NaverKeywordData[];
}