import { Link } from 'react-router'
import { ImageOff, Pencil, Trash2 } from 'lucide-react'

import Button from '../../../shared/components/ui/Button.jsx'

import { formatPrice } from '../../../shared/utils/formatPrice.js'
import { useCart } from '../context/useCart.js'
import { getTableSessionToken } from '../../customer/services/tableService.js'

function getConfiguredUnitPrice(item) {
  return (
    item.unitPrice +
    (item.addons ?? []).reduce(
      (total, addon) =>
        total + addon.unitPrice * addon.quantity,
      0,
    )
  )
}

export default function CartPage() {
  const {
    items,
    itemCount,
    updateItemQuantity,
    removeItem,
    clearCart,
  } = useCart()

  const hasTable = Boolean(getTableSessionToken())
  const next = !hasTable ? '/table' : import.meta.env.VITE_TERMINAL_DEMO === 'true'
    ? '/login?next=%2Fcheckout' : '/checkout'

  const grandTotal = items.reduce(
    (total, item) =>
      total + getConfiguredUnitPrice(item) * item.quantity,
    0,
  )

  if (items.length === 0) {
    return (
      <section className="cart-page cart-page--empty vegan-cart-page vegan-cart-page--empty">
        <h1>سبد خرید</h1>
        <p>هنوز غذایی به سبد خرید اضافه نکرده‌ای.</p>

        <Link to="/#menuSection">مشاهده منو</Link>
      </section>
    )
  }

  return (
    <section className="cart-page vegan-cart-page">
      <header className="cart-page__header vegan-cart-page__header">
        <div>
          <h1>سبد خرید</h1>
          <p>{itemCount} پرس غذا در سبد خرید</p>
        </div>
      </header>

      <div className="cart-items vegan-cart-items">
        {items.map((item) => {
          const addons = item.addons ?? []

          const unitPrice = getConfiguredUnitPrice(item)
          const lineTotal = unitPrice * item.quantity

          return (
            <article className="cart-item vegan-cart-item" key={item.lineId}>
              <div className="cart-item__product">
                <div className="cart-item__image">
                  {item.imageUrl ? (
                    <img src={item.imageUrl} alt={item.name} />
                  ) : (
                    <ImageOff size={26} />
                  )}
                </div>

                <div className="cart-item__product-info">
                  <h2>{item.name}</h2>

                  <span>
                    قیمت پایه: {formatPrice(item.unitPrice)}
                  </span>
                </div>

                <button
                  type="button"
                  className="cart-item__remove"
                  aria-label={`حذف ${item.name}`}
                  onClick={() => removeItem(item.lineId)}
                >
                  <Trash2 size={18} />
                </button>
              </div>

              <div className="cart-item__configuration">
                <strong>ترکیب انتخاب‌شده</strong>

                {addons.length > 0 ? (
                  <ul>
                    {addons.map((addon) => (
                      <li key={addon.addonId}>
                        <span>{addon.name}</span>

                        <span>
                          {addon.quantity} عدد برای هر پرس
                          {' · '}
                          {addon.quantity * item.quantity} عدد در کل
                        </span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="cart-item__no-addons">
                    بدون افزودنی
                  </p>
                )}
              </div>

              <div className="cart-item__unit-price">
                <span>قیمت هر پرس با افزودنی‌ها</span>
                <strong>{formatPrice(unitPrice)}</strong>
              </div>

              <div className="cart-item__footer">
                <div className="quantity-control">
                  <button
                    type="button"
                    aria-label={`کاهش تعداد ${item.name}`}
                    disabled={item.quantity <= 1}
                    onClick={() =>
                      updateItemQuantity(
                        item.lineId,
                        item.quantity - 1,
                      )
                    }
                  >
                    −
                  </button>

                  <output>{item.quantity}</output>

                  <button
                    type="button"
                    aria-label={`افزایش تعداد ${item.name}`}
                    onClick={() =>
                      updateItemQuantity(
                        item.lineId,
                        item.quantity + 1,
                      )
                    }
                  >
                    +
                  </button>
                </div>

                <div className="cart-item__line-total">
                  <span>مبلغ این ردیف</span>
                  <strong>{formatPrice(lineTotal)}</strong>
                </div>
              </div>

              <Link
                className="cart-item__edit"
                to={`/items/${item.menuItemId}?editLineId=${encodeURIComponent(item.lineId)}`}
              >
                <Pencil size={15} />
                ویرایش ترکیب و افزودنی‌ها
              </Link>
            </article>
          )
        })}
      </div>

      <div className="cart-summary vegan-cart-summary">
        <div>
          <span>مبلغ کل سفارش</span>
          <strong>{formatPrice(grandTotal)}</strong>
        </div>

        <Link to={next} className="cart-summary__checkout vegan-cart-summary__checkout">
          {hasTable ? 'ادامه و تکمیل سفارش' : 'ادامه و شناسایی میز'}
        </Link>
      </div>

      <div className="cart-page__actions vegan-cart-page__actions">
        <Link to="/#menuSection">ادامه انتخاب غذا</Link>

        <Button variant="ghost" onClick={clearCart}>
          خالی کردن سبد
        </Button>
      </div>
    </section>
  )
}