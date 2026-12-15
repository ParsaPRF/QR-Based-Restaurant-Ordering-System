import {
  CakeSlice,
  Carrot,
  Coffee,
  Leaf,
  Pizza,
  Salad,
  Soup,
  Utensils,
} from 'lucide-react'

const categoryIcons = {
  utensils: Utensils,
  coffee: Coffee,
  pizza: Pizza,
  salad: Salad,
  leaf: Leaf,
  carrot: Carrot,
  soup: Soup,
  dessert: CakeSlice,
}

export default function CategoryIcon({
  iconKey,
  size = 17,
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
