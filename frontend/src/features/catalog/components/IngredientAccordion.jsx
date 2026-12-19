import { useState } from 'react'
import { ChevronDown, Leaf } from 'lucide-react'

const UNIT_LABELS = {
  g: 'گرم',
  kg: 'کیلوگرم',
  ml: 'میلی‌لیتر',
  l: 'لیتر',
  pcs: 'عدد',
  tbsp: 'قاشق غذاخوری',
}

function formatQuantity(value) {
  return Number(value).toLocaleString('fa-IR', {
    maximumFractionDigits: 2,
  })
}

export default function IngredientAccordion({ ingredients = [] }) {
  const [isOpen, setIsOpen] = useState(true)

  if (!ingredients.length) return null

  return (
    <section className="ingredient-accordion">
      <button
        className="ingredient-accordion__trigger"
        type="button"
        aria-expanded={isOpen}
        onClick={() => setIsOpen((current) => !current)}
      >
        <span className="ingredient-accordion__heading">
          <span className="ingredient-accordion__icon" aria-hidden="true">
            <Leaf size={17} />
          </span>
          <span>
            <strong>ترکیبات این غذا</strong>
            <small>{ingredients.length.toLocaleString('fa-IR')} ماده اولیه</small>
          </span>
        </span>

        <ChevronDown
          className={`ingredient-accordion__chevron${isOpen ? ' is-open' : ''}`}
          size={19}
          aria-hidden="true"
        />
      </button>

      {isOpen && (
        <ul className="ingredient-accordion__list">
          {ingredients.map((ingredient) => (
            <li className="ingredient-accordion__item" key={ingredient.id}>
              <span className="ingredient-accordion__item-info">
                <strong>{ingredient.name}</strong>
                {ingredient.description && (
                  <small>{ingredient.description}</small>
                )}
                {ingredient.isOptional && (
                  <em>اختیاری</em>
                )}
              </span>

              <span className="ingredient-accordion__quantity">
                {formatQuantity(ingredient.quantity)}{' '}
                {UNIT_LABELS[ingredient.unit] || ingredient.unit}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
