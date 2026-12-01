import { useEffect, useState } from 'react'
import DashboardLayout from '../../components/layout/DashboardLayout'
import api from '../../api/axios'
import { useAuth } from '../../context/AuthContext'

export default function StudentCertificatesPage() {
  const { user } = useAuth()
  const [certificates, setCertificates] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/courses/certificates/my/')
      .then(res => setCertificates(res.data))
      .catch(() => setCertificates([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <DashboardLayout>
      <div className="space-y-6">

        <div>
          <h1 className="font-display text-2xl font-black text-[var(--charcoal)]">
            My Certificates
          </h1>
          <p className="text-sm text-[var(--warm-gray)] mt-1">
            {certificates.length} certificates earned
          </p>
        </div>

        {loading && (
          <div className="flex items-center justify-center h-40">
            <p className="text-sm text-[var(--warm-gray)]">Loading...</p>
          </div>
        )}

        {!loading && certificates.length === 0 && (
          <div className="text-center py-16 bg-white border border-[var(--border-color)] rounded-2xl">
            <div className="text-5xl mb-4">🏆</div>
            <p className="text-sm font-semibold text-[var(--charcoal)] mb-2">No certificates yet</p>
            <p className="text-xs text-[var(--warm-gray)]">
              Complete a course to earn your first certificate
            </p>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
          {certificates.map(cert => (
            <div
              key={cert.id}
              className="bg-white border-2 border-[var(--border-color)] rounded-2xl p-6 text-center relative overflow-hidden"
            >
              {/* Decorative corner */}
              <div className="absolute top-0 right-0 w-16 h-16 bg-[var(--cream)] rounded-bl-2xl flex items-center justify-center">
                <span className="text-2xl">🏅</span>
              </div>

              <div className="text-4xl mb-4">🎓</div>

              <p className="text-xs font-semibold text-[var(--warm-gray)] uppercase tracking-wider mb-2">
                Certificate of Completion
              </p>

              <h3 className="font-display text-lg font-black text-[var(--charcoal)] mb-1">
                {cert.course_title}
              </h3>

              <p className="text-sm text-[var(--warm-gray)] mb-4">
                Awarded to <strong>{cert.student_name}</strong>
              </p>

              <div className="flex justify-center gap-3 mb-4">
                <span className="text-xs font-semibold bg-[var(--cream)] border border-[var(--border-color)] px-3 py-1.5 rounded-lg">
                  {cert.cefr_level}
                </span>
                <span className="text-xs text-[var(--warm-gray)]">
                  {new Date(cert.issued_at).toLocaleDateString('en-US', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                  })}
                </span>
              </div>

              <button
                onClick={() => window.print()}
                className="w-full py-2.5 bg-[var(--charcoal)] text-white rounded-xl text-xs font-semibold hover:bg-zinc-800 transition-all"
              >
                🖨️ Print Certificate
              </button>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  )
}