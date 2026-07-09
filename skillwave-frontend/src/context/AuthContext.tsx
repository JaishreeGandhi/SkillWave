import { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { User, AuthResponse } from '@/types'
import { AUTH_TOKEN_KEY, USER_KEY } from '@/utils/constants'

interface AuthContextType {
  user: User | null
  token: string | null
  isLoading: boolean
  login: (email: string, password: string) => Promise<void>
  signup: (name: string, email: string, password: string) => Promise<void>
  logout: () => void
  addSkills: (skills: string[]) => void
  removeSkill: (skill: string) => void
  addCertificates: (certificates: string[]) => void
  removeCertificate: (certificate: string) => void
  addCourses: (courses: string[]) => void
  removeCourse: (course: string) => void
  isAuthenticated: boolean
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const normalizeUser = (profile: User): User => ({
    ...profile,
    skills: profile.skills ?? [],
    certificates: profile.certificates ?? [],
    courses: profile.courses ?? [],
  })

  const persistUser = (profile: User | null) => {
    setUser(profile)

    if (profile) {
      localStorage.setItem(USER_KEY, JSON.stringify(profile))
    } else {
      localStorage.removeItem(USER_KEY)
    }
  }

  const updateUserList = (
    key: 'skills' | 'certificates' | 'courses',
    value: string,
    mode: 'add' | 'remove',
  ) => {
    const normalizedValue = value.trim()
    if (!normalizedValue) return

    setUser((currentUser) => {
      if (!currentUser) return currentUser

      const currentList = currentUser[key] ?? []
      const nextList =
        mode === 'add'
          ? Array.from(new Set([...currentList, normalizedValue]))
          : currentList.filter((entry) => entry.toLowerCase() !== normalizedValue.toLowerCase())

      const nextUser = normalizeUser({
        ...currentUser,
        [key]: nextList,
      })

      localStorage.setItem(USER_KEY, JSON.stringify(nextUser))
      return nextUser
    })
  }

  // Initialize auth from localStorage
  useEffect(() => {
    const storedToken = localStorage.getItem(AUTH_TOKEN_KEY)
    const storedUser = localStorage.getItem(USER_KEY)

    if (storedToken && storedUser) {
      setToken(storedToken)
      const parsedUser = normalizeUser(JSON.parse(storedUser))
      setUser(parsedUser)
      localStorage.setItem(USER_KEY, JSON.stringify(parsedUser))
    }
    setIsLoading(false)
  }, [])

  const login = async (email: string, password: string) => {
    try {
      setIsLoading(true)
      // TODO: Replace with actual API call
      const response: AuthResponse = {
        token: 'mock-token-' + Date.now(),
        user: {
          id: '1',
          email,
          name: email.split('@')[0],
          skills: [],
          certificates: [],
          courses: [],
        },
      }

      setToken(response.token)
      const normalizedUser = normalizeUser(response.user)
      persistUser(normalizedUser)
      localStorage.setItem(AUTH_TOKEN_KEY, response.token)
      localStorage.setItem(USER_KEY, JSON.stringify(normalizedUser))
    } finally {
      setIsLoading(false)
    }
  }

  const signup = async (name: string, email: string, password: string) => {
    try {
      setIsLoading(true)
      // TODO: Replace with actual API call
      const response: AuthResponse = {
        token: 'mock-token-' + Date.now(),
        user: {
          id: '1',
          email,
          name,
          skills: [],
          certificates: [],
          courses: [],
        },
      }

      setToken(response.token)
      const normalizedUser = normalizeUser(response.user)
      persistUser(normalizedUser)
      localStorage.setItem(AUTH_TOKEN_KEY, response.token)
      localStorage.setItem(USER_KEY, JSON.stringify(normalizedUser))
    } finally {
      setIsLoading(false)
    }
  }

  const logout = () => {
    setToken(null)
    persistUser(null)
    localStorage.removeItem(AUTH_TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  const addSkills = (skills: string[]) => {
    skills.forEach((skill) => updateUserList('skills', skill, 'add'))
  }

  const removeSkill = (skill: string) => updateUserList('skills', skill, 'remove')

  const addCertificates = (certificates: string[]) => {
    certificates.forEach((certificate) => updateUserList('certificates', certificate, 'add'))
  }

  const removeCertificate = (certificate: string) =>
    updateUserList('certificates', certificate, 'remove')

  const addCourses = (courses: string[]) => {
    courses.forEach((course) => updateUserList('courses', course, 'add'))
  }

  const removeCourse = (course: string) => updateUserList('courses', course, 'remove')

  const value: AuthContextType = {
    user,
    token,
    isLoading,
    login,
    signup,
    logout,
    addSkills,
    removeSkill,
    addCertificates,
    removeCertificate,
    addCourses,
    removeCourse,
    isAuthenticated: !!token && !!user,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
