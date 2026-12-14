import { formatPrice } from '../../../shared/utils/formatPrice.js'

export default function AddonQuantityControl({
  addon,
  quantity,
  onQuantityChange,
}) {
  const disabled = !addon.isAvailable

  return (
    <div className="addon-quantity-control">
      <div className="addon-quantity-control__info">
        <strong>{addon.name}</strong>
        <span>{formatPrice(addon.price)}</span>

        {!addon.isAvailable && (
          <small>ناموجود</small>
        )}
      </div>

      <div className="quantity-control">
        <button
          type="button"
          aria-label={`کاهش ${addon.name}`}
          disabled={disabled || quantity === 0}
          onClick={() => onQuantityChange(quantity - 1)}
        >
          −
        </button>

        <output aria-live="polite">
          {quantity}
        </output>

        <button
          type="button"
          aria-label={`افزایش ${addon.name}`}
          disabled={disabled}
          onClick={() => onQuantityChange(quantity + 1)}
        >
          +
        </button>
      </div>
    </div>
  )
}