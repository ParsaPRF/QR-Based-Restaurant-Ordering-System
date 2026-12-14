import CategoryIcon from './CategoryIcon.jsx'

export default function MenuCategoryFilter({
  categories,
  selectedCategory,
  onCategoryChange,
}) {
  return (
    <nav
      className="menu-category-filter"
      aria-label="دسته‌بندی غذاها"
    >
      {categories.map((category) => {
        const isActive = selectedCategory === category.id

        return (
          <button
            key={category.id}
            type="button"
            className={`menu-category-button ${
              isActive ? 'is-active' : ''
            }`}
            aria-pressed={isActive}
            onClick={() => onCategoryChange(category.id)}
          >
            <CategoryIcon iconKey={category.iconKey} />

            <span>{category.name}</span>
          </button>
        )
      })}
    </nav>
  )
}