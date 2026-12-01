import { useEffect, useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import DashboardLayout from '../../components/layout/DashboardLayout'
import api from '../../api/axios'
import toast from 'react-hot-toast'

export default function LessonViewPage() {
  const { courseId, lessonId } = useParams()
  const navigate = useNavigate()
  const [course, setCourse] = useState(null)
  const [lessons, setLessons] = useState([])
  const [currentLesson, setCurrentLesson] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get(`/courses/${courseId}/`),
      api.get(`/courses/${courseId}/lessons/`),
    ]).then(([courseRes, lessonsRes]) => {
      setCourse(courseRes.data)
      const lessonsList = lessonsRes.data
      setLessons(lessonsList)
      // Find current lesson or default to first
      const current = lessonId
        ? lessonsList.find(l => l.id === lessonId)
        : lessonsList[0]
      setCurrentLesson(current || null)
    }).catch(() => {
      toast.error('Failed to load lesson.')
      navigate(`/courses/${courseId}`)
    }).finally(() => setLoading(false))
  }, [courseId, lessonId])

  function goToLesson(lesson) {
    setCurrentLesson(lesson)
    navigate(`/student/courses/${courseId}/lessons/${lesson.id}`)
  }

  const currentIndex = lessons.findIndex(l => l.id === currentLesson?.id)
  const prevLesson = currentIndex > 0 ? lessons[currentIndex - 1] : null
  const nextLesson = currentIndex < lessons.length - 1 ? lessons[currentIndex + 1] : null

  if (loading) return (
    <DashboardLayout>
      <div className="flex items-center justify-center h-64">
        <p className="text-sm text-[var(--warm-gray)]">Loading lesson...</p>
      </div>
    </DashboardLayout>
  )

  return (
    <DashboardLayout>
      <div className="flex gap-6 h-full">

        {/* Sidebar — lesson list */}
        <div className="w-64 shrink-0 hidden md:block">
          <div className="bg-white border border-[var(--border-color)] rounded-2xl overflow-hidden sticky top-6">
            <div className="p-4 border-b border-[var(--border-color)]">
              <p className="text-xs font-semibold text-[var(--warm-gray)] uppercase tracking-wider">
                {course?.title}
              </p>
              <p className="text-xs text-[var(--warm-gray)] mt-1">
                {lessons.length} lessons
              </p>
            </div>
            <div className="max-h-96 overflow-y-auto">
              {lessons.map((lesson, i) => (
                <button
                  key={lesson.id}
                  onClick={() => goToLesson(lesson)}
                  className={`w-full flex items-start gap-3 px-4 py-3 text-left border-b border-[var(--border-color)] last:border-0 transition-all hover:bg-[var(--cream)] ${
                    currentLesson?.id === lesson.id ? 'bg-[var(--cream)]' : ''
                  }`}
                >
                  <span className={`text-xs font-bold w-5 shrink-0 mt-0.5 ${
                    currentLesson?.id === lesson.id
                      ? 'text-[var(--charcoal)]'
                      : 'text-[var(--warm-gray)]'
                  }`}>
                    {i + 1}
                  </span>
                  <span className={`text-xs font-medium line-clamp-2 ${
                    currentLesson?.id === lesson.id
                      ? 'text-[var(--charcoal)] font-semibold'
                      : 'text-[var(--warm-gray)]'
                  }`}>
                    {lesson.title}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Main content */}
        <div className="flex-1 min-w-0 space-y-4">

          {/* Back link */}
          <button
            onClick={() => navigate(`/courses/${courseId}`)}
            className="text-xs text-[var(--warm-gray)] hover:text-[var(--charcoal)] font-medium transition-colors"
          >
            ← Back to course
          </button>

          {currentLesson ? (
            <>
              {/* Video */}
              {currentLesson.video_url && (
                <div className="bg-black rounded-2xl overflow-hidden aspect-video">
                  <iframe
                    src={currentLesson.video_url.replace('watch?v=', 'embed/')}
                    className="w-full h-full"
                    allowFullScreen
                    title={currentLesson.title}
                  />
                </div>
              )}

              {/* Lesson content */}
              <div className="bg-white border border-[var(--border-color)] rounded-2xl p-6">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-semibold text-[var(--warm-gray)]">
                    Lesson {currentIndex + 1} of {lessons.length}
                  </span>
                </div>
                <h1 className="font-display text-xl font-black text-[var(--charcoal)] mb-4">
                  {currentLesson.title}
                </h1>

                {currentLesson.description && (
                  <p className="text-sm text-[var(--warm-gray)] mb-4">
                    {currentLesson.description}
                  </p>
                )}

                {currentLesson.text_content && (
                  <div className="prose prose-sm max-w-none text-sm text-[var(--charcoal)] whitespace-pre-wrap leading-relaxed border-t border-[var(--border-color)] pt-4">
                    {currentLesson.text_content}
                  </div>
                )}

                {/* Attached resources */}
                {currentLesson.resources?.length > 0 && (
                  <div className="mt-6 border-t border-[var(--border-color)] pt-4">
                    <h3 className="text-sm font-semibold text-[var(--charcoal)] mb-3">
                      📎 Lesson Resources
                    </h3>
                    <div className="space-y-2">
                      {currentLesson.resources.map(r => (
                        <Link
                          key={r.id}
                          to={`/resources/${r.id}`}
                          className="flex items-center justify-between p-3 bg-[var(--cream)] rounded-xl hover:bg-zinc-100 transition-all"
                        >
                          <span className="text-xs font-semibold text-[var(--charcoal)]">
                            {r.title}
                          </span>
                          <span className="text-xs text-[var(--warm-gray)] capitalize">
                            {r.resource_type}
                          </span>
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Prev / Next navigation */}
              <div className="flex justify-between gap-4">
                {prevLesson ? (
                  <button
                    onClick={() => goToLesson(prevLesson)}
                    className="flex-1 py-3 bg-white border border-[var(--border-color)] rounded-xl text-sm font-semibold text-[var(--charcoal)] hover:bg-[var(--cream)] transition-all text-left px-4"
                  >
                    ← {prevLesson.title}
                  </button>
                ) : <div className="flex-1" />}

                {nextLesson ? (
                  <button
                    onClick={() => goToLesson(nextLesson)}
                    className="flex-1 py-3 bg-[var(--charcoal)] text-white rounded-xl text-sm font-semibold hover:bg-zinc-800 transition-all text-right px-4"
                  >
                    {nextLesson.title} →
                  </button>
                ) : (
                  <button
                    onClick={() => navigate(`/courses/${courseId}`)}
                    className="flex-1 py-3 bg-green-600 text-white rounded-xl text-sm font-semibold hover:bg-green-700 transition-all text-right px-4"
                  >
                    Complete Course 🎉
                  </button>
                )}
              </div>
            </>
          ) : (
            <div className="text-center py-16 bg-white border border-[var(--border-color)] rounded-2xl">
              <p className="text-sm text-[var(--warm-gray)]">No lessons available yet.</p>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}