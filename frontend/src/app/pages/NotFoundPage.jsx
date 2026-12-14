import { Link } from 'react-router'

export default function NotFoundPage() {
  return (
    <section>
      <h1>صفحه پیدا نشد</h1>
      <p>مسیر درخواستی معتبر نیست.</p>
      <Link to="/">بازگشت به صفحه اصلی</Link>
    </section>
  )
}