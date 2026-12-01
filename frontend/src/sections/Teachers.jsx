import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import FadeIn from '../components/shared/FadeIn.jsx'
import SectionHeader from '../components/shared/SectionHeader.jsx'
import Button from '../components/ui/Button.jsx'
import { teachers as staticTeachers } from '../data/teachers.js'
import api from '../api/axios.js'

export default function Teachers() {
  const navigate = useNavigate()
  const [teachers, setTeachers] = useState(staticTeachers) // start with static data

  useEffect(() => {
    // Fetch verified teachers from backend
    // Falls back to static data if API fails or returns empty
    api.get('/teachers/')
      .then(res => {
        if (res.data.length > 0) {
          setTeachers(res.data)
        }
        // if empty — keep static data showing
      })
      .catch(() => {
        // API failed — keep static data, no error shown to user
      })
  }, [])

  // Helper — get initials from full_name
  function getInitials(name) {
    if (!name) return '?'
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
  }

  return (
    <section className="py-20 bg-[var(--cream)]">
      <div className="max-w-5xl mx-auto px-6">
        <SectionHeader
          eyebrow="Teacher Marketplace"
          title="Learn from certified experts"
          subtitle="All teachers are vetted native or near-native speakers with teaching certifications."
        />
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-6">
          {teachers.map((t, i) => {

            // Support both static data shape and API data shape
            const isApi = !!t.full_name
            const id = t.id
            const name = isApi ? t.full_name : t.name
            const initials = isApi ? getInitials(t.full_name) : t.initials
            const specialization = isApi ? t.certifications || 'German Teacher' : t.specialization
            const price = isApi ? t.hourly_rate : t.price
            const rating = isApi ? null : t.rating
            const levels = isApi ? (t.experience_years ? `${t.experience_years} yrs exp` : null) : t.levels

            return (
              <FadeIn key={id} delay={i * 0.1}>
                <button
                  onClick={() => navigate(`/teachers/${id}`)}
                  className="group w-full text-left"
                >
                  {t.profile_picture ? (
                    <img
                      src={t.profile_picture}
                      alt={name}
                      className="w-full h-40 rounded-xl object-cover mb-4"
                    />
                  ) : (
                    <div
                      className="w-full h-40 rounded-xl flex items-center justify-center text-3xl font-black text-white mb-4"
                      style={{ background: t.avatarBg || '#1C1C1E' }}
                    >
                      {initials}
                    </div>
                  )}
                  <h3 className="font-semibold text-[var(--charcoal)] mb-1 group-hover:underline">
                    {name}
                  </h3>
                  <p className="text-sm text-[var(--warm-gray)] mb-2">{specialization}</p>
                  <div className="flex gap-3 text-xs text-[var(--warm-gray)]">
                    {rating && <span>⭐ {rating}</span>}
                    {levels && <span>{levels}</span>}
                  </div>
                  <p className="font-bold text-[var(--charcoal)] mt-2">
                    {price ? `$${price}/hr` : 'Rate on request'}
                  </p>
                </button>
              </FadeIn>
            )
          })}
        </div>
      </div>
    </section>
  )
}