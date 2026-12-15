import { useState } from 'react'
import { ArrowLeft, ImageOff, Leaf } from 'lucide-react'
import { Link } from 'react-router'

import { formatPrice } from '../../../shared/utils/formatPrice.js'

export default function MenuItemCard({ item }) {
  const [failedImageUrl, setFailedImageUrl] = useState(null)

  const showImage =
    Boolean(item.imageUrl) &&
    failedImageUrl !== item.imageUrl

  return (
    <article
      className={`menu-item-card vegan-food-card ${
        !item.isAvailable ? 'is-unavailable' : ''
      }`}
    >
      <div className="menu-item-card__image vegan-food-card__image">
        {showImage ? (
          <img
            src={item.imageUrl}
            alt={item.name}
            loading="lazy"
            decoding="async"
            onError={() => setFailedImageUrl(item.imageUrl)}
          />
        ) : (
          <div className="menu-item-image-fallback vegan-image-fallback">
            <ImageOff size={28} />
            <span>تصویر موجود نیست</span>
          </div>
        )}

        <span className="vegan-food-card__tag">
          <Leaf size={11} />
          گیاهی
        </span>

        {!item.isAvailable && (
          <span className="vegan-food-card__unavailable">
            ناموجود
          </span>
        )}
      </div>

      <div className="menu-item-card__content vegan-food-card__content">
        <h2 title={item.name}>{item.name}</h2>
        <p>{item.description || 'یک انتخاب خوشمزه و تازه از منوی سبزینه.'}</p>

        <div className="menu-item-card__footer vegan-food-card__footer">
          <strong className="vegan-food-card__price">
            {formatPrice(item.price)}
            <small>تومان</small>
          </strong>

          <Link
            to={`/items/${item.id}`}
            className="vegan-food-card__details"
            aria-label={`مشاهده جزئیات ${item.name}`}
            aria-disabled={!item.isAvailable}
            tabIndex={item.isAvailable ? 0 : -1}
            onClick={(event) => {
              if (!item.isAvailable) event.preventDefault()
            }}
          >
            <ArrowLeft size={17} />
          </Link>
        </div>
      </div>
    </article>
  )
}
