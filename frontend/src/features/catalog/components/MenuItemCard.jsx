import { useState } from 'react'
import { ImageOff } from 'lucide-react'
import { Link } from 'react-router'

import { formatPrice } from '../../../shared/utils/formatPrice.js'

export default function MenuItemCard({ item }) {
  const [failedImageUrl, setFailedImageUrl] = useState(null)

  const showImage =
    Boolean(item.imageUrl) &&
    failedImageUrl !== item.imageUrl

  return (
    <article
      className={`menu-item-card ${
        !item.isAvailable ? 'is-unavailable' : ''
      }`}
    >
      <div className="menu-item-card__image">
        {showImage ? (
          <img
            src={item.imageUrl}
            alt={item.name}
            loading="lazy"
            decoding="async"
            onError={() => setFailedImageUrl(item.imageUrl)}
          />
        ) : (
          <div className="menu-item-image-fallback">
            <ImageOff size={30} />
            <span>تصویر موجود نیست</span>
          </div>
        )}
      </div>

      <div className="menu-item-card__content">
        <h2>{item.name}</h2>

        <p>{item.description}</p>

        <div className="menu-item-card__footer">
          <strong>{formatPrice(item.price)}</strong>

          {!item.isAvailable && (
            <span className="menu-item-unavailable">
              ناموجود
            </span>
          )}
        </div>

        <Link
          to={`/items/${item.id}`}
          className="menu-item-card__details"
        >
          مشاهده جزئیات
        </Link>
      </div>
    </article>
  )
}