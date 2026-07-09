import api from './api'
import { Job, JobsResponse, SkillAnalytics, PaginatedResponse } from '@/types'

export const jobService = {
  getJobs: async (page = 1, limit = 20): Promise<PaginatedResponse<Job>> => {
    const { data } = await api.get('/jobs', {
      params: { page, limit },
    })
    return data
  },

  searchJobs: async (
    query?: string,
    skills?: string[],
    platforms?: string[],
    page = 1,
    limit = 20
  ): Promise<PaginatedResponse<Job>> => {
    const { data } = await api.post('/jobs/search', {
      query,
      skills,
      platforms,
      page,
      limit,
    })
    return data
  },

  getJob: async (jobId: string): Promise<Job> => {
    const { data } = await api.get(`/jobs/${jobId}`)
    return data
  },

  getAnalytics: async (): Promise<SkillAnalytics> => {
    const { data } = await api.get('/analytics/skills')
    return data
  },

  getSkillGap: async (skills: string[], targetRole: string) => {
    const { data } = await api.post('/analytics/skill-gap', { skills, targetRole })
    return data
  },

  getTrendingSkills: async (limit = 10) => {
    const { data } = await api.get('/analytics/trending', {
      params: { limit },
    })
    return data
  },
}
