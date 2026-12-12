import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { ArrowRight, Utensils } from 'lucide-react'

export default function TableIdentificationPage() {
  const navigate = useNavigate()

  const [tableNumber, setTableNumber] = useState('')
  const [accessCode, setAccessCode] = useState('')
  const [error, setError] = useState('')

  function normalizeDigits(value) {
    return value
      .replace(/[۰-۹]/g, (digit) =>
        String(digit.charCodeAt(0) - 1776),
      )
      .replace(/[٠-٩]/g, (digit) =>
        String(digit.charCodeAt(0) - 1632),
      )
  }

  function handleSubmit(event) {
    event.preventDefault()

    const normalizedTableNumber = normalizeDigits(tableNumber).trim()
    const normalizedAccessCode = normalizeDigits(accessCode).trim()

    if (!/^\d{1,3}$/.test(normalizedTableNumber)) {
      setError('شماره میز را به‌درستی وارد کن.')
      return
    }

    if (!/^\d{4,6}$/.test(normalizedAccessCode)) {
      setError('کد دسترسی باید بین ۴ تا ۶ رقم باشد.')
      return
    }

    setError('')

    // Temporary frontend draft. The backend must verify this information.
    sessionStorage.setItem(
      'qr-restaurant-table-draft',
      JSON.stringify({
        tableNumber: normalizedTableNumber,
        accessCode: normalizedAccessCode,
        source: 'manual',
        status: 'pending_verification',
      }),
    )

    navigate('/login?next=/checkout')
  }

  return (
    <section className="table-identification-page">
      <header className="table-identification-page__header">
        <Link to="/cart" aria-label="بازگشت به سبد خرید">
          <ArrowRight size={20} />
        </Link>

        <div>
          <h1>شناسایی میز</h1>
          <p>برای ادامه سفارش، اطلاعات میز را وارد کن.</p>
        </div>
      </header>

      <div className="table-identification-page__icon">
        <Utensils size={32} />
      </div>

      <form
        className="table-identification-form"
        onSubmit={handleSubmit}
      >
        <div className="table-identification-form__field">
          <label htmlFor="table-number">شماره میز</label>

          <input
            id="table-number"
            type="text"
            inputMode="numeric"
            autoComplete="off"
            placeholder="مثلاً ۱۲"
            value={tableNumber}
            onChange={(event) =>
              setTableNumber(event.target.value)
            }
          />
        </div>

        <div className="table-identification-form__field">
          <label htmlFor="table-access-code">
            کد دسترسی میز
          </label>

          <input
            id="table-access-code"
            type="text"
            inputMode="numeric"
            autoComplete="off"
            maxLength={6}
            placeholder="کد درج‌شده روی میز"
            value={accessCode}
            onChange={(event) =>
              setAccessCode(event.target.value)
            }
          />

          <small>
            این کد را می‌توانی روی برچسب میز پیدا کنی.
          </small>
        </div>

        {error && (
          <p className="table-identification-form__error">
            {error}
          </p>
        )}

        <button
          type="submit"
          className="table-identification-form__submit"
        >
          تأیید میز و ادامه
        </button>
      </form>
    </section>
  )
}