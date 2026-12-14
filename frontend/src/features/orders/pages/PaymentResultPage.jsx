import { Link, useSearchParams } from 'react-router'
import './workflow.css'

const MESSAGES = {
  success: ['پرداخت با موفقیت تأیید شد.', 'سفارش برای آشپزخانه ارسال شده است.'],
  failed: ['پرداخت انجام نشد.', 'می‌توانی وارد جزئیات سفارش شوی و دوباره پرداخت کنی.'],
  unknown: ['نتیجه پرداخت هنوز مشخص نیست.', 'برای جلوگیری از پرداخت تکراری، وضعیت باید بررسی شود.'],
  not_found: ['اطلاعات پرداخت پیدا نشد.', 'از بخش سفارش‌های من وضعیت سفارش را بررسی کن.'],
}

export default function PaymentResultPage() {
  const [params] = useSearchParams()
  const result = params.get('status') || 'unknown'
  const orderId = params.get('order_id')
  const message = MESSAGES[result] || MESSAGES.unknown

  return (
    <section className="workflow-page">
      <div className="workflow-card">
        <h1>{message[0]}</h1>
        <p>{message[1]}</p>
        {result === 'success' && <p className="workflow-success">تأیید پرداخت از سمت سرور انجام شده است.</p>}
        {orderId && <Link to={`/orders/${orderId}`}>مشاهده سفارش</Link>}
        <Link to="/orders">سفارش‌های من</Link>
        <Link to="/">بازگشت به منو</Link>
      </div>
    </section>
  )
}
