import { useMemo, useState } from 'react'
import { Award, BookOpen, Plus, Sparkles, Tag, X } from 'lucide-react'
import Button from '../common/Button'
import { useAuth } from '@/context/AuthContext'
import { motion } from 'framer-motion'

function splitValues(value: string) {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

function ItemList({
  items,
  onRemove,
  emptyText,
}: {
  items: string[]
  onRemove: (item: string) => void
  emptyText: string
}) {
  if (items.length === 0) {
    return <p className="text-sm text-gray-500 dark:text-gray-400">{emptyText}</p>
  }

  return (
    <div className="flex flex-wrap gap-2">
      {items.map((item) => (
        <span
          key={item}
          className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-primary-100 to-accent-100 dark:from-primary-900/40 dark:to-accent-900/40 px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-200"
        >
          {item}
          <button
            type="button"
            onClick={() => onRemove(item)}
            className="rounded-full p-0.5 hover:bg-white/80 dark:hover:bg-gray-700 transition"
            aria-label={`Remove ${item}`}
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </span>
      ))}
    </div>
  )
}

function EntryField({
  value,
  onChange,
  onAdd,
  placeholder,
  buttonLabel,
}: {
  value: string
  onChange: (value: string) => void
  onAdd: () => void
  placeholder: string
  buttonLabel: string
}) {
  return (
    <div className="flex gap-2">
      <input
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="w-full rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-4 py-3 text-sm text-dark-900 dark:text-white shadow-sm focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none"
      />
      <Button onClick={onAdd} className="shrink-0">
        <Plus className="mr-1 h-4 w-4" /> {buttonLabel}
      </Button>
    </div>
  )
}

export default function LearningProfilePanel() {
  const { user, addSkills, removeSkill, addCertificates, removeCertificate, addCourses, removeCourse } = useAuth()
  const [skillValue, setSkillValue] = useState('')
  const [certificateValue, setCertificateValue] = useState('')
  const [courseValue, setCourseValue] = useState('')

  const skills = user?.skills ?? []
  const certificates = user?.certificates ?? []
  const courses = user?.courses ?? []

  const summaryCards = useMemo(
    () => [
      { label: 'Skills added', value: skills.length, icon: Tag, tone: 'from-primary-500 to-accent-500' },
      { label: 'Certificates', value: certificates.length, icon: Award, tone: 'from-amber-500 to-orange-500' },
      { label: 'Courses completed', value: courses.length, icon: BookOpen, tone: 'from-emerald-500 to-teal-500' },
    ],
    [skills.length, certificates.length, courses.length],
  )

  const handleAddSkills = () => {
    const values = splitValues(skillValue)
    if (values.length === 0) return
    addSkills(values)
    setSkillValue('')
  }

  const handleAddCertificates = () => {
    const values = splitValues(certificateValue)
    if (values.length === 0) return
    addCertificates(values)
    setCertificateValue('')
  }

  const handleAddCourses = () => {
    const values = splitValues(courseValue)
    if (values.length === 0) return
    addCourses(values)
    setCourseValue('')
  }

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="section pt-0"
    >
      <div className="container">
        <div className="rounded-3xl border border-gray-200 dark:border-gray-700 bg-gradient-to-br from-white via-white to-primary-50/40 dark:from-gray-800 dark:via-gray-800 dark:to-gray-900 p-6 md:p-8 shadow-sm">
          <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between mb-6">
            <div>
              <div className="inline-flex items-center gap-2 rounded-full bg-primary-100 dark:bg-primary-900/30 px-3 py-1 text-xs font-semibold text-primary-700 dark:text-primary-300 mb-3">
                <Sparkles className="h-3.5 w-3.5" /> Learning Profile
              </div>
              <h2 className="text-2xl font-bold text-dark-900 dark:text-white">Add your skills, certificates, and courses</h2>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                These items are used to power your overview and future learning recommendations.
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full md:w-auto">
              {summaryCards.map((card) => {
                const Icon = card.icon
                return (
                  <div key={card.label} className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/80 dark:bg-gray-900/60 px-4 py-3 shadow-sm min-w-[160px]">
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

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <Tag className="h-4 w-4 text-primary-500" /> Skills
              </h3>
              <EntryField
                value={skillValue}
                onChange={setSkillValue}
                onAdd={handleAddSkills}
                placeholder="Add skills, comma separated"
                buttonLabel="Add"
              />
              <div className="mt-4">
                <ItemList
                  items={skills}
                  onRemove={removeSkill}
                  emptyText="No skills added yet."
                />
              </div>
            </div>

            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <Award className="h-4 w-4 text-amber-500" /> Certificates
              </h3>
              <EntryField
                value={certificateValue}
                onChange={setCertificateValue}
                onAdd={handleAddCertificates}
                placeholder="Add certificates or badges"
                buttonLabel="Add"
              />
              <div className="mt-4">
                <ItemList
                  items={certificates}
                  onRemove={removeCertificate}
                  emptyText="No certificates added yet."
                />
              </div>
            </div>

            <div className="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white/90 dark:bg-gray-900/70 p-5 shadow-sm">
              <h3 className="text-lg font-semibold text-dark-900 dark:text-white mb-3 flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-emerald-500" /> Courses
              </h3>
              <EntryField
                value={courseValue}
                onChange={setCourseValue}
                onAdd={handleAddCourses}
                placeholder="Add completed courses"
                buttonLabel="Add"
              />
              <div className="mt-4">
                <ItemList
                  items={courses}
                  onRemove={removeCourse}
                  emptyText="No courses added yet."
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </motion.section>
  )
}
