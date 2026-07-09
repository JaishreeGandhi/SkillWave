// User Types
export interface User {
  id: string
  email: string
  name: string
  skills?: string[]
  certificates?: string[]
  courses?: string[]
  targetRole?: string
  preferences?: UserPreferences
}

export interface UserPreferences {
  platforms?: string[]
  locations?: string[]
  experienceLevel?: string
}

export interface AuthResponse {
  token: string
  user: User
  refreshToken?: string
}

// Job Types
export interface Job {
  job_id: string
  title: string
  company: string
  location: string
  salary?: string
  description: string
  source: 'Indeed' | 'LinkedIn' | 'GitHub'
  job_url: string
  extracted_skills: string[]
  skill_count: number
  skill_categories: Record<string, string[]>
  match_percentage?: number
  scraped_date: string
}

export interface JobsResponse {
  data: Job[]
  total: number
  page: number
  limit: number
}

// Skill Types
export interface Skill {
  skill: string
  display_name: string
  count: number
  percentage: number
  category: string
  trend?: string
}

export interface SkillAnalytics {
  top_skills: Skill[]
  category_distribution: Record<string, number>
  avg_skills_per_item: number
  unique_skills_found: number
  total_skill_mentions: number
  skills_by_source?: Record<string, Record<string, number>>
}

export interface SyllabusSubjectResult {
  file_name: string
  subject_name?: string
  page_count: number
  detected_topics: string[]
  text_preview?: string
  note?: string
}

export interface SyllabusAnalysisResult {
  program: string
  semester: string
  uploaded_files: number
  market_skill_pool: string[]
  subject_results: SyllabusSubjectResult[]
  detected_topics: string[]
  profile_topics: string[]
  matched_market_topics: string[]
  missing_market_topics: string[]
  recommended_focus: string[]
  syllabus_coverage_percentage: number
  gap_score: number
  summary: {
    matched_count: number
    missing_count: number
    profile_bonus_topics: number
  }
  message?: string
}

export interface ForecastSkill {
  skill: string
  count: number
  category: string
  change?: number
  direction?: 'rising' | 'declining'
}

export interface ForecastSeriesPoint {
  month: string
  count: number
}

export interface ForecastingResult {
  metadata: {
    generated_at: string
    source: string
    assumption?: string
    lookback_months?: number
  }
  top_skills: ForecastSkill[]
  monthly_series: Record<string, ForecastSeriesPoint[]>
  source_skill_counts: Record<string, Record<string, number>>
  category_distribution: Record<string, number>
  rising_skills: ForecastSkill[]
  declining_skills: ForecastSkill[]
}

// Stats Types
export interface PlatformStats {
  platform: string
  jobCount: number
  percentage: number
}

export interface CategoryStats {
  category: string
  count: number
  percentage: number
}

// API Response Types
export interface ApiResponse<T> {
  data: T
  message?: string
  success: boolean
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  limit: number
  totalPages: number
}

// Error Types
export interface ApiError {
  message: string
  code?: string
  details?: Record<string, any>
}
