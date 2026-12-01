import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import DashboardLayout from '../../components/layout/DashboardLayout'
import StatCard from '../../components/ui/StatCard'
import api from '../../api/axios'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, RadarChart, Radar, PolarGrid,
  PolarAngleAxis, PolarRadiusAxis
} from 'recharts'

// Mock progress data — will be replaced when progress tracking is built
const cefrProgressData = [
  { month: 'Jan', score: 40 },
  { month: 'Feb', score: 45 },
  { month: 'Mar', score: 52 },
  { month: 'Apr', score: 58 },
  { month: 'May', score: 65 },
  { month: 'Jun', score: 72 },
  { month: 'Jul', score: 80 },
]

const skillData = [
  { skill: 'Reading', score: 75 },
  { skill: 'Writing', score: 60 },
  { skill: 'Listening', score: 80 },
  { skill: 'Speaking', score: 55 },
  { skill: 'Grammar', score: 70 },
  { skill: 'Vocabulary', score: 65 },
]

export default function StudentDashboard() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [profile, setProfile] = useState(null)
  const [enrollments, setEnrollments] = useState([])
  const [bookings, setBookings] = useState([])
  const [recommended, setRecommended] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/students/profile/').catch(() => null),
      api.get('/courses/enrollments/my/').catch(() => null),
      api.get('/scheduling/bookings/').catch(() => null),
    ]).then(([profileRes, enrollRes, bookingRes]) => {
      const profile = profileRes?.data || null
      const enrollments = enrollRes?.data || []
      const bookings = bookingRes?.data || []

      setProfile(profile)
      setEnrollments(enrollments)
      setBookings(bookings.filter(b => b.status === 'confirmed'))

      // Fetch recommended courses based on CEFR level
      const level = profile?.cefr_level || 'A1'
      api.get(`/courses/?cefr_level=${level}`)
        .then(res => setRecommended(res.data.slice(0, 3)))
        .catch(() => setRecommended([]))

    }).finally(() => setLoading(false))
  }, [])

  const upcomingClasses = bookings.slice(0, 3)
  const activeEnrollments = enrollments.filter(e => e.status === 'active')
  const completedEnrollments = enrollments.filter(e => e.status === 'completed')

  return (
    <DashboardLayout>
      <div className="space-y-6">

        {/* Profile incomplete banner */}
        {!loading && !profile && (
          <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold text-amber-800">Complete your profile</p>
              <p className="text-xs text-amber-600 mt-0.5">
                Tell us your German level to get personalized recommendations
              </p>
            </div>
            <Link
              to="/student/profile"
              className="px-4 py-2 bg-amber-800 text-white rounded-xl text-xs font-semibold hover:bg-amber-900 transition-all shrink-0"
            >
              Complete now
            </Link>
          </div>
        )}

        {/* Stat cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard
            label="Current CEFR"
            value={profile?.cefr_level || '—'}
            subtitle={profile ? 'Your current level' : 'Set in profile'}
            icon={
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/>
                <polyline points="16 7 22 7 22 13"/>
              </svg>
            }
          />
          <StatCard
            label="Enrolled Courses"
            value={activeEnrollments.length}
            subtitle={`${completedEnrollments.length} completed`}
            badge={activeEnrollments.length > 0 ? `${activeEnrollments.length} active` : null}
            icon={
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
              </svg>
            }
          />
          <StatCard
            label="Upcoming Classes"
            value={upcomingClasses.length}
            subtitle="Confirmed bookings"
            icon={
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="4" width="18" height="18" rx="2"/>
                <line x1="16" y1="2" x2="16" y2="6"/>
                <line x1="8" y1="2" x2="8" y2="6"/>
                <line x1="3" y1="10" x2="21" y2="10"/>
              </svg>
            }
          />
          <StatCard
            label="Mock Exam Avg."
            value="— / 100"
            subtitle="Take your first exam"
            icon={
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M9 11l3 3L22 4"/>
                <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
              </svg>
            }
          />
        </div>

        {/* Charts row */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">

          {/* CEFR progression */}
          <div className="md:col-span-2 bg-white border border-[var(--border-color)] rounded-2xl p-6">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="font-semibold text-[var(--charcoal)]">CEFR Progression</h2>
                <p className="text-xs text-[var(--warm-gray)] mt-0.5">
                  Composite score across all skills
                </p>
              </div>
              <span className="text-xs font-semibold bg-[var(--charcoal)] text-white px-3 py-1.5 rounded-lg">
                Last 7 months
              </span>
            </div>
            <ResponsiveContainer width="100%" height={220}>
              <LineChart data={cefrProgressData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#F0EDE8" />
                <XAxis dataKey="month" tick={{ fontSize: 11, fill: '#8A8580' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: '#8A8580' }} axisLine={false} tickLine={false} domain={[0, 100]} />
                <Tooltip contentStyle={{ background: '#1C1C1E', border: 'none', borderRadius: '12px', color: '#fff', fontSize: '12px' }} />
                <Line type="monotone" dataKey="score" stroke="#1C1C1E" strokeWidth={2.5} dot={false} activeDot={{ r: 5, fill: '#1C1C1E' }} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Skill analytics */}
          <div className="bg-white border border-[var(--border-color)] rounded-2xl p-6">
            <div className="mb-4">
              <h2 className="font-semibold text-[var(--charcoal)]">Skill Analytics</h2>
              <p className="text-xs text-[var(--warm-gray)] mt-0.5">Your six-skill profile</p>
            </div>
            <ResponsiveContainer width="100%" height={220}>
              <RadarChart data={skillData}>
                <PolarGrid stroke="#F0EDE8" />
                <PolarAngleAxis dataKey="skill" tick={{ fontSize: 10, fill: '#8A8580' }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                <Radar dataKey="score" stroke="#1C1C1E" fill="#1C1C1E" fillOpacity={0.15} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* My enrolled courses */}
        {activeEnrollments.length > 0 && (
          <div className="bg-white border border-[var(--border-color)] rounded-2xl p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="font-semibold text-[var(--charcoal)]">My Courses</h2>
              <Link to="/courses" className="text-xs text-[var(--warm-gray)] hover:text-[var(--charcoal)]">
                Browse more →
              </Link>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
              {activeEnrollments.slice(0, 3).map(enrollment => (
                <div
                  key={enrollment.id}
                  onClick={() => navigate(`/courses/${enrollment.course.id}`)}
                  className="p-4 bg-[var(--cream)] rounded-xl cursor-pointer hover:bg-zinc-100 transition-all"
                >
                  <div className="flex items-start justify-between mb-2">
                    <span className="text-xs font-semibold bg-white border border-[var(--border-color)] px-2 py-0.5 rounded-lg">
                      {enrollment.course.cefr_level}
                    </span>
                    <span className="text-xs text-green-600 font-semibold">Active</span>
                  </div>
                  <p className="text-sm font-semibold text-[var(--charcoal)] line-clamp-1">
                    {enrollment.course.title}
                  </p>
                  <p className="text-xs text-[var(--warm-gray)] mt-1">
                    {enrollment.course.lesson_count} lessons
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Bottom row */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">

          {/* Upcoming classes */}
          <div className="bg-white border border-[var(--border-color)] rounded-2xl p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="font-semibold text-[var(--charcoal)]">Upcoming Classes</h2>
              <Link to="/scheduling/bookings" className="text-xs text-[var(--warm-gray)] hover:text-[var(--charcoal)]">
                See all →
              </Link>
            </div>
            {upcomingClasses.length === 0 ? (
              <div className="text-center py-6">
                <p className="text-xs text-[var(--warm-gray)]">No upcoming classes</p>
                <Link
                  to="/scheduling/book"
                  className="inline-block mt-3 text-xs font-semibold text-[var(--charcoal)] hover:underline"
                >
                  Book a class →
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {upcomingClasses.map(b => (
                  <div key={b.id} className="flex justify-between items-start p-3 bg-[var(--cream)] rounded-xl">
                    <div>
                      <p className="text-xs font-semibold text-[var(--charcoal)]">{b.teacher_name}</p>
                      <p className="text-xs text-[var(--warm-gray)] mt-0.5">{b.date}</p>
                    </div>
                    <span className="text-xs text-[var(--warm-gray)]">{b.start_time}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Goal tracking */}
          <div className="bg-white border border-[var(--border-color)] rounded-2xl p-6">
            <div className="flex justify-between items-center mb-3">
              <h2 className="font-semibold text-[var(--charcoal)]">Goal Tracking</h2>
            </div>
            <p className="text-xs text-[var(--warm-gray)] mb-4">
              {profile?.cefr_level
                ? `Reach next level from ${profile.cefr_level}`
                : 'Set your CEFR goal in profile'}
            </p>
            <div className="space-y-3">
              {[
                { label: 'Reading', pct: 75 },
                { label: 'Listening', pct: 80 },
                { label: 'Writing', pct: 60 },
                { label: 'Speaking', pct: 55 },
              ].map(skill => (
                <div key={skill.label}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--warm-gray)]">{skill.label}</span>
                    <span className="font-semibold text-[var(--charcoal)]">{skill.pct}%</span>
                  </div>
                  <div className="h-1.5 bg-[var(--cream)] rounded-full overflow-hidden">
                    <div
                      className="h-full bg-[var(--charcoal)] rounded-full transition-all duration-500"
                      style={{ width: `${skill.pct}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Recommended courses */}
          <div className="bg-white border border-[var(--border-color)] rounded-2xl p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="font-semibold text-[var(--charcoal)]">Recommended</h2>
              <Link to="/courses" className="text-xs text-[var(--warm-gray)] hover:text-[var(--charcoal)]">
                See all →
              </Link>
            </div>
            {recommended.length === 0 ? (
              <div className="text-center py-6">
                <p className="text-xs text-[var(--warm-gray)]">No recommendations yet</p>
                <Link
                  to="/courses"
                  className="inline-block mt-3 text-xs font-semibold text-[var(--charcoal)] hover:underline"
                >
                  Browse courses →
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {recommended.map(course => (
                  <div
                    key={course.id}
                    onClick={() => navigate(`/courses/${course.id}`)}
                    className="flex items-center justify-between p-3 bg-[var(--cream)] rounded-xl cursor-pointer hover:bg-zinc-100 transition-all"
                  >
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-semibold text-[var(--charcoal)] truncate">
                        {course.title}
                      </p>
                      <p className="text-xs text-[var(--warm-gray)] mt-0.5">
                        {course.lesson_count} lessons · {course.price === '0.00' ? 'Free' : `$${course.price}`}
                      </p>
                    </div>
                    <span className="text-xs font-semibold bg-white border border-[var(--border-color)] px-2 py-1 rounded-lg ml-2 shrink-0">
                      {course.cefr_level}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

      </div>
    </DashboardLayout>
  )
}