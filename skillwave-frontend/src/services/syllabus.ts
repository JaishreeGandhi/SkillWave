import api from './api'
import { SyllabusAnalysisResult } from '@/types'

export const syllabusService = {
  analyze: async ({
    program,
    semester,
    subjects,
    profileItems,
    files,
  }: {
    program: string
    semester: string
    subjects: string
    profileItems: string[]
    files: File[]
  }): Promise<SyllabusAnalysisResult> => {
    const formData = new FormData()
    formData.append('program', program)
    formData.append('semester', semester)
    formData.append('subjects', subjects)
    formData.append('profile_items', JSON.stringify(profileItems))

    files.forEach((file) => {
      formData.append('files', file)
    })

    const { data } = await api.post('/analytics/syllabus/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })

    return data
  },
}
