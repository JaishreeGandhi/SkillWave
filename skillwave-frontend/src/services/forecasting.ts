import api from './api'
import { ForecastingResult } from '@/types'

export const forecastingService = {
  getForecasting: async (): Promise<ForecastingResult> => {
    const { data } = await api.get('/analytics/forecasting')
    return data
  },
}
