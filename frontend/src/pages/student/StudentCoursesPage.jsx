import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../components/layout/DashboardLayout'
import api from '../../api/axios'

export default function StudentCoursesPage() {
  const navigate = useNavigate()
  const [enrollments, setEnrollments] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    api.get('/courses/enrollments/my/')
      .then(res => setEnrollments(res.data))
      .catch(() => setEnrollments([]))
      .finally(() => setLoading(false))
  }, [])

  const filtered = enrollments.filter(e => {
    if (filter === 'active') return e.status === 'active'
    if (filter === 'completed') return e.status === 'completed'
    return true
  })

  return (
    <DashboardLayout>
      <div className="space-y-6">

        <div>
          <h1 className="font-display text-2xl font-black text-[var(--charcoal)]">My Courses</h1>
          <p className="text-sm text-[var(--warm-gray)] mt-1">
            {enrollments.length} enrolled courses
          </p>
        </div>

        {/* Filter tabs */}
        <div className="flex gap-2">
          {[
            { key: 'all', label: `All (${enrollments.length})` },
            { key: 'active', label: `Active (${enrollments.filter(e => e.status === 'active').length})` },
            { key: 'completed', label: `Completed (${enrollments.filter(e => e.status === 'completed').length})` },
          ].map(tab => (
            <button
              key={tab.key}
              onClick={() => setFilter(tab.key)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold border transition-all ${
                filter === tab.key
                  ? 'bg-[var(--charcoal)] text-white border-[var(--charcoal)]'
                  : 'bg-white text-[var(--warm-gray)] border-[var(--border-color)] hover:border-zinc-400'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {loading && (
          <div className="flex items-center justify-center h-40">
            <p className="text-sm text-[var(--warm-gray)]">Loading...</p>
          </div>
        )}

        {!loading && filtered.length === 0 && (
          <div className="text-center py-16 bg-white border border-[var(--border-color)] rounded-2xl">
            <div className="text-4xl mb-4">📚</div>
            <p className="text-sm text-[var(--warm-gray)] mb-4">No courses yet</p>
            <button
              onClick={() => navigate('/courses')}
              className="px-5 py-2.5 bg-[var(--charcoal)] text-white rounded-xl text-sm font-semibold hover:bg-zinc-800 transition-all"
            >
              Browse Courses
            </button>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
          {filtered.map(enrollment => (
            <div
              key={enrollment.id}
              onClick={() => navigate(`/courses/${enrollment.course.id}`)}
              className="bg-white border border-[var(--border-color)] rounded-2xl overflow-hidden hover:-translate-y-1 hover:shadow-lg transition-all duration-200 cursor-pointer"
            >
              {/* Thumbnail */}
              {enrollment.course.thumbnail_url ? (
                <img
                  src={enrollment.course.thumbnail_url}
                  alt={enrollment.course.title}
                  className="w-full h-32 object-cover"
                />
              ) : (
                <div className="w-full h-32 bg-[var(--cream)] flex items-center justify-center text-4xl">
                  🇩🇪
                </div>
              )}

              <div className="p-5">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-semibold bg-[var(--cream)] border border-[var(--border-color)] px-2 py-0.5 rounded-lg">
                    {enrollment.course.cefr_level}
                  </span>
                  <span className={`text-xs font-semibold px-2 py-0.5 rounded-lg capitalize ${
                    enrollment.status === 'completed'
                      ? 'bg-green-50 text-green-700'
                      : 'bg-blue-50 text-blue-700'
                  }`}>
                    {enrollment.status}
                  </span>
                </div>
                <h3 className="font-semibold text-[var(--charcoal)] text-sm mb-1 line-clamp-2">
                  {enrollment.course.title}
                </h3>
                <p className="text-xs text-[var(--warm-gray)] mb-3">
                  By {enrollment.course.teacher_name}
                </p>
                <div className="flex justify-between text-xs text-[var(--warm-gray)]">
                  <span>{enrollment.course.lesson_count} lessons</span>
                  <span>Enrolled {new Date(enrollment.enrolled_at).toLocaleDateString()}</span>
                </div>
              </div>
            </div>
          ))}
        </div>

      </div>
    </DashboardLayout>
  )
}