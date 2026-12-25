import MenuPlaceholder from '../components/MenuPlaceholder.jsx'
import { useEffect, useState } from 'react'
import {
  Link,
  useNavigate,
  useParams,
  useSearchParams,
} from 'react-router'

import Button from '../../../shared/components/ui/Button.jsx'
import PageHeader from '../../../shared/components/ui/PageHeader.jsx'

import { useCart } from '../../cart/context/useCart.js'

import AddonQuantityControl from '../components/AddonQuantityControl.jsx'
import IngredientAccordion from '../components/IngredientAccordion.jsx'
import { getMenuItemById } from '../services/catalogService.js'

import { formatPrice } from '../../../shared/utils/formatPrice.js'

export default function MenuItemDetailsPage() {
  const { itemId } = useParams()
  const [searchParams] = useSearchParams()

  const editLineId = searchParams.get('editLineId')

  return (
    <MenuItemDetailsContent
      key={`${itemId}:${editLineId ?? 'new'}`}
      itemId={itemId}
      editLineId={editLineId}
    />
  )
}

function MenuItemDetailsContent({ itemId, editLineId }) {
  const navigate = useNavigate()
  const { items, addItem, updateItem } = useCart()

  const editingLine = editLineId
    ? items.find(
        (line) =>
          line.lineId === editLineId &&
          line.menuItemId === String(itemId),
      )
    : null

  const [item, setItem] = useState(null)
  const [quantity, setQuantity] = useState(
    () => editingLine?.quantity ?? 1,
  )
  const [addonQuantities, setAddonQuantities] = useState(
    () =>
      Object.fromEntries(
        (editingLine?.addons ?? []).map((addon) => [
          String(addon.addonId),
          addon.quantity,
        ]),
      ),
  )
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)

  useEffect(() => {
    let cancelled = false

    getMenuItemById(itemId)
      .then((data) => {
        if (!cancelled) setItem(data)
      })
      .catch(() => {
        if (!cancelled) setError(true)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [itemId])

  function changeAddonQuantity(addonId, nextQuantity) {
    const safeQuantity = Math.max(0, Math.floor(nextQuantity))

    setAddonQuantities((current) => ({
      ...current,
      [addonId]: safeQuantity,
    }))
  }

  if (editLineId && !editingLine) {
    return (
      <section>
        <h1>آیتم سبد خرید پیدا نشد</h1>
        <Link to="/cart">بازگشت به سبد خرید</Link>
      </section>
    )
  }

  if (loading) return <p>در حال دریافت اطلاعات غذا...</p>

  if (error) {
    return <p role="alert">دریافت اطلاعات غذا با خطا مواجه شد.</p>
  }

  if (!item) {
    return (
      <section>
        <h1>غذا پیدا نشد</h1>
        <Link to="/">بازگشت به منو</Link>
      </section>
    )
  }

  const selectedAddons = (item.addons ?? [])
    .filter(
      (addon) =>
        addon.isAvailable &&
        (addonQuantities[addon.id] || 0) > 0,
    )
    .map((addon) => ({
      addonId: addon.id,
      name: addon.name,
      unitPrice: addon.price,
      quantity: addonQuantities[addon.id],
    }))

  const addonsTotal = selectedAddons.reduce(
    (total, addon) => total + addon.unitPrice * addon.quantity,
    0,
  )
  const unitTotal = item.price + addonsTotal
  const finalTotal = unitTotal * quantity

  function handleSubmit() {
    if (!item.isAvailable) return

    const selectedItem = {
      menuItemId: item.id,
      name: item.name,
      unitPrice: item.price,
      imageUrl: item.imageUrl,
      quantity,
      addons: selectedAddons,
    }

    if (editLineId) {
      updateItem(editLineId, selectedItem)
    } else {
      addItem(selectedItem)
    }

    navigate('/cart')
  }

  return (
    <section className="menu-item-details vegan-details-page">
      <div className="vegan-details-scroll">
        <PageHeader
          title={item.name}
          description={item.description}
        />

        <div className="menu-item-details__image vegan-details__image">
          {item.imageUrl ? (
            <img src={item.imageUrl} alt={item.name} />
          ) : (
            <MenuPlaceholder name={item.name} size={40} />
          )}
        </div>

        <div className="menu-item-details__base-price vegan-details__base-price">
          <span>قیمت پایه هر پرس</span>
          <strong>{formatPrice(item.price)}</strong>
        </div>

        <IngredientAccordion ingredients={item.ingredients} />

        <div className="menu-item-details__addons vegan-details__addons">
          <h2>افزودنی‌های اختیاری</h2>
          <p>تعداد انتخابی هر افزودنی برای هر پرس محاسبه می‌شود.</p>

          {item.addons?.length > 0 ? (
            item.addons.map((addon) => (
              <AddonQuantityControl
                key={addon.id}
                addon={addon}
                quantity={addonQuantities[addon.id] || 0}
                onQuantityChange={(nextQuantity) =>
                  changeAddonQuantity(addon.id, nextQuantity)
                }
              />
            ))
          ) : (
            <p>برای این غذا افزودنی‌ای ثبت نشده است.</p>
          )}
        </div>

        <div className="menu-item-details__quantity">
          <strong>تعداد پرس</strong>
          <div className="quantity-control">
            <button
              type="button"
              aria-label="کاهش تعداد غذا"
              disabled={quantity <= 1}
              onClick={() => setQuantity((current) => current - 1)}
            >
              −
            </button>
            <output>{quantity.toLocaleString('fa-IR')}</output>
            <button
              type="button"
              aria-label="افزایش تعداد غذا"
              onClick={() => setQuantity((current) => current + 1)}
            >
              +
            </button>
          </div>
        </div>
      </div>

      <section className="vegan-details__purchase" aria-label="خلاصه خرید">
        <div className="menu-item-details__total">
          <span>مبلغ نهایی</span>
          <strong>{formatPrice(finalTotal)}</strong>
        </div>
        {import.meta.env.VITE_MENU_ONLY === 'true' && import.meta.env.VITE_TERMINAL_DEMO !== 'true' ? (
          <Link to="/#menuSection">بازگشت به منو</Link>
        ) : <Button
          className="menu-item-submit vegan-details__submit"
          disabled={!item.isAvailable}
          onClick={handleSubmit}
        >
          {!item.isAvailable
            ? 'غذا ناموجود است'
            : editLineId
              ? 'ذخیره تغییرات'
              : 'افزودن به سبد خرید'}
        </Button>}
      </section>
    </section>
  )
}
