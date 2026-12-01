import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import api from '../api/axios'
import { useAuth } from '../context/AuthContext'
import FadeIn from '../components/shared/FadeIn.jsx'

export default function TeacherPublicProfilePage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const [teacher, setTeacher] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get(`/teachers/${id}/`)
      .then(res => setTeacher(res.data))
      .catch(() => setTeacher(null))
      .finally(() => setLoading(false))
  }, [id])

  function getInitials(name) {
    if (!name) return '?'
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
  }

  // First sentence of bio, used as the hero pull-quote.
  // Falls back to null if there's no bio yet, so the quote just doesn't render.
  function getPullQuote(bio) {
    if (!bio) return null
    const first = bio.split('.')[0].trim()
    return first ? `${first}.` : null
  }

  if (loading) return (
    <div className="min-h-screen bg-[var(--cream)] flex items-center justify-center">
      <p className="text-sm text-[var(--warm-gray)]">Loading...</p>
    </div>
  )

  if (!teacher) return (
    <div className="min-h-screen bg-[var(--cream)] flex items-center justify-center">
      <div className="text-center">
        <p className="text-sm text-[var(--warm-gray)] mb-4">Teacher not found.</p>
        <button
          onClick={() => navigate('/teachers')}
          className="text-xs font-semibold text-[var(--charcoal)] hover:underline"
        >
          ← Back to teachers
        </button>
      </div>
    </div>
  )

  const pullQuote = getPullQuote(teacher.bio)

  return (
    <div className="min-h-screen bg-[var(--cream)] px-4 py-12">
      <div className="max-w-3xl mx-auto">

        {/* Back */}
        <button
          onClick={() => navigate('/teachers')}
          className="text-xs text-[var(--warm-gray)] hover:text-[var(--charcoal)] font-medium transition-colors mb-8 block"
        >
          ← Back to teachers
        </button>

        {/* Hero — no card wrapper, just laid out on the page */}
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
          className="flex flex-col md:flex-row items-start gap-8 md:gap-10"
        >
          {/* Portrait avatar */}
          {teacher.profile_picture ? (
            <img
              src={teacher.profile_picture}
              alt={teacher.full_name}
              className="w-full md:w-64 h-80 rounded-xl object-cover shrink-0"
            />
          ) : (
            <div className="w-full md:w-64 h-80 rounded-xl bg-[var(--charcoal)] text-white flex items-center justify-center text-6xl font-black shrink-0">
              {getInitials(teacher.full_name)}
            </div>
          )}

          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1 flex-wrap">
              <h1 className="font-display text-3xl font-black text-[var(--charcoal)]">
                {teacher.full_name}
              </h1>
              {teacher.is_verified && (
                <span className="text-xs font-semibold bg-green-50 text-green-700 px-2 py-1 rounded-lg">
                  ✓ Verified
                </span>
              )}
            </div>

            <p className="text-sm text-[var(--warm-gray)] mb-5">
              {teacher.certifications || 'German Language Teacher'}
            </p>

            {/* Pull-quote from bio */}
            {pullQuote && (
              <p className="font-display italic text-xl md:text-2xl text-[var(--charcoal)] leading-snug mb-6 max-w-[34ch]">
                "{pullQuote}"
              </p>
            )}

            {/* Stats row */}
            <div className="flex gap-8 flex-wrap mb-6">
              <div>
                <p className="text-xl font-black text-[var(--charcoal)]">
                  {teacher.experience_years}
                </p>
                <p className="text-xs text-[var(--warm-gray)]">Years experience</p>
              </div>
              <div>
                <p className="text-xl font-black text-[var(--charcoal)]">
                  {teacher.hourly_rate ? `$${teacher.hourly_rate}` : '—'}
                </p>
                <p className="text-xs text-[var(--warm-gray)]">Per hour</p>
              </div>
            </div>

            {/* Book button */}
            {user?.role === 'student' && (
              <button
                onClick={() => navigate('/scheduling/book')}
                className="px-5 py-2.5 bg-[var(--charcoal)] text-white rounded-xl text-sm font-semibold hover:bg-zinc-800 transition-all"
              >
                Book a Class
              </button>
            )}
            {!user && (
              <button
                onClick={() => navigate('/login')}
                className="px-5 py-2.5 bg-[var(--charcoal)] text-white rounded-xl text-sm font-semibold hover:bg-zinc-800 transition-all"
              >
                Login to Book
              </button>
            )}
          </div>
        </motion.div>

        {/* About */}
        {teacher.bio && (
          <FadeIn>
            <div className="border-t border-[var(--border-color)] mt-10 pt-8 max-w-[60ch]">
              <h2 className="font-semibold text-[var(--charcoal)] mb-3">About</h2>
              <p className="text-sm text-[var(--warm-gray)] leading-relaxed">{teacher.bio}</p>
            </div>
          </FadeIn>
        )}

        {/* Certifications */}
        {teacher.certifications && (
          <FadeIn>
            <div className="border-t border-[var(--border-color)] mt-8 pt-8">
              <h2 className="font-semibold text-[var(--charcoal)] mb-3">Certifications</h2>
              <div className="flex flex-wrap gap-2">
                {teacher.certifications.split(',').map((cert, i) => (
                  <span
                    key={i}
                    className="text-xs font-semibold bg-[var(--cream)] border border-[var(--border-color)] px-3 py-1.5 rounded-xl"
                  >
                    🏅 {cert.trim()}
                  </span>
                ))}
              </div>
            </div>
          </FadeIn>
        )}

        {/* Intro video */}
        {teacher.intro_video_url && (
          <FadeIn>
            <div className="border-t border-[var(--border-color)] mt-8 pt-8">
              <h2 className="font-semibold text-[var(--charcoal)] mb-4">Intro Video</h2>
              <div className="aspect-video rounded-xl overflow-hidden">
                <iframe
                  src={teacher.intro_video_url.replace('watch?v=', 'embed/')}
                  className="w-full h-full"
                  allowFullScreen
                  title="Teacher intro video"
                />
              </div>
            </div>
          </FadeIn>
        )}

        {/* Book CTA — keeps its solid card treatment on purpose, as the one deliberate "stop and act" moment on the page */}
        <FadeIn>
          <div className="bg-[var(--charcoal)] text-white rounded-2xl p-6 text-center mt-10">
            <h2 className="font-display text-xl font-black mb-2">
              Ready to learn with {teacher.full_name?.split(' ')[0]}?
            </h2>
            <p className="text-sm text-zinc-400 mb-4">
              Book a live class and start your German learning journey.
            </p>
            {user?.role === 'student' ? (
              <button
                onClick={() => navigate('/scheduling/book')}
                className="px-6 py-3 bg-white text-[var(--charcoal)] rounded-xl text-sm font-semibold hover:bg-zinc-100 transition-all"
              >
                Book a Class — {teacher.hourly_rate ? `$${teacher.hourly_rate}/hr` : 'Contact for pricing'}
              </button>
            ) : (
              <button
                onClick={() => navigate('/login')}
                className="px-6 py-3 bg-white text-[var(--charcoal)] rounded-xl text-sm font-semibold hover:bg-zinc-100 transition-all"
              >
                Login to Book
              </button>
            )}
          </div>
        </FadeIn>

      </div>
    </div>
  )
}