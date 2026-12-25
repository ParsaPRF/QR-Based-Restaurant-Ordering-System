import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router'
import { Search } from 'lucide-react'

import MenuCategoryFilter from '../components/MenuCategoryFilter.jsx'
import MenuItemCard from '../components/MenuItemCard.jsx'
import { getPublicMenu } from '../services/catalogService.js'
import GaiaHero from '../components/GaiaHero.jsx'
import GaiaAbout from '../components/GaiaAbout.jsx'

const ALL_CATEGORY = {
  id: 'all',
  name: 'همه غذاها',
  iconKey: 'leaf',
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
  const searchRef = useRef(null)
  const { hash, key } = useLocation()

  useLayoutEffect(() => {
    if (hash === '#menuSection') {
      document.getElementById('menuSection')?.scrollIntoView()
      return
    }
    if (hash !== '#menu-search') return

    const input = searchRef.current
    input.focus({ preventScroll: true })
    input.scrollIntoView({ block: 'center', behavior: 'instant' })
  }, [hash, key])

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

  const categories = [
    ALL_CATEGORY,
    ...menu.categories.filter((category) => category.id !== 'all'),
  ]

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
      <GaiaHero />
      <GaiaAbout />

      <section
        id="menuSection"
        className="vegan-menu-section"
        aria-labelledby="menu-title"
      >
        <div className="vegan-section-heading">
          <div>
            <h2 id="menu-title">منوی GAIA ROOTS</h2>
            <p>طعم‌های تازه و انتخاب‌های گیاهی</p>
          </div>
          <span className="vegan-section-heading__caption">
            {menu.items.length} انتخاب
          </span>
        </div>

        <label className="menu-search vegan-search">
          <span className="sr-only">جست‌وجوی غذا</span>
          <Search size={18} aria-hidden="true" />
          <input
            id="menu-search"
            ref={searchRef}
            type="search"
            placeholder="دنبال چه طعمی می‌گردی؟"
            autoComplete="off"
            value={searchQuery}
            onChange={(event) => setSearchQuery(event.target.value)}
          />
        </label>

        <MenuCategoryFilter
          categories={categories}
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
        />

        <div className="menu-items vegan-menu-grid" aria-busy={loading}>
          {error ? (
            <p className="vegan-menu-message" role="alert">
              دریافت منو با خطا مواجه شد. اتصال Backend را بررسی کن.
            </p>
          ) : loading ? (
            <p className="vegan-menu-message" role="status">
              در حال آماده‌کردن منو...
            </p>
          ) : filteredItems.length > 0 ? (
            filteredItems.map((item) => (
              <MenuItemCard key={item.id} item={item} />
            ))
          ) : (
            <p className="vegan-menu-message">
              غذایی با این مشخصات پیدا نشد.
            </p>
          )}
        </div>
      </section>

      <p className="vegan-footer-note">
        GOOD FOOD. DEEPER ROOTS.
      </p>
    </section>
  )
}
