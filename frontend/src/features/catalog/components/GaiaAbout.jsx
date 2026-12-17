import { Sprout } from 'lucide-react'

import './GaiaAbout.css'

export default function GaiaAbout() {
  return (
    <section className="gaia-about" aria-labelledby="gaia-about-title">
      <div className="gaia-about__symbol" aria-hidden="true">
        <Sprout size={25} strokeWidth={1.6} />
      </div>
      <div className="gaia-about__content">
        <span className="gaia-about__eyebrow">ABOUT GAIA ROOTS</span>
        <h2 id="gaia-about-title">ریشه در طبیعت، الهام از طعم</h2>
        <p>
          در GAIA ROOTS، طبیعت نقطه شروع ماست. به مواد اولیه تازه، طعم‌های گیاهی
          و آماده‌سازی با‌دقت اهمیت می‌دهیم تا تجربه‌ای ساده، خوش‌طعم و دل‌نشین
          بسازیم.
        </p>
      </div>
    </section>
  )
}
