import { Coffee, Hamburger, ImageOff, Pizza, Salad, Utensils } from 'lucide-react'

export default function MenuPlaceholder({ name, size }) {
  const Icon = /برگر/.test(name) ? Hamburger
    : /پیتزا/.test(name) ? Pizza
    : /سالاد|کاسه|سیب زمینی/.test(name) ? Salad
    : /لاته|چای|قهوه|لیموناد|نوشیدنی|اسموتی/.test(name) ? Coffee
    : Utensils

  return (
    <div className="menu-item-image-fallback vegan-image-fallback">
      {import.meta.env.VITE_MENU_ONLY === 'true' ? (
        <Icon size={size * 1.6} strokeWidth={1.25} aria-hidden="true" />
      ) : (
        <>
          <ImageOff size={size} />
          <span>تصویر موجود نیست</span>
        </>
      )}
    </div>
  )
}
