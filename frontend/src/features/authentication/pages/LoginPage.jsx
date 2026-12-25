import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'

import {
  attachCustomerToTableSession,
  requestOtp,
  verifyOtp,
} from '../services/authService.js'

import { getTableSessionToken } from '../../customer/services/tableService.js'

export default function LoginPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  const requestedNext = searchParams.get('next') || '/'
  const nextPath =
    requestedNext.startsWith('/') &&
    !requestedNext.startsWith('//') &&
    !requestedNext.includes('\\')
      ? requestedNext
      : '/'

  const [phone, setPhone] = useState('')
  const [otp, setOtp] = useState('')
  const [step, setStep] = useState('phone')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleRequestOtp(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const normalizedPhone = await requestOtp(phone)
      setPhone(normalizedPhone)
      setStep('otp')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleVerifyOtp(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      await verifyOtp(phone, otp)

      if (getTableSessionToken()) {
        await attachCustomerToTableSession()
      } else if (nextPath === '/checkout') {
        navigate('/table', { replace: true })
        return
      }

      navigate(nextPath, { replace: true })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="login-page">
      <h1>ورود مشتری</h1>
      <p>{import.meta.env.VITE_TERMINAL_DEMO === 'true' ? 'شمارهٔ آزمایشی را وارد کن. برای دریافت کد، ترمینال باید باز باشد. پیامک ارسال نمی‌شود.' : 'برای ادامه سفارش، شماره موبایل خود را تأیید کن.'}</p>

      {step === 'phone' ? (
        <form onSubmit={handleRequestOtp}>
          <div className="ui-form-field">
            <label className="ui-label" htmlFor="phone">
              شماره موبایل
            </label>

            <input
              id="phone"
              type="tel"
              inputMode="tel"
              dir="ltr"
              placeholder="09121234567"
              value={phone}
              onChange={event => setPhone(event.target.value)}
              required
              disabled={loading}
            />
          </div>

          <button
            className="ui-button ui-button--primary"
            disabled={loading}
          >
            {loading ? 'در حال ارسال...' : 'دریافت کد تأیید'}
          </button>
        </form>
      ) : (
        <form onSubmit={handleVerifyOtp}>
          <p>{import.meta.env.VITE_TERMINAL_DEMO === 'true' ? 'کد شش‌رقمی ترمینال را وارد کن.' : `کد تأیید برای ${phone} ارسال شده است.`}</p>

          <div className="ui-form-field">
            <label className="ui-label" htmlFor="otp">
              کد شش‌رقمی
            </label>

            <input
              id="otp"
              type="text"
              inputMode="numeric"
              autoComplete="one-time-code"
              maxLength={6}
              value={otp}
              onChange={event => setOtp(event.target.value)}
              required
              disabled={loading}
            />
          </div>

          <button
            className="ui-button ui-button--primary"
            disabled={loading || otp.length !== 6}
          >
            {loading ? 'در حال بررسی...' : 'تأیید و ادامه'}
          </button>

          <button
            type="button"
            className="ui-button ui-button--ghost"
            onClick={() => {
              setStep('phone')
              setOtp('')
              setError('')
            }}
            disabled={loading}
          >
            تغییر شماره موبایل
          </button>
        </form>
      )}

      {error && <p className="ui-input-error" role="alert">{error}</p>}

      <p><Link to="/">بازگشت به منو</Link></p>
    </section>
  )
}
