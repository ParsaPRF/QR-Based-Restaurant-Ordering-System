import { Link } from 'react-router'

export default function CheckoutPage() {
  return (
    <section>
      <h1>تسویه‌حساب</h1>
      <p>اتصال به فرایند پرداخت در مرحله بعد انجام می‌شود.</p>

      <Link to="/cart">بازگشت به سبد خرید</Link>
    </section>
  )
}