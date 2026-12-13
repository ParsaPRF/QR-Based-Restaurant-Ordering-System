import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'

import { resolveQrTable } from '../services/tableService.js'

export default function QrEntryPage() {
  const { qrToken } = useParams()
  const navigate = useNavigate()

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true


    resolveQrTable(qrToken)
      .then(() => {
        if (active) {
          navigate('/', { replace: true })
        }
      })
      .catch((requestError) => {
        if (active) {
          setError(requestError.message)
          setLoading(false)
        }
      })

    return () => {
      active = false
    }
  }, [qrToken, navigate])

  return (
    <main className="qr-entry-page" aria-live="polite">
      <h1>ورود به رستوران</h1>

      {loading ? (
        <p role="status">در حال بررسی کد QR و شناسایی میز...</p>
      ) : (
        <div>
          <p role="alert">{error}</p>
          <Link to="/table">ورود دستی اطلاعات میز</Link>
        </div>
      )}
    </main>
  )
}