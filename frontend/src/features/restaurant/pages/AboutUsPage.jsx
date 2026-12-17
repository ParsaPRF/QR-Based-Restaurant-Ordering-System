import { useEffect, useState } from 'react'
import { ArrowRight, MapPin, Phone, Mail, Sprout } from 'lucide-react'
import { Link } from 'react-router'

import { getPublicRestaurantInfo } from '../services/restaurantService.js'
import './AboutUsPage.css'

function ContactLink({ href, icon: Icon, children }) {
  if (!href) return null

  return (
    <a className="about-contact-card" href={href}>
      <span className="about-contact-card__icon">
        <Icon size={19} />
      </span>
      <span>{children}</span>
    </a>
  )
}

export default function AboutUsPage() {
  const [restaurant, setRestaurant] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getPublicRestaurantInfo()
      .then((data) => {
        if (active) setRestaurant(data)
      })
      .catch((requestError) => {
        if (active) setError(requestError.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  if (loading) {
    return <p className="about-state" role="status">در حال دریافت اطلاعات...</p>
  }

  if (error) {
    return <p className="about-state about-state--error" role="alert">{error}</p>
  }

  const name = restaurant.restaurant_name || 'GAIA ROOTS'

  return (
    <article className="about-page" dir="rtl">
      <Link to="/" className="about-back-link">
        <ArrowRight size={17} />
        بازگشت به منو
      </Link>

      <header className="about-page__header">
        {restaurant.logo && (
          <img className="about-page__logo" src={restaurant.logo} alt={`${name} logo`} />
        )}
        <span className="about-page__eyebrow">ABOUT US</span>
        <h1>{name}</h1>
        {restaurant.tagline && <p className="about-page__tagline">{restaurant.tagline}</p>}
      </header>

      {restaurant.hero_image && (
        <img
          className="about-page__hero-image"
          src={restaurant.hero_image}
          alt={name}
        />
      )}

      {restaurant.description && (
        <section className="about-page__intro">
          <Sprout size={21} />
          <p>{restaurant.description}</p>
        </section>
      )}

      {(restaurant.about_us || restaurant.about_image) && (
        <section className="about-page__story">
          {restaurant.about_image && (
            <img src={restaurant.about_image} alt={`درباره ${name}`} />
          )}
          {restaurant.about_us && (
            <div>
              <span className="about-page__eyebrow">OUR STORY</span>
              <h2>داستان ما</h2>
              <p>{restaurant.about_us}</p>
            </div>
          )}
        </section>
      )}

      <section className="about-page__contact">
        <span className="about-page__eyebrow">GET IN TOUCH</span>
        <h2>راه‌های ارتباطی</h2>
        <div className="about-page__contact-list">
          <ContactLink
            href={restaurant.phone ? `tel:${restaurant.phone}` : ''}
            icon={Phone}
          >
            {restaurant.phone}
          </ContactLink>
          <ContactLink
            href={restaurant.email ? `mailto:${restaurant.email}` : ''}
            icon={Mail}
          >
            {restaurant.email}
          </ContactLink>
          {restaurant.address && (
            <div className="about-contact-card">
              <span className="about-contact-card__icon"><MapPin size={19} /></span>
              <span>{restaurant.address}</span>
            </div>
          )}
        </div>
        {restaurant.map_url && (
          <a
            className="about-map-link"
            href={restaurant.map_url}
            target="_blank"
            rel="noreferrer"
          >
            مشاهده موقعیت روی نقشه
          </a>
        )}
      </section>
    </article>
  )
}
