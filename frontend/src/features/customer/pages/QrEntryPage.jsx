import { useParams } from 'react-router'

export default function QrEntryPage() {
  const { qrToken } = useParams()

  const hasQrToken = Boolean(qrToken)

  return (
    <main className="qr-entry-page">
      <h1>ورود به رستوران</h1>

      {hasQrToken ? (
        <p>
          کد QR دریافت شد. اعتبارسنجی میز پس از اتصال به سرویس
          مربوطه انجام خواهد شد.
        </p>
      ) : (
        <p>کد QR معتبر نیست.</p>
      )}
    </main>
  )
}