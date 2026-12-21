import { useState } from 'react'
import { Link, useNavigate } from 'react-router'

import { requestOtp, verifyOtp, getStaffProfile } from '../../authentication/services/authService.js'
import { normalizeDigits } from '../../customer/services/tableService.js'
import '../../orders/pages/workflow.css'

export default function StaffLoginPage({ expectedRole = null, managerMode = false }) {
  const navigate = useNavigate()
  const [phone, setPhone] = useState('')
  const [otp, setOtp] = useState('')
  const [step, setStep] = useState('phone')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleRequest(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const normalized = await requestOtp(phone)
      setPhone(normalized)
      setStep('otp')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleVerify(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      await verifyOtp(phone, normalizeDigits(otp).trim())
      const profile = await getStaffProfile()

      if (expectedRole && profile.staff_role !== expectedRole) {
        throw new Error(
          managerMode
            ? 'این حساب دسترسی مدیر رستوران ندارد.'
            : 'این حساب اجازه ورود به این بخش را ندارد.',
        )
      }

      if (profile.staff_role === 'MANAGER') {
        navigate('/management', { replace: true })
      } else if (profile.staff_role === 'SERVICE') {
        navigate('/staff/service', { replace: true })
      } else if (profile.staff_role === 'KITCHEN') {
        navigate('/staff/orders', { replace: true })
      } else {
        throw new Error('این حساب اجازه ورود به پنل کارکنان را ندارد.')
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="workflow-page">
      <h1>{managerMode ? 'ورود مدیر رستوران' : 'ورود کارکنان'}</h1>
      <p className="workflow-muted">
        {managerMode
          ? 'ورود مدیر با شماره موبایل ثبت‌شده و کد یک‌بارمصرف انجام می‌شود.'
          : 'ورود با شماره‌ای انجام می‌شود که قبلاً برای حساب کارکنان ثبت شده باشد.'}
      </p>
      {step === 'phone' ? (
        <form className="workflow-card" onSubmit={handleRequest}>
          <label className="workflow-field">شماره موبایل
            <input dir="ltr" type="tel" autoComplete="tel" value={phone} onChange={event => setPhone(event.target.value)} required />
          </label>
          <button className="workflow-button workflow-button--primary" disabled={loading}>
            {loading ? 'در حال ارسال...' : 'دریافت کد ورود'}
          </button>
        </form>
      ) : (
        <form className="workflow-card" onSubmit={handleVerify}>
          <p>کد شش‌رقمی ارسال‌شده برای {phone} را وارد کن.</p>
          <label className="workflow-field">کد تأیید
            <input dir="ltr" inputMode="numeric" autoComplete="one-time-code" maxLength={6} value={otp} onChange={event => setOtp(event.target.value)} required />
          </label>
          <button className="workflow-button workflow-button--primary" disabled={loading || normalizeDigits(otp).length !== 6}>
            {loading ? 'در حال بررسی...' : 'تأیید و ورود'}
          </button>
          <button className="workflow-button" type="button" disabled={loading} onClick={() => { setStep('phone'); setOtp(''); setError('') }}>
            تغییر شماره موبایل
          </button>
        </form>
      )}
      {error && <p className="workflow-error" role="alert">{error}</p>}
      <Link to={managerMode ? '/staff/login' : '/'}>{managerMode ? 'ورود کارکنان' : 'بازگشت به منوی مشتری'}</Link>
    </section>
  )
}
