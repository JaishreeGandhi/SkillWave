// API Configuration
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api'
export const API_TIMEOUT = 30000

// Color Palette
export const COLORS = {
  primary: '#2563EB',
  accent: '#FF5A5F',
  success: '#10B981',
  dark: '#1F2937',
  light: '#F9FAFB',
  border: '#E5E7EB',
} as const

// Navigation
export const NAV_LINKS = [
  { label: 'Features', href: '#features' },
  { label: 'How It Works', href: '#how-it-works' },
  { label: 'Insights', href: '#insights' },
  { label: 'About', href: '#about' },
] as const

// Skills Categories
export const SKILL_CATEGORIES = [
  'Programming Languages',
  'Web Frameworks & Libraries',
  'Databases',
  'Cloud & DevOps',
  'Data Science & ML',
  'Mobile Development',
  'Testing & QA',
  'Security',
] as const

// Job Sources
export const JOB_SOURCES = ['LinkedIn', 'Indeed', 'GitHub'] as const

// Pagination
export const DEFAULT_PAGE_SIZE = 20
export const MAX_PAGE_SIZE = 100

// Token Storage Keys
export const AUTH_TOKEN_KEY = 'skillwave_token'
export const USER_KEY = 'skillwave_user'
export const REFRESH_TOKEN_KEY = 'skillwave_refresh_token'

// Animations
export const ANIMATION_DURATION = {
  fast: 0.3,
  normal: 0.5,
  slow: 0.8,
} as const
