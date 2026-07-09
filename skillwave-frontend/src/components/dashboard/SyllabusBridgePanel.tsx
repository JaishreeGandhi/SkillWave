import { useMemo, useState, type ChangeEvent } from 'react'
import { AlertTriangle, BookOpen, CheckCircle2, GraduationCap, Loader2, Sparkles, Target, TrendingUp, Upload, FileText } from 'lucide-react'
import { motion } from 'framer-motion'
import Button from '../common/Button'
import { useAuth } from '@/context/AuthContext'
import { syllabusService } from '@/services/syllabus'
import { SyllabusAnalysisResult } from '@/types'

const MARKET_TRENDS = [
  'python',
  'sql',
  'machine learning',
  'data analysis',
  'statistics',
  'aws',
  'docker',
  'kubernetes',
  'react',
  'javascript',
  'communication',
  'problem solving',
  'data structures',
  'algorithms',
  'cloud computing',
]

const CURRICULUM_PRESETS = {
  school: [
    'mathematics',
    'basic computer skills',
    'communication',
    'problem solving',
    'logical reasoning',
    'science',
    'english',
  ],
  college: [
    'programming fundamentals',
    'data structures',
    'algorithms',
    'database management',
    'operating systems',
    'computer networks',
    'communication',
  ],
  custom: [],
}

function splitItems(value: string) {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

function normalize(item: string) {
  return item.trim().toLowerCase()
}

function includesMatch(source: string[], target: string) {
  const normalizedTarget = normalize(target)
  return source.some((item) => normalize(item).includes(normalizedTarget) || normalizedTarget.includes(normalize(item)))
}

export default function SyllabusBridgePanel() {
  const { user } = useAuth()
  const [mode, setMode] = useState<'school' | 'college' | 'custom'>('college')
  const [customSyllabus, setCustomSyllabus] = useState('')
  const [program, setProgram] = useState('BTech CSE AI')
  const [semester, setSemester] = useState('6')
  const [subjectNames, setSubjectNames] = useState('WIM, SE, MLT, HCI, BC, NMP')
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [analysisResult, setAnalysisResult] = useState<SyllabusAnalysisResult | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [analysisError, setAnalysisError] = useState('')

  const profileSkills = user?.skills ?? []
  const profileCertificates = user?.certificates ?? []
  const profileCourses = user?.courses ?? []
  const profileItems = [...profileSkills, ...profileCertificates, ...profileCourses]

  const handleFileSelection = (event: ChangeEvent<HTMLInputElement>) => {
    const nextFiles = Array.from(event.target.files ?? [])
    setSelectedFiles((currentFiles) => {
      const mergedFiles = [...currentFiles, ...nextFiles]
      const uniqueFiles = mergedFiles.filter(
        (file, index, array) =>
          array.findIndex(
            (item) =>
              item.name === file.name &&
              item.size === file.size &&
              item.lastModified === file.lastModified,
          ) === index,
      )

      return uniqueFiles
    })

    event.target.value = ''
  }

  const handleAnalyzeUploads = async () => {
    if (selectedFiles.length === 0) {
      setAnalysisError('Please choose one or more syllabus PDF files.')
      return
    }

    try {
      setIsAnalyzing(true)
      setAnalysisError('')
      const result = await syllabusService.analyze({
        program,
        semester,
        subjects: subjectNames,
        profileItems,
        files: selectedFiles,
      })
      setAnalysisResult(result)
    } catch (error: any) {
      setAnalysisError(error?.response?.data?.message ?? 'Unable to analyze the uploaded syllabus PDFs.')
    } finally {
      setIsAnalyzing(false)
    }
  }

  const syllabusItems = useMemo(() => {
    if (mode === 'custom') {
      const items = splitItems(customSyllabus)
      return items.length > 0 ? items : CURRICULUM_PRESETS.college
    }

    return CURRICULUM_PRESETS[mode]
  }, [mode, customSyllabus])

  const matchedCurriculumTopics = syllabusItems.filter((topic) => includesMatch(MARKET_TRENDS, topic))
  const marketCoveredByProfile = MARKET_TRENDS.filter((topic) => includesMatch(profileItems, topic))
  const bridgeGaps = MARKET_TRENDS.filter(
    (topic) => !includesMatch(profileItems, topic) && !includesMatch(syllabusItems, topic),
  )

  const bridgeScore = Math.round((marketCoveredByProfile.length / MARKET_TRENDS.length) * 100)
  const syllabusAlignment = Math.round((matchedCurriculumTopics.length / syllabusItems.length) * 100)

  const suggestedFocus = bridgeGaps.slice(0, 5)

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="section pt-0"
    >
      <div className="container">
        <div className="rounded-3xl border border-gray-200 dark:border-gray-700 bg-gradient-to-br from-white via-white to-indigo-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 md:p-8 shadow-sm">
          <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between mb-6">
            <div>
              <div className="inline-flex items-center gap-2 rounded-full bg-indigo-100 dark:bg-indigo-900/30 px-3 py-1 text-xs font-semibold text-indigo-700 dark:text-indigo-300 mb-3">
                <Sparkles className="h-3.5 w-3.5" /> Syllabus Bridge
              </div>
              <h2 className="text-2xl font-bold text-dark-900 dark:text-white">
                Bridge syllabus PDFs with latest market trends
              </h2>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                Upload subject syllabi, compare them against the market, and see what is missing for your semester.
              </p>
            </div>

            <div className="flex gap-2 flex-wrap">
              {(['school', 'college', 'custom'] as const).map((item) => (
                <button
                  key={item}
                  onClick={() => setMode(item)}
                  className={`px-4 py-2 rounded-full text-sm font-medium transition ${
                    mode === item
                      ? 'bg-gradient-to-r from-primary-500 to-accent-500 text-white shadow-md shadow-primary-500/20'
                      : 'bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 border border-gray-200 dark:border-gray-700 hover:border-primary-400'
                  }`}
                >
                  {item === 'school' ? 'School' : item === 'college' ? 'College' : 'Custom'}
                </button>
              ))}
            </div>
          </div>

          <div className="mb-6 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-4">
              <Upload className="h-4 w-4 text-primary-500" />
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white">Upload syllabus PDFs</h3>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-4">
              <input
                value={program}
                onChange={(event) => setProgram(event.target.value)}
                placeholder="Program e.g. BTech CSE AI"
                className="rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-4 py-3 text-sm text-dark-900 dark:text-white shadow-sm focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none"
              />
              <input
                value={semester}
                onChange={(event) => setSemester(event.target.value)}
                placeholder="Semester e.g. 6"
                className="rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-4 py-3 text-sm text-dark-900 dark:text-white shadow-sm focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none"
              />
              <input
                value={subjectNames}
                onChange={(event) => setSubjectNames(event.target.value)}
                placeholder="Subjects e.g. WIM, SE, MLT, HCI, BC, NMP"
                className="rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-4 py-3 text-sm text-dark-900 dark:text-white shadow-sm focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none"
              />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-[1fr_auto] gap-4 items-start">
              <div>
                <input
                  type="file"
                  accept="application/pdf"
                  multiple
                  onChange={handleFileSelection}
                  className="block w-full rounded-xl border border-dashed border-primary-300 dark:border-primary-700 bg-primary-50/50 dark:bg-gray-800 px-4 py-3 text-sm text-gray-700 dark:text-gray-300 file:mr-4 file:rounded-lg file:border-0 file:bg-primary-500 file:px-4 file:py-2 file:text-white file:font-medium hover:file:bg-primary-600"
                />
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                  Upload 1 or more PDF syllabi. If the PDF is scanned, the extractor may need OCR later.
                </p>
              </div>
              <Button onClick={handleAnalyzeUploads} className="min-w-[200px]" loading={isAnalyzing}>
                {isAnalyzing ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <FileText className="mr-2 h-4 w-4" />}
                Analyze PDFs
              </Button>
            </div>

            {selectedFiles.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {selectedFiles.map((file) => (
                  <span key={file.name} className="inline-flex items-center gap-2 rounded-full bg-slate-100 dark:bg-slate-800 px-3 py-1.5 text-sm text-slate-700 dark:text-slate-200">
                    {file.name}
                  </span>
                ))}
              </div>
            )}

            {analysisError && (
              <div className="mt-4 rounded-xl border border-red-200 dark:border-red-900/50 bg-red-50 dark:bg-red-950/40 px-4 py-3 text-sm text-red-700 dark:text-red-300">
                {analysisError}
              </div>
            )}
          </div>

          {analysisResult && (
            <div className="mb-6 grid grid-cols-1 lg:grid-cols-3 gap-4">
              <div className="rounded-2xl border border-primary-100 dark:border-gray-700 bg-gradient-to-br from-primary-50 via-white to-accent-50/50 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
                <p className="text-sm font-semibold text-primary-600 dark:text-primary-300 mb-1">Coverage</p>
                <p className="text-3xl font-bold text-dark-900 dark:text-white">{analysisResult.syllabus_coverage_percentage}%</p>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">How much of the current market is covered by your syllabi and profile.</p>
              </div>
              <div className="rounded-2xl border border-amber-100 dark:border-gray-700 bg-gradient-to-br from-amber-50 via-white to-orange-50/50 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
                <p className="text-sm font-semibold text-amber-600 dark:text-amber-300 mb-1">Gap score</p>
                <p className="text-3xl font-bold text-dark-900 dark:text-white">{analysisResult.gap_score}%</p>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">Lower is better; this is what the syllabus still misses.</p>
              </div>
              <div className="rounded-2xl border border-emerald-100 dark:border-gray-700 bg-gradient-to-br from-emerald-50 via-white to-teal-50/50 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
                <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300 mb-1">Files analyzed</p>
                <p className="text-3xl font-bold text-dark-900 dark:text-white">{analysisResult.uploaded_files}</p>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">Uploaded syllabus PDFs in the current session.</p>
              </div>
            </div>
          )}

          {analysisResult && (
            <div className="mb-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
                <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" /> Covered topics
                </h3>
                <div className="flex flex-wrap gap-2">
                  {analysisResult.matched_market_topics.length > 0 ? analysisResult.matched_market_topics.map((topic) => (
                    <span key={topic} className="rounded-full bg-gradient-to-r from-emerald-100 to-emerald-50 dark:from-emerald-900/40 dark:to-emerald-900/20 px-3 py-1.5 text-sm font-medium text-emerald-700 dark:text-emerald-200">
                      {topic}
                    </span>
                  )) : <p className="text-sm text-gray-500 dark:text-gray-400">No market topics matched yet.</p>}
                </div>
              </div>

              <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
                <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4 text-amber-500" /> Missing market topics
                </h3>
                <div className="flex flex-wrap gap-2">
                  {analysisResult.missing_market_topics.length > 0 ? analysisResult.missing_market_topics.map((topic) => (
                    <span key={topic} className="rounded-full bg-gradient-to-r from-amber-100 to-orange-50 dark:from-amber-900/40 dark:to-orange-900/20 px-3 py-1.5 text-sm font-medium text-amber-700 dark:text-amber-200">
                      {topic}
                    </span>
                  )) : <p className="text-sm text-gray-500 dark:text-gray-400">Your syllabus and profile cover the current market pool well.</p>}
                </div>
              </div>
            </div>
          )}

          {analysisResult && analysisResult.subject_results.length > 0 && (
            <div className="mb-6 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-4 flex items-center gap-2">
                <FileText className="h-4 w-4 text-primary-500" /> Subject breakdown
              </h3>
              <div className="space-y-4">
                {analysisResult.subject_results.map((subject) => (
                  <div key={`${subject.file_name}-${subject.subject_name ?? 'subject'}`} className="rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50/70 dark:bg-gray-800 p-4">
                    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-2 mb-3">
                      <div>
                        <p className="font-semibold text-dark-900 dark:text-white">{subject.subject_name ?? subject.file_name}</p>
                        <p className="text-xs text-gray-500 dark:text-gray-400">{subject.file_name} • {subject.page_count} pages</p>
                      </div>
                      {subject.note && <p className="text-xs text-amber-600 dark:text-amber-300">{subject.note}</p>}
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {subject.detected_topics.length > 0 ? subject.detected_topics.map((topic) => (
                        <span key={topic} className="rounded-full bg-white dark:bg-gray-900 px-3 py-1 text-xs font-medium text-gray-700 dark:text-gray-300 border border-gray-200 dark:border-gray-700">
                          {topic}
                        </span>
                      )) : <p className="text-sm text-gray-500 dark:text-gray-400">No topics detected in this PDF yet.</p>}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analysisResult && analysisResult.recommended_focus.length > 0 && (
            <div className="mb-6 rounded-2xl border border-gray-200 dark:border-gray-700 bg-gradient-to-br from-white via-white to-primary-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <TrendingUp className="h-4 w-4 text-accent-500" /> Recommended bridge focus
              </h3>
              <div className="flex flex-wrap gap-2">
                {analysisResult.recommended_focus.map((topic) => (
                  <span key={topic} className="rounded-full bg-gradient-to-r from-primary-100 to-accent-100 dark:from-primary-900/40 dark:to-accent-900/40 px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-200">
                    {topic}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <GraduationCap className="h-4 w-4 text-primary-500" /> Current syllabus
              </h3>
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                {mode === 'custom'
                  ? 'Paste the topics from your school/college syllabus, separated by commas.'
                  : 'Using a built-in syllabus preset for a quick gap analysis.'}
              </p>

              {mode === 'custom' ? (
                <textarea
                  value={customSyllabus}
                  onChange={(event) => setCustomSyllabus(event.target.value)}
                  placeholder="e.g. mathematics, physics, programming fundamentals, data structures"
                  className="min-h-32 w-full rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-4 py-3 text-sm text-dark-900 dark:text-white shadow-sm focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none"
                />
              ) : (
                <div className="flex flex-wrap gap-2">
                  {syllabusItems.map((topic) => (
                    <span
                      key={topic}
                      className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-primary-100 to-indigo-100 dark:from-primary-900/40 dark:to-indigo-900/40 px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-200"
                    >
                      {topic}
                    </span>
                  ))}
                </div>
              )}
            </div>

            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <Target className="h-4 w-4 text-emerald-500" /> Match summary
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-4">
                <div className="rounded-xl bg-primary-50/80 dark:bg-primary-900/20 p-4">
                  <p className="text-xs font-semibold text-primary-600 dark:text-primary-300">Syllabus alignment</p>
                  <p className="text-2xl font-bold text-dark-900 dark:text-white">{syllabusAlignment}%</p>
                </div>
                <div className="rounded-xl bg-emerald-50/80 dark:bg-emerald-900/20 p-4">
                  <p className="text-xs font-semibold text-emerald-600 dark:text-emerald-300">Profile coverage</p>
                  <p className="text-2xl font-bold text-dark-900 dark:text-white">{bridgeScore}%</p>
                </div>
                <div className="rounded-xl bg-amber-50/80 dark:bg-amber-900/20 p-4">
                  <p className="text-xs font-semibold text-amber-600 dark:text-amber-300">User items tracked</p>
                  <p className="text-2xl font-bold text-dark-900 dark:text-white">{profileItems.length}</p>
                </div>
              </div>

              <div className="flex flex-col gap-3">
                <div className="flex items-start gap-3 rounded-xl bg-gray-50 dark:bg-gray-800 p-4">
                  <CheckCircle2 className="mt-0.5 h-5 w-5 text-emerald-500" />
                  <div>
                    <p className="font-semibold text-dark-900 dark:text-white">What already matches</p>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {marketCoveredByProfile.length > 0
                        ? marketCoveredByProfile.join(', ')
                        : 'Add more skills or courses to improve your market match.'}
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3 rounded-xl bg-gray-50 dark:bg-gray-800 p-4">
                  <AlertTriangle className="mt-0.5 h-5 w-5 text-amber-500" />
                  <div>
                    <p className="font-semibold text-dark-900 dark:text-white">What to bridge next</p>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {suggestedFocus.length > 0 ? suggestedFocus.join(', ') : 'Your profile already covers the biggest market topics.'}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-indigo-500" /> Market trend skills
              </h3>
              <div className="flex flex-wrap gap-2">
                {MARKET_TRENDS.map((trend) => {
                  const covered = includesMatch(profileItems, trend)
                  return (
                    <span
                      key={trend}
                      className={`inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm font-medium ${
                        covered
                          ? 'bg-gradient-to-r from-emerald-100 to-emerald-50 dark:from-emerald-900/40 dark:to-emerald-900/20 text-emerald-700 dark:text-emerald-200'
                          : 'bg-gradient-to-r from-gray-100 to-slate-100 dark:from-gray-800 dark:to-gray-700 text-gray-700 dark:text-gray-300'
                      }`}
                    >
                      {covered ? <CheckCircle2 className="h-3.5 w-3.5" /> : <TrendingUp className="h-3.5 w-3.5" />}
                      {trend}
                    </span>
                  )
                })}
              </div>
            </div>

            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-gradient-to-br from-white via-white to-primary-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <TrendingUp className="h-4 w-4 text-accent-500" /> Bridge recommendations
              </h3>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                {suggestedFocus.length > 0 ? (
                  suggestedFocus.map((item) => (
                    <li key={item} className="rounded-xl bg-white/80 dark:bg-gray-900 p-3 border border-gray-200 dark:border-gray-700">
                      Add or strengthen <span className="font-semibold text-dark-900 dark:text-white">{item}</span> in syllabus and project work.
                    </li>
                  ))
                ) : (
                  <li className="rounded-xl bg-white/80 dark:bg-gray-900 p-3 border border-gray-200 dark:border-gray-700">
                    You already cover most trending topics. Use the syllabus field above to check a different curriculum.
                  </li>
                )}
              </ul>
              <div className="mt-4 text-xs text-gray-500 dark:text-gray-400">
                This bridge score updates from the skills, certificates, and courses you add in your learning profile.
              </div>
            </div>
          </div>
        </div>
      </div>
    </motion.section>
  )
}
