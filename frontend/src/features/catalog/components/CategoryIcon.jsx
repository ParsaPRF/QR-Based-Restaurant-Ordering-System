import {
  Coffee,
  Pizza,
  Salad,
  Utensils,
} from 'lucide-react'

const categoryIcons = {
  utensils: Utensils,
  coffee: Coffee,
  pizza: Pizza,
  salad: Salad,
}

export default function CategoryIcon({
  iconKey,
  size = 18,
}) {
  const Icon = categoryIcons[iconKey] || Utensils

  return (
    <Icon
      size={size}
      aria-hidden="true"
      focusable="false"
    />
  )
}