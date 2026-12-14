import { useEffect, useState } from 'react'

import Input from '../../../shared/components/ui/Input.jsx'
import PageHeader from '../../../shared/components/ui/PageHeader.jsx'

import MenuCategoryFilter from '../components/MenuCategoryFilter.jsx'
import MenuItemCard from '../components/MenuItemCard.jsx'

import { getPublicMenu } from '../services/catalogService.js'

const ALL_CATEGORY = {
  id: 'all',
  name: 'همه',
  iconKey: 'utensils',
}

export default function MenuPage() {
  const [menu, setMenu] = useState({
    categories: [],
    items: [],
  })

  const [selectedCategory, setSelectedCategory] = useState('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)

  useEffect(() => {
    let cancelled = false

    getPublicMenu()
      .then((data) => {
        if (!cancelled) {
          setMenu(data)
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError(true)
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false)
        }
      })

    return () => {
      cancelled = true
    }
  }, [])

  const categories = [ALL_CATEGORY, ...menu.categories]

  const normalizedQuery = searchQuery.trim().toLocaleLowerCase('fa-IR')

  const filteredItems = menu.items.filter((item) => {
    const matchesCategory =
      selectedCategory === 'all' ||
      item.categoryId === selectedCategory

    const searchableText =
      `${item.name} ${item.description}`.toLocaleLowerCase('fa-IR')

    const matchesSearch =
      normalizedQuery === '' ||
      searchableText.includes(normalizedQuery)

    return matchesCategory && matchesSearch
  })

  return (
    <section className="menu-page">
      <PageHeader
        title="منوی رستوران"
        description="غذای مورد علاقه‌ات را پیدا کن."
      />

      {error ? (
        <p role="alert">دریافت منو با خطا مواجه شد.</p>
      ) : (
        <>
          <div className="menu-search">
            <Input
              label="جست‌وجوی غذا"
              type="search"
              placeholder="نام غذا یا توضیحات آن..."
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
            />
          </div>

          <MenuCategoryFilter
            categories={categories}
            selectedCategory={selectedCategory}
            onCategoryChange={setSelectedCategory}
          />

          <div className="menu-items" aria-busy={loading}>
            {loading ? (
              <p>در حال دریافت منو...</p>
            ) : filteredItems.length > 0 ? (
              filteredItems.map((item) => (
                <MenuItemCard key={item.id} item={item} />
              ))
            ) : (
              <p>غذایی با این مشخصات پیدا نشد.</p>
            )}
          </div>
        </>
      )}
    </section>
  )
}