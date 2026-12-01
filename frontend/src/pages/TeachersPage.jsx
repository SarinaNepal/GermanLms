import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/axios.js'
import FadeIn from '../components/shared/FadeIn.jsx'

export default function TeachersPage() {
  const navigate = useNavigate()
  const [teachers, setTeachers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/teachers/')
      .then(res => setTeachers(res.data))
      .catch(() => setTeachers([]))
      .finally(() => setLoading(false))
  }, [])

  function getInitials(name) {
    if (!name) return '?'
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
  }

  return (
    <div className="min-h-screen bg-[var(--cream)] px-4 py-12">
      <div className="max-w-4xl mx-auto">

        <div className="mb-12">
          <h1 className="font-display text-3xl font-black text-[var(--charcoal)]">
            Our Teachers
          </h1>
          <p className="text-sm text-[var(--warm-gray)] mt-1">
            A small team of verified German language teachers.
          </p>
        </div>

        {loading && <p className="text-sm text-[var(--warm-gray)]">Loading...</p>}

        {!loading && teachers.length === 0 && (
          <div className="text-center py-16">
            <p className="text-sm text-[var(--warm-gray)]">No verified teachers yet.</p>
          </div>
        )}

        <div>
          {teachers.map((t, i) => (
            <FadeIn key={t.id} delay={i * 0.08}>
              <button
                onClick={() => navigate(`/teachers/${t.id}`)}
                className="group w-full text-left flex flex-col sm:flex-row gap-6 py-8 border-t border-[var(--border-color)] last:border-b hover:opacity-80 transition-opacity"
              >
                {/* Portrait */}
                {t.profile_picture ? (
                  <img
                    src={t.profile_picture}
                    alt={t.full_name}
                    className="w-full sm:w-36 h-44 rounded-xl object-cover shrink-0"
                  />
                ) : (
                  <div className="w-full sm:w-36 h-44 rounded-xl bg-[var(--charcoal)] text-white flex items-center justify-center text-3xl font-black shrink-0">
                    {getInitials(t.full_name)}
                  </div>
                )}

                {/* Content */}
                <div className="flex-1 min-w-0">
                  <h3 className="font-display text-xl font-black text-[var(--charcoal)] mb-1">
                    {t.full_name}
                  </h3>
                  <p className="text-sm text-[var(--warm-gray)] mb-3">
                    {t.certifications || 'German Language Teacher'}
                  </p>

                  {t.bio && (
                    <p className="text-sm text-[var(--charcoal)] leading-relaxed mb-4 line-clamp-2 max-w-[60ch]">
                      {t.bio}
                    </p>
                  )}

                  <div className="flex gap-6 items-center">
                    <span className="text-xs text-[var(--warm-gray)]">
                      {t.experience_years} yrs experience
                    </span>
                    <span className="text-xs text-[var(--warm-gray)]">
                      {t.hourly_rate ? `$${t.hourly_rate}/hr` : 'Rate on request'}
                    </span>
                    <span className="text-xs font-semibold text-[var(--charcoal)] group-hover:underline">
                      View profile →
                    </span>
                  </div>
                </div>
              </button>
            </FadeIn>
          ))}
        </div>
      </div>
    </div>
  )
}