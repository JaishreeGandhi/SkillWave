import { useState, useCallback } from 'react'
import { jobService } from '@/services/jobs'
import { Job, PaginatedResponse } from '@/types'
import toast from 'react-hot-toast'

export function useJobs() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [pagination, setPagination] = useState({ page: 1, limit: 20, total: 0 })

  const fetchJobs = useCallback(async (page = 1) => {
    try {
      setLoading(true)
      setError(null)
      const response = await jobService.getJobs(page, pagination.limit)
      setJobs(response.data)
      setPagination({
        page: response.page,
        limit: response.limit,
        total: response.total,
      })
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to fetch jobs'
      setError(message)
      toast.error(message)
    } finally {
      setLoading(false)
    }
  }, [pagination.limit])

  const searchJobs = useCallback(async (query?: string, skills?: string[], platforms?: string[], page = 1) => {
    try {
      setLoading(true)
      setError(null)
      const response = await jobService.searchJobs(query, skills, platforms, page, pagination.limit)
      setJobs(response.data)
      setPagination({
        page: response.page,
        limit: response.limit,
        total: response.total,
      })
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Search failed'
      setError(message)
      toast.error(message)
    } finally {
      setLoading(false)
    }
  }, [pagination.limit])

  return {
    jobs,
    loading,
    error,
    pagination,
    fetchJobs,
    searchJobs,
  }
}
