import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { ArrowRight, Utensils } from 'lucide-react'

import {
  normalizeDigits,
  verifyManualTable,
} from '../services/tableService.js'

export default function TableIdentificationPage() {
  const navigate = useNavigate()

  const [tableNumber, setTableNumber] = useState('')
  const [accessCode, setAccessCode] = useState('')
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()

    if (isSubmitting) {
      return
    }

    const normalizedTableNumber = normalizeDigits(tableNumber).trim()
    const normalizedAccessCode = normalizeDigits(accessCode).trim()

    if (!/^\d{1,3}$/.test(normalizedTableNumber)) {
      setError('شماره میز را به‌درستی وارد کن.')
      return
    }

    if (!/^\d{6}$/.test(normalizedAccessCode)) {
      setError('کد دسترسی باید دقیقاً ۶ رقم باشد.')
      return
    }

    setError('')
    setIsSubmitting(true)

    try {
      await verifyManualTable(
        normalizedTableNumber,
        normalizedAccessCode,
      )

      navigate('/login?next=%2Fcheckout', { replace: true })
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setIsSubmitting(false)
    }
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
            onChange={(event) => setTableNumber(event.target.value)}
            disabled={isSubmitting}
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
            placeholder="کد شش‌رقمی درج‌شده روی میز"
            value={accessCode}
            onChange={(event) => setAccessCode(event.target.value)}
            disabled={isSubmitting}
          />

          <small>
            این کد را می‌توانی روی برچسب میز پیدا کنی.
          </small>
        </div>

        {error && (
          <p
            className="table-identification-form__error"
            role="alert"
          >
            {error}
          </p>
        )}

        <button
          type="submit"
          className="table-identification-form__submit"
          disabled={isSubmitting}
        >
          {isSubmitting ? 'در حال بررسی میز...' : 'تأیید میز و ادامه'}
        </button>
      </form>
    </section>
  )
}