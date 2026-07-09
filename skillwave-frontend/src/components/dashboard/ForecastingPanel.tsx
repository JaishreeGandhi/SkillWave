import { useEffect, useMemo, useState } from 'react'
import { AlertTriangle, ArrowDown, ArrowUp, BarChart3, Loader2, TrendingUp } from 'lucide-react'
import { motion } from 'framer-motion'
import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { forecastingService } from '@/services/forecasting'
import { ForecastingResult } from '@/types'

interface ForecastingPanelProps {
  compact?: boolean
}

export default function ForecastingPanel({ compact = false }: ForecastingPanelProps) {
  const [forecasting, setForecasting] = useState<ForecastingResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedSkill, setSelectedSkill] = useState('')

  useEffect(() => {
    let mounted = true

    const loadForecasting = async () => {
      try {
        setLoading(true)
        setError('')
        const result = await forecastingService.getForecasting()
        if (!mounted) return

        setForecasting(result)
        const firstSkill = result.top_skills?.[0]?.skill ?? ''
        setSelectedSkill(firstSkill)
      } catch (err: any) {
        if (!mounted) return
        setError(err?.response?.data?.message ?? 'Unable to load forecasting insights.')
      } finally {
        if (mounted) {
          setLoading(false)
        }
      }
    }

    loadForecasting()

    return () => {
      mounted = false
    }
  }, [])

  const selectedSeries = useMemo(() => {
    if (!forecasting || !selectedSkill) return []
    return forecasting.monthly_series?.[selectedSkill] ?? []
  }, [forecasting, selectedSkill])

  const chartData = selectedSeries.map((point) => ({
    month: point.month,
    count: point.count,
  }))

  if (loading) {
    return (
      <div className={`rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-6 shadow-sm ${compact ? 'mt-6' : ''}`}>
        <div className="flex items-center justify-center py-10 text-gray-500 dark:text-gray-400">
          <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Loading forecasting insights...
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className={`rounded-2xl border border-red-200 dark:border-red-900/50 bg-red-50 dark:bg-red-950/40 p-6 shadow-sm ${compact ? 'mt-6' : ''}`}>
        <div className="flex items-center gap-2 text-red-700 dark:text-red-300">
          <AlertTriangle className="h-5 w-5" />
          <p className="font-medium">{error}</p>
        </div>
      </div>
    )
  }

  if (!forecasting) {
    return null
  }

  const risingSkills = forecasting.rising_skills ?? []
  const decliningSkills = forecasting.declining_skills ?? []
  const topSkills = forecasting.top_skills ?? []

  const summaryCards = [
    {
      label: 'Rising skills',
      value: risingSkills.length,
      tone: 'from-emerald-500 to-teal-500',
      icon: ArrowUp,
    },
    {
      label: 'Declining skills',
      value: decliningSkills.length,
      tone: 'from-amber-500 to-orange-500',
      icon: ArrowDown,
    },
    {
      label: 'Tracked signals',
      value: topSkills.length,
      tone: 'from-primary-500 to-accent-500',
      icon: TrendingUp,
    },
  ]

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className={compact ? 'mt-6' : 'section pt-0'}
    >
      <div className={compact ? '' : 'container'}>
        <div className="rounded-3xl border border-gray-200 dark:border-gray-700 bg-gradient-to-br from-white via-white to-indigo-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 md:p-8 shadow-sm">
          <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between mb-6">
            <div>
              <div className="inline-flex items-center gap-2 rounded-full bg-indigo-100 dark:bg-indigo-900/30 px-3 py-1 text-xs font-semibold text-indigo-700 dark:text-indigo-300 mb-3">
                <BarChart3 className="h-3.5 w-3.5" /> Forecasting & Trends
              </div>
              <h2 className="text-2xl font-bold text-dark-900 dark:text-white">
                Forecasting pipeline
              </h2>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                Synthetic trend analysis from the core pipeline, exposed inside the dashboard.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full md:w-auto">
              {summaryCards.map((card) => {
                const Icon = card.icon
                return (
                  <div key={card.label} className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/80 dark:bg-gray-900/60 px-4 py-3 shadow-sm min-w-[150px]">
                    <div className="flex items-center justify-between mb-2">
                      <Icon className={`h-4 w-4 text-white rounded-md p-0.5 bg-gradient-to-r ${card.tone}`} />
                      <span className="text-2xl font-bold text-dark-900 dark:text-white">{card.value}</span>
                    </div>
                    <p className="text-xs font-medium text-gray-600 dark:text-gray-400">{card.label}</p>
                  </div>
                )
              })}
            </div>
          </div>

          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="xl:col-span-2 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-dark-900 dark:text-white">Monthly trend projection</h3>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Select a skill to inspect how its market demand changes over time.</p>
                </div>
                <select
                  value={selectedSkill}
                  onChange={(event) => setSelectedSkill(event.target.value)}
                  className="rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-4 py-2.5 text-sm text-dark-900 dark:text-white shadow-sm focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none"
                >
                  {topSkills.map((skill) => (
                    <option key={skill.skill} value={skill.skill}>
                      {skill.skill}
                    </option>
                  ))}
                </select>
              </div>

              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={chartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <defs>
                      <linearGradient id="forecastGrowth" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#4F46E5" stopOpacity={0.8} />
                        <stop offset="95%" stopColor="#4F46E5" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="month" stroke="#9CA3AF" />
                    <YAxis stroke="#9CA3AF" />
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: 'var(--chart-bg, #fff)',
                        borderRadius: '10px',
                        border: '1px solid rgba(99,102,241,0.18)',
                        boxShadow: '0 12px 24px -16px rgb(0 0 0 / 0.3)',
                      }}
                      itemStyle={{ color: 'var(--chart-text, #374151)' }}
                    />
                    <Area type="monotone" dataKey="count" stroke="#4F46E5" fillOpacity={1} fill="url(#forecastGrowth)" name={selectedSkill} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3">Top forecast signals</h3>
              <div className="space-y-3 max-h-[22rem] overflow-auto pr-1">
                {topSkills.map((skill) => {
                  const series = forecasting.monthly_series?.[skill.skill] ?? []
                  const delta = series.length >= 2 ? series[series.length - 1].count - series[0].count : 0
                  const positive = delta >= 0

                  return (
                    <button
                      key={skill.skill}
                      type="button"
                      onClick={() => setSelectedSkill(skill.skill)}
                      className={`w-full text-left rounded-xl border p-4 transition ${selectedSkill === skill.skill ? 'border-primary-400 bg-primary-50/70 dark:bg-primary-900/20' : 'border-gray-200 dark:border-gray-700 bg-gray-50/70 dark:bg-gray-800 hover:border-primary-300'}`}
                    >
                      <div className="flex items-start justify-between gap-3 mb-1">
                        <div>
                          <p className="font-semibold text-dark-900 dark:text-white">{skill.skill}</p>
                          <p className="text-xs text-gray-500 dark:text-gray-400">{skill.category}</p>
                        </div>
                        <span className={`text-xs font-semibold px-2 py-1 rounded-full ${positive ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300' : 'bg-rose-100 text-rose-700 dark:bg-rose-900/40 dark:text-rose-300'}`}>
                          {positive ? 'Rising' : 'Declining'} {delta >= 0 ? `+${delta}` : delta}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 dark:text-gray-400">Projected demand count: {skill.count}</p>
                    </button>
                  )
                })}
              </div>
            </div>
          </div>

          <div className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <ArrowUp className="h-4 w-4 text-emerald-500" /> Rising skills
              </h3>
              <div className="flex flex-wrap gap-2">
                {risingSkills.length > 0 ? risingSkills.map((skill) => (
                  <span key={skill.skill} className="rounded-full bg-gradient-to-r from-emerald-100 to-teal-50 dark:from-emerald-900/40 dark:to-teal-900/20 px-3 py-1.5 text-sm font-medium text-emerald-700 dark:text-emerald-200">
                    {skill.skill}
                  </span>
                )) : <p className="text-sm text-gray-500 dark:text-gray-400">No rising signals detected.</p>}
              </div>
            </div>

            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <ArrowDown className="h-4 w-4 text-amber-500" /> Declining skills
              </h3>
              <div className="flex flex-wrap gap-2">
                {decliningSkills.length > 0 ? decliningSkills.map((skill) => (
                  <span key={skill.skill} className="rounded-full bg-gradient-to-r from-amber-100 to-orange-50 dark:from-amber-900/40 dark:to-orange-900/20 px-3 py-1.5 text-sm font-medium text-amber-700 dark:text-amber-200">
                    {skill.skill}
                  </span>
                )) : <p className="text-sm text-gray-500 dark:text-gray-400">No declining signals detected.</p>}
              </div>
            </div>
          </div>
        </div>
      </div>
    </motion.section>
  )
}
