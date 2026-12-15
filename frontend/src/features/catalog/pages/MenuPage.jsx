import { useEffect, useRef, useState } from 'react'
import { Leaf, Recycle, Sprout } from 'lucide-react'

import MenuCategoryFilter from '../components/MenuCategoryFilter.jsx'
import MenuItemCard from '../components/MenuItemCard.jsx'
import { getPublicMenu } from '../services/catalogService.js'
import { Search } from 'lucide-react'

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

  function scrollToMenu() {
    document.getElementById('menuSection')?.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
    })
  }

  return (
    <section className="menu-page">
      <p className="vegan-eyebrow">طبیعی بخور، پرانرژی زندگی کن</p>

      <section className="vegan-hero" aria-labelledby="vegan-hero-title">
        <span className="vegan-hero__tag">
          <Leaf size={14} />
          ۱۰۰٪ گیاهی و تازه
        </span>

        <div className="vegan-hero__copy">
          <span>طعم خوبِ انتخاب سبز</span>
          <h1 id="vegan-hero-title">
            هر روز، یک
            <br />
            انتخاب سبزتر
          </h1>
          <p>
            غذاهای خوش‌رنگ و خوش‌طعم، با مواد اولیه تازه و عشق به طبیعت.
          </p>
          <button
            type="button"
            className="vegan-hero__button"
            onClick={scrollToMenu}
          >
            دیدن منوی امروز
            <span aria-hidden="true">←</span>
          </button>
        </div>
      </section>

      <div className="vegan-perks" aria-label="ویژگی‌های رستوران">
        <div className="vegan-perk">
          <Sprout size={19} />
          <span>مواد اولیه تازه</span>
        </div>
        <div className="vegan-perk">
          <Leaf size={19} />
          <span>کاملاً گیاهی</span>
        </div>
        <div className="vegan-perk">
          <Recycle size={19} />
          <span>دوستدار طبیعت</span>
        </div>
      </div>

      <section
        id="menuSection"
        className="vegan-menu-section"
        aria-labelledby="menu-title"
      >
        <div className="vegan-section-heading">
          <div>
            <h2 id="menu-title">منوی سبز ما</h2>
            <p>یه انتخاب خوشمزه منتظرته</p>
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
              در حال آماده‌کردن منوی سبز...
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
        با عشق به زمین و حال خوب تو
        <Leaf size={13} aria-hidden="true" />
      </p>
    </section>
  )
}
