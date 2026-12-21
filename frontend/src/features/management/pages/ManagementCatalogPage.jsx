import { useEffect, useRef, useState } from 'react'
import {
  AlertCircle,
  Check,
  CircleOff,
  ImagePlus,
  Layers3,
  LoaderCircle,
  Pencil,
  Plus,
  Puzzle,
  RefreshCw,
  Search,
  Tags,
  Utensils,
  X,
} from 'lucide-react'

import {
  createManagementAddon,
  createManagementCategory,
  createManagementMenuItem,
  getManagementAddons,
  getManagementCategories,
  getManagementMenuItems,
  updateManagementAddon,
  updateManagementCategory,
  updateManagementMenuItem,
} from '../services/catalogManagementService.js'
import '../layouts/catalog-management.css'

const numberFormat = new Intl.NumberFormat('fa-IR')
const iconOptions = [
  { value: 'utensils', label: 'غذا' },
  { value: 'pizza', label: 'پیتزا' },
  { value: 'coffee', label: 'نوشیدنی' },
  { value: 'salad', label: 'سالاد' },
]

function formatPrice(value) {
  return `${numberFormat.format(Number(value || 0))} تومان`
}

function getItemFormData(values) {
  const data = new FormData()
  data.append('category_id', String(values.category_id))
  data.append('name', values.name.trim())
  data.append('description', values.description.trim())
  data.append('price', values.price)
  data.append('is_available', String(values.is_available))
  data.append('sort_order', String(values.sort_order || 0))
  if (values.image) data.append('image', values.image)
  data.append('addon_links', JSON.stringify(values.addon_links || []))
  return data
}

function ItemDialog({ item, categories, addons, onClose, onSave, onManageAddons, saving }) {
  const [name, setName] = useState(item?.name || '')
  const [categoryId, setCategoryId] = useState(String(item?.category_id || categories[0]?.id || ''))
  const [price, setPrice] = useState(item?.price || '')
  const [description, setDescription] = useState(item?.description || '')
  const [available, setAvailable] = useState(item?.is_available ?? true)
  const [sortOrder, setSortOrder] = useState(String(item?.sort_order ?? 0))
  const [image, setImage] = useState(null)
  const [preview, setPreview] = useState(item?.image_url || '')
  const previewObjectUrlRef = useRef(null)
  const [formError, setFormError] = useState('')
  const [addonConfig, setAddonConfig] = useState(() => Object.fromEntries(
    (item?.addons || []).map((link, index) => [String(link.id), {
      selected: link.is_available === true,
      price: String(link.price ?? ''),
      sort_order: Number(link.sort_order ?? index),
    }]),
  ))

  useEffect(() => () => {
    if (previewObjectUrlRef.current) {
      URL.revokeObjectURL(previewObjectUrlRef.current)
      previewObjectUrlRef.current = null
    }
  }, [])

  function handleImageChange(event) {
    const nextImage = event.target.files?.[0] || null

    if (previewObjectUrlRef.current) {
      URL.revokeObjectURL(previewObjectUrlRef.current)
      previewObjectUrlRef.current = null
    }

    if (nextImage) {
      previewObjectUrlRef.current = URL.createObjectURL(nextImage)
    }

    setImage(nextImage)
    setPreview(previewObjectUrlRef.current || item?.image_url || '')
  }

  function toggleAddon(addonId, selected) {
    setAddonConfig(current => ({
      ...current,
      [String(addonId)]: {
        selected,
        price: current[String(addonId)]?.price ?? '',
        sort_order: current[String(addonId)]?.sort_order ?? (
          Math.max(-1, ...Object.values(current).map(config => Number(config.sort_order) || 0)) + 1
        ),
      },
    }))
  }

  function updateAddonPrice(addonId, priceValue) {
    setAddonConfig(current => ({
      ...current,
      [String(addonId)]: {
        selected: current[String(addonId)]?.selected === true,
        price: priceValue,
        sort_order: current[String(addonId)]?.sort_order ?? 0,
      },
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setFormError('')

    if (!name.trim() || !categoryId || price === '' || !Number.isFinite(Number(price)) || Number(price) < 0) {
      setFormError('نام، دسته‌بندی و قیمت معتبر را وارد کن.')
      return
    }

    const selectedAddons = addons
      .filter(addon => addonConfig[String(addon.id)]?.selected)
      .map(addon => {
        const config = addonConfig[String(addon.id)]
        return {
          addon_id: Number(addon.id),
          price: String(Number(config.price)),
          is_available: true,
          sort_order: Number(config.sort_order) || 0,
        }
      })
      .sort((first, second) => first.sort_order - second.sort_order)

    const hasInvalidAddonPrice = addons.some(addon => {
      const config = addonConfig[String(addon.id)]
      return config?.selected && (
        config.price === '' ||
        !Number.isFinite(Number(config.price)) ||
        Number(config.price) < 0
      )
    })
    if (hasInvalidAddonPrice) {
      setFormError('برای هر افزودنی انتخاب‌شده، قیمت معتبر و غیرمنفی وارد کن.')
      return
    }

    await onSave({
      category_id: categoryId,
      name,
      price: String(Number(price)),
      description,
      is_available: available,
      sort_order: sortOrder,
      image,
      addon_links: selectedAddons,
    }, setFormError)
  }

  return (
    <div className="catalog-dialog-backdrop">
      <section className="catalog-dialog" role="dialog" aria-modal="true" aria-labelledby="catalog-item-dialog-title">
        <header className="catalog-dialog__header">
          <div>
            <span className="catalog-eyebrow">MENU ITEM</span>
            <h2 id="catalog-item-dialog-title">{item ? 'ویرایش غذا' : 'افزودن غذای جدید'}</h2>
          </div>
          <button className="catalog-icon-button" type="button" onClick={onClose} aria-label="بستن">
            <X size={19} />
          </button>
        </header>

        <form className="catalog-form" onSubmit={handleSubmit}>
          <div className="catalog-form__image-row">
            <div className="catalog-image-preview">
              {preview ? <img src={preview} alt="پیش‌نمایش تصویر غذا" /> : <ImagePlus size={28} />}
            </div>
            <label className="catalog-upload-button">
              <ImagePlus size={16} />
              انتخاب تصویر
              <input type="file" accept="image/*" onChange={handleImageChange} />
            </label>
            <span className="catalog-form__hint">تصویر جدید جایگزین تصویر فعلی می‌شود.</span>
          </div>

          <div className="catalog-form__grid">
            <label className="catalog-field">
              <span>نام غذا</span>
              <input autoFocus maxLength={150} value={name} onChange={event => setName(event.target.value)} placeholder="مثلاً برگر چغندر" required />
            </label>
            <label className="catalog-field">
              <span>دسته‌بندی</span>
              <select value={categoryId} onChange={event => setCategoryId(event.target.value)} required>
                <option value="">انتخاب دسته‌بندی</option>
                {categories.map(category => (
                  <option key={category.id} value={category.id}>
                    {category.name}{!category.is_active ? ' (غیرفعال)' : ''}
                  </option>
                ))}
              </select>
            </label>
            <label className="catalog-field">
              <span>قیمت (تومان)</span>
              <input inputMode="numeric" type="number" min="0" step="1" value={price} onChange={event => setPrice(event.target.value)} placeholder="۲۸۵۰۰۰" required />
            </label>
            <label className="catalog-field">
              <span>ترتیب نمایش</span>
              <input inputMode="numeric" type="number" min="0" step="1" value={sortOrder} onChange={event => setSortOrder(event.target.value)} />
            </label>
            <label className="catalog-field catalog-field--wide">
              <span>توضیحات</span>
              <textarea rows={3} value={description} onChange={event => setDescription(event.target.value)} placeholder="توضیح کوتاهی درباره ترکیبات و طعم غذا..." />
            </label>
          </div>

          <section className="catalog-addon-selector" aria-labelledby="catalog-item-addons-heading">
            <div className="catalog-addon-selector__heading">
              <div>
                <strong id="catalog-item-addons-heading">افزودنی‌های این غذا</strong>
                <small>قیمت هر افزودنی برای همین غذا تعیین می‌شود و به‌ازای هر پرس محاسبه خواهد شد.</small>
              </div>
              {addons.length > 0 && <span>{numberFormat.format(addons.filter(addon => addonConfig[String(addon.id)]?.selected).length)} انتخاب‌شده</span>}
            </div>
            {addons.length === 0 ? (
              <div className="catalog-addon-empty">
                <span>هنوز افزودنی‌ای تعریف نشده است.</span>
                <button type="button" className="catalog-button catalog-button--quiet" onClick={onManageAddons}>رفتن به مدیریت افزودنی‌ها</button>
              </div>
            ) : (
              <div className="catalog-addon-options">
                {addons.map(addon => {
                  const config = addonConfig[String(addon.id)] || { selected: false, price: '', sort_order: 0 }
                  return (
                    <article className={`catalog-addon-option ${config.selected ? 'is-selected' : ''}`} key={addon.id}>
                      <label className="catalog-addon-option__select">
                        <input
                          type="checkbox"
                          checked={config.selected === true}
                          onChange={event => toggleAddon(addon.id, event.target.checked)}
                        />
                        <span>
                          <strong>{addon.name}</strong>
                          <small>{addon.description || 'بدون توضیحات'}{!addon.is_active ? ' · افزودنی غیرفعال است' : ''}</small>
                        </span>
                      </label>
                      <label className="catalog-addon-option__price">
                        <span>قیمت برای این غذا (تومان)</span>
                        <input
                          type="number"
                          min="0"
                          step="1"
                          inputMode="numeric"
                          value={config.price}
                          disabled={!config.selected}
                          onChange={event => updateAddonPrice(addon.id, event.target.value)}
                          placeholder="۰"
                        />
                      </label>
                    </article>
                  )
                })}
              </div>
            )}
          </section>

          <label className="catalog-switch-row">
            <span>
              <strong>در دسترس مشتریان</strong>
              <small>غذای غیرفعال در منوی عمومی نمایش داده نمی‌شود.</small>
            </span>
            <input type="checkbox" checked={available} onChange={event => setAvailable(event.target.checked)} />
          </label>

          {item && (
            <div className="catalog-related-readonly">
              <strong>مواد اولیه</strong>
              <span>{item.ingredients?.length || 0} ماده اولیه ثبت‌شده</span>
              <small>مدیریت مواد اولیه در بخش جداگانه‌ای انجام می‌شود.</small>
            </div>
          )}

          {formError && <p className="catalog-form-error" role="alert"><AlertCircle size={16} />{formError}</p>}

          <footer className="catalog-dialog__footer">
            <button type="button" className="catalog-button catalog-button--quiet" onClick={onClose} disabled={saving}>انصراف</button>
            <button type="submit" className="catalog-button" disabled={saving || categories.length === 0}>
              {saving ? <LoaderCircle className="catalog-spin" size={16} /> : <Check size={16} />}
              {saving ? 'در حال ذخیره...' : 'ذخیره غذا'}
            </button>
          </footer>
        </form>
      </section>
    </div>
  )
}

function CategoryDialog({ category, onClose, onSave, saving }) {
  const [name, setName] = useState(category?.name || '')
  const [slug, setSlug] = useState(category?.slug || '')
  const [icon, setIcon] = useState(category?.icon || 'utensils')
  const [active, setActive] = useState(category?.is_active ?? true)
  const [sortOrder, setSortOrder] = useState(String(category?.sort_order ?? 0))
  const [formError, setFormError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setFormError('')
    if (!name.trim()) {
      setFormError('نام دسته‌بندی را وارد کن.')
      return
    }
    await onSave({
      name: name.trim(),
      slug: slug.trim(),
      icon,
      is_active: active,
      sort_order: Number(sortOrder || 0),
    }, setFormError)
  }

  return (
    <div className="catalog-dialog-backdrop">
      <section className="catalog-dialog catalog-dialog--narrow" role="dialog" aria-modal="true" aria-labelledby="catalog-category-dialog-title">
        <header className="catalog-dialog__header">
          <div>
            <span className="catalog-eyebrow">MENU CATEGORY</span>
            <h2 id="catalog-category-dialog-title">{category ? 'ویرایش دسته‌بندی' : 'دسته‌بندی جدید'}</h2>
          </div>
          <button className="catalog-icon-button" type="button" onClick={onClose} aria-label="بستن"><X size={19} /></button>
        </header>
        <form className="catalog-form" onSubmit={handleSubmit}>
          <label className="catalog-field"><span>نام دسته‌بندی</span><input autoFocus maxLength={100} value={name} onChange={event => setName(event.target.value)} required /></label>
          <label className="catalog-field"><span>شناسه انگلیسی (اختیاری)</span><input maxLength={100} value={slug} onChange={event => setSlug(event.target.value)} placeholder="burgers" dir="ltr" /><small>در صورت خالی بودن، سرور شناسه را تولید می‌کند.</small></label>
          <div className="catalog-form__grid">
            <label className="catalog-field"><span>نماد</span><select value={icon} onChange={event => setIcon(event.target.value)}>{iconOptions.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}</select></label>
            <label className="catalog-field"><span>ترتیب نمایش</span><input type="number" min="0" value={sortOrder} onChange={event => setSortOrder(event.target.value)} /></label>
          </div>
          <label className="catalog-switch-row"><span><strong>دسته‌بندی فعال</strong><small>دسته‌بندی غیرفعال در منوی مشتری نمایش داده نمی‌شود.</small></span><input type="checkbox" checked={active} onChange={event => setActive(event.target.checked)} /></label>
          {formError && <p className="catalog-form-error" role="alert"><AlertCircle size={16} />{formError}</p>}
          <footer className="catalog-dialog__footer">
            <button type="button" className="catalog-button catalog-button--quiet" onClick={onClose} disabled={saving}>انصراف</button>
            <button type="submit" className="catalog-button" disabled={saving}>{saving ? <LoaderCircle className="catalog-spin" size={16} /> : <Check size={16} />}{saving ? 'در حال ذخیره...' : 'ذخیره دسته‌بندی'}</button>
          </footer>
        </form>
      </section>
    </div>
  )
}


function AddonDialog({ addon, onClose, onSave, saving }) {
  const [name, setName] = useState(addon?.name || '')
  const [description, setDescription] = useState(addon?.description || '')
  const [active, setActive] = useState(addon?.is_active ?? true)
  const [formError, setFormError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setFormError('')
    if (!name.trim()) {
      setFormError('نام افزودنی را وارد کن.')
      return
    }
    await onSave({
      name: name.trim(),
      description: description.trim(),
      is_active: active,
    }, setFormError)
  }

  return (
    <div className="catalog-dialog-backdrop">
      <section className="catalog-dialog catalog-dialog--narrow" role="dialog" aria-modal="true" aria-labelledby="catalog-addon-dialog-title">
        <header className="catalog-dialog__header">
          <div>
            <span className="catalog-eyebrow">MENU ADDON</span>
            <h2 id="catalog-addon-dialog-title">{addon ? 'ویرایش افزودنی' : 'افزودنی جدید'}</h2>
          </div>
          <button className="catalog-icon-button" type="button" onClick={onClose} aria-label="بستن"><X size={19} /></button>
        </header>
        <form className="catalog-form" onSubmit={handleSubmit}>
          <label className="catalog-field">
            <span>نام افزودنی</span>
            <input autoFocus maxLength={100} value={name} onChange={event => setName(event.target.value)} placeholder="مثلاً پنیر گیاهی" required />
          </label>
          <label className="catalog-field">
            <span>توضیحات</span>
            <textarea rows={3} maxLength={2000} value={description} onChange={event => setDescription(event.target.value)} placeholder="توضیح کوتاه درباره افزودنی..." />
          </label>
          <label className="catalog-switch-row">
            <span>
              <strong>افزودنی فعال</strong>
              <small>افزودنی غیرفعال از گزینه‌های قابل سفارش مشتریان پنهان می‌شود.</small>
            </span>
            <input type="checkbox" checked={active} onChange={event => setActive(event.target.checked)} />
          </label>
          <p className="catalog-form-hint">قیمت در این فرم ثبت نمی‌شود؛ قیمت افزودنی برای هر غذا به‌صورت جداگانه تعیین می‌شود.</p>
          {formError && <p className="catalog-form-error" role="alert"><AlertCircle size={16} />{formError}</p>}
          <footer className="catalog-dialog__footer">
            <button type="button" className="catalog-button catalog-button--quiet" onClick={onClose} disabled={saving}>انصراف</button>
            <button type="submit" className="catalog-button" disabled={saving}>
              {saving ? <LoaderCircle className="catalog-spin" size={16} /> : <Check size={16} />}
              {saving ? 'در حال ذخیره...' : 'ذخیره افزودنی'}
            </button>
          </footer>
        </form>
      </section>
    </div>
  )
}

export default function ManagementCatalogPage() {
  const [items, setItems] = useState([])
  const [categories, setCategories] = useState([])
  const [addons, setAddons] = useState([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [reloadKey, setReloadKey] = useState(0)
  const [tab, setTab] = useState('items')
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [availabilityFilter, setAvailabilityFilter] = useState('')
  const [itemDialog, setItemDialog] = useState(null)
  const [categoryDialog, setCategoryDialog] = useState(null)
  const [addonDialog, setAddonDialog] = useState(null)

  useEffect(() => {
    const timer = window.setTimeout(() => setSearch(searchInput.trim()), 250)
    return () => window.clearTimeout(timer)
  }, [searchInput])

  useEffect(() => {
    let cancelled = false

    Promise.all([
      getManagementMenuItems({
        search,
        category_id: categoryFilter,
        is_available: availabilityFilter,
      }),
      getManagementCategories(),
      getManagementAddons(),
    ])
      .then(([menuItems, menuCategories, menuAddons]) => {
        if (cancelled) return
        setItems(menuItems)
        setCategories(menuCategories)
        setAddons(menuAddons)
      })
      .catch(requestError => {
        if (cancelled) return
        setError(requestError.message || 'دریافت اطلاعات منو ناموفق بود.')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => { cancelled = true }
  }, [search, categoryFilter, availabilityFilter, reloadKey])

  function refreshCatalog() {
    setLoading(true)
    setError('')
    setReloadKey(value => value + 1)
  }

  function handleSearchInputChange(event) {
    setLoading(true)
    setError('')
    setSearchInput(event.target.value)
  }

  function handleCategoryFilterChange(event) {
    setLoading(true)
    setError('')
    setCategoryFilter(event.target.value)
  }

  function handleAvailabilityFilterChange(event) {
    setLoading(true)
    setError('')
    setAvailabilityFilter(event.target.value)
  }

  async function saveItem(values, setFormError) {
    setSaving(true)
    try {
      const formData = getItemFormData(values)
      if (itemDialog.item) {
        await updateManagementMenuItem(itemDialog.item.id, formData)
        setNotice('اطلاعات غذا با موفقیت به‌روزرسانی شد.')
      } else {
        await createManagementMenuItem(formData)
        setNotice('غذای جدید با موفقیت ثبت شد.')
      }
      setItemDialog(null)
      setLoading(true)
      setReloadKey(value => value + 1)
    } catch (saveError) {
      setFormError(saveError.message || 'ذخیره غذا ناموفق بود.')
    } finally {
      setSaving(false)
    }
  }

  async function saveCategory(values, setFormError) {
    setSaving(true)
    try {
      if (categoryDialog.category) {
        await updateManagementCategory(categoryDialog.category.id, values)
        setNotice('دسته‌بندی با موفقیت به‌روزرسانی شد.')
      } else {
        await createManagementCategory(values)
        setNotice('دسته‌بندی جدید با موفقیت ثبت شد.')
      }
      setCategoryDialog(null)
      setLoading(true)
      setReloadKey(value => value + 1)
    } catch (saveError) {
      setFormError(saveError.message || 'ذخیره دسته‌بندی ناموفق بود.')
    } finally {
      setSaving(false)
    }
  }

  async function saveAddon(values, setFormError) {
    setSaving(true)
    try {
      if (addonDialog.addon) {
        await updateManagementAddon(addonDialog.addon.id, values)
        setNotice('اطلاعات افزودنی با موفقیت به‌روزرسانی شد.')
      } else {
        await createManagementAddon(values)
        setNotice('افزودنی جدید با موفقیت ثبت شد.')
      }
      setAddonDialog(null)
      setLoading(true)
      setReloadKey(value => value + 1)
    } catch (saveError) {
      setFormError(saveError.message || 'ذخیره افزودنی ناموفق بود.')
    } finally {
      setSaving(false)
    }
  }

  async function toggleAddon(addon) {
    setLoading(true)
    setError('')
    try {
      await updateManagementAddon(addon.id, { is_active: !addon.is_active })
      setNotice(addon.is_active ? 'افزودنی غیرفعال شد و از منوی مشتری پنهان می‌شود.' : 'افزودنی فعال شد.')
      setReloadKey(value => value + 1)
    } catch (toggleError) {
      setLoading(false)
      setError(toggleError.message || 'تغییر وضعیت افزودنی ناموفق بود.')
    }
  }

  async function toggleItemAvailability(item) {
    setLoading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('is_available', String(!item.is_available))
      await updateManagementMenuItem(item.id, formData)
      setNotice(item.is_available ? 'غذا از منوی مشتریان خارج شد.' : 'غذا در منوی مشتریان فعال شد.')
      setReloadKey(value => value + 1)
    } catch (toggleError) {
      setLoading(false)
      setError(toggleError.message || 'تغییر وضعیت غذا ناموفق بود.')
    }
  }

  async function toggleCategory(category) {
    setLoading(true)
    setError('')
    try {
      await updateManagementCategory(category.id, { is_active: !category.is_active })
      setNotice(category.is_active ? 'دسته‌بندی غیرفعال شد.' : 'دسته‌بندی فعال شد.')
      setReloadKey(value => value + 1)
    } catch (toggleError) {
      setLoading(false)
      setError(toggleError.message || 'تغییر وضعیت دسته‌بندی ناموفق بود.')
    }
  }

  const activeItemCount = items.filter(item => item.is_available).length
  const activeCategoryCount = categories.filter(category => category.is_active).length
  const activeAddonCount = addons.filter(addon => addon.is_active).length

  return (
    <div className="catalog-admin">
      <header className="catalog-admin__heading">
        <div>
          <span className="catalog-eyebrow">GAIA ROOTS · CATALOG</span>
          <h1>مدیریت منو</h1>
          <p>غذاها، دسته‌بندی‌ها، افزودنی‌ها و وضعیت نمایش منوی مشتریان را مدیریت کن.</p>
        </div>
        <button className="catalog-button" type="button" onClick={refreshCatalog} disabled={loading}>
          <RefreshCw size={16} className={loading ? 'catalog-spin' : ''} /> بروزرسانی
        </button>
      </header>

      <div className="catalog-summary-grid">
        <article className="catalog-summary-card"><span>کل غذاها</span><strong>{numberFormat.format(items.length)}</strong><small>نتایج فیلتر فعلی</small></article>
        <article className="catalog-summary-card"><span>غذاهای قابل سفارش</span><strong>{numberFormat.format(activeItemCount)}</strong><small>در فهرست فعلی</small></article>
        <article className="catalog-summary-card"><span>دسته‌بندی‌های فعال</span><strong>{numberFormat.format(activeCategoryCount)}</strong><small>از {numberFormat.format(categories.length)} دسته‌بندی</small></article>
        <article className="catalog-summary-card"><span>افزودنی‌های فعال</span><strong>{numberFormat.format(activeAddonCount)}</strong><small>از {numberFormat.format(addons.length)} افزودنی</small></article>
      </div>

      <div className="catalog-admin__tabs" role="tablist" aria-label="بخش‌های مدیریت منو">
        <button type="button" role="tab" aria-selected={tab === 'items'} className={tab === 'items' ? 'is-active' : ''} onClick={() => setTab('items')}><Utensils size={16} /> غذاها</button>
        <button type="button" role="tab" aria-selected={tab === 'categories'} className={tab === 'categories' ? 'is-active' : ''} onClick={() => setTab('categories')}><Layers3 size={16} /> دسته‌بندی‌ها</button>
        <button type="button" role="tab" aria-selected={tab === 'addons'} className={tab === 'addons' ? 'is-active' : ''} onClick={() => setTab('addons')}><Puzzle size={16} /> افزودنی‌ها</button>
      </div>

      {notice && <div className="catalog-notice" role="status"><Check size={16} />{notice}<button type="button" onClick={() => setNotice('')} aria-label="بستن پیام"><X size={15} /></button></div>}
      {error && <div className="catalog-error" role="alert"><AlertCircle size={17} />{error}<button type="button" onClick={refreshCatalog}>تلاش مجدد</button></div>}

      {tab === 'items' ? (
        <section className="catalog-panel" aria-labelledby="catalog-items-heading">
          <div className="catalog-panel__heading">
            <div><span className="catalog-eyebrow">PRODUCTS</span><h2 id="catalog-items-heading">فهرست غذاها</h2></div>
            <button className="catalog-button" type="button" onClick={() => setItemDialog({ item: null })} disabled={categories.length === 0}><Plus size={17} /> افزودن غذا</button>
          </div>

          <div className="catalog-filters">
            <label className="catalog-search"><Search size={17} /><input type="search" placeholder="جست‌وجوی نام، توضیحات یا دسته‌بندی..." value={searchInput} onChange={handleSearchInputChange} /></label>
            <label className="catalog-filter-field"><span>دسته‌بندی</span><select value={categoryFilter} onChange={handleCategoryFilterChange}><option value="">همه دسته‌ها</option>{categories.map(category => <option key={category.id} value={category.id}>{category.name}</option>)}</select></label>
            <label className="catalog-filter-field"><span>وضعیت</span><select value={availabilityFilter} onChange={handleAvailabilityFilterChange}><option value="">همه وضعیت‌ها</option><option value="true">قابل سفارش</option><option value="false">غیرفعال</option></select></label>
          </div>

          {categories.length === 0 && !loading && <div className="catalog-empty"><Tags size={25} /><strong>ابتدا یک دسته‌بندی بساز</strong><span>برای ثبت غذا، حداقل یک دسته‌بندی فعال یا غیرفعال لازم است.</span><button type="button" className="catalog-button" onClick={() => { setTab('categories'); setCategoryDialog({ category: null }) }}><Plus size={16} /> ساخت دسته‌بندی</button></div>}

          {loading ? <div className="catalog-loading"><LoaderCircle className="catalog-spin" size={22} /> در حال دریافت منو...</div> : items.length === 0 && categories.length > 0 ? (
            <div className="catalog-empty"><Utensils size={25} /><strong>غذایی پیدا نشد</strong><span>فیلترها را تغییر بده یا یک غذای جدید اضافه کن.</span></div>
          ) : items.length > 0 ? (
            <div className="catalog-table-wrap">
              <table className="catalog-table">
                <thead><tr><th>محصول</th><th>دسته‌بندی</th><th>قیمت</th><th>وضعیت</th><th>اطلاعات</th><th><span className="sr-only">عملیات</span></th></tr></thead>
                <tbody>
                  {items.map(item => (
                    <tr key={item.id}>
                      <td><div className="catalog-product-cell"><div className="catalog-product-image">{item.image_url ? <img src={item.image_url} alt="" loading="lazy" /> : <ImagePlus size={18} />}</div><div><strong>{item.name}</strong><small>{item.description || 'بدون توضیحات'}</small></div></div></td>
                      <td>{item.category_name}</td>
                      <td className="catalog-price">{formatPrice(item.price)}</td>
                      <td><span className={`catalog-pill ${item.is_available ? 'is-active' : 'is-inactive'}`}>{item.is_available ? 'قابل سفارش' : 'غیرفعال'}</span></td>
                      <td><span className="catalog-counts">{numberFormat.format(item.ingredients?.length || 0)} مواد · {numberFormat.format(item.addons?.filter(addon => addon.is_available).length || 0)} اتصال فعال</span></td>
                      <td><div className="catalog-row-actions"><button type="button" className="catalog-icon-button" onClick={() => setItemDialog({ item })} aria-label={`ویرایش ${item.name}`} title="ویرایش"><Pencil size={16} /></button><button type="button" className={`catalog-icon-button ${item.is_available ? 'is-danger' : 'is-positive'}`} onClick={() => toggleItemAvailability(item)} aria-label={item.is_available ? 'غیرفعال کردن غذا' : 'فعال کردن غذا'} title={item.is_available ? 'غیرفعال کردن' : 'فعال کردن'}>{item.is_available ? <CircleOff size={16} /> : <Check size={16} />}</button></div></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : null}
          <p className="catalog-footnote">غذاهای غیرفعال از منوی عمومی مشتریان پنهان می‌شوند؛ حذف فیزیکی در این پنل ارائه نشده است.</p>
        </section>
      ) : tab === 'categories' ? (
        <section className="catalog-panel" aria-labelledby="catalog-categories-heading">
          <div className="catalog-panel__heading">
            <div><span className="catalog-eyebrow">CATEGORIES</span><h2 id="catalog-categories-heading">دسته‌بندی‌های منو</h2></div>
            <button className="catalog-button" type="button" onClick={() => setCategoryDialog({ category: null })}><Plus size={17} /> دسته‌بندی جدید</button>
          </div>
          {loading ? <div className="catalog-loading"><LoaderCircle className="catalog-spin" size={22} /> در حال دریافت دسته‌بندی‌ها...</div> : categories.length === 0 ? (
            <div className="catalog-empty"><Layers3 size={25} /><strong>هنوز دسته‌بندی‌ای ثبت نشده است</strong><span>برای شروع، اولین دسته‌بندی منو را ایجاد کن.</span></div>
          ) : (
            <div className="catalog-category-grid">
              {categories.map(category => (
                <article className="catalog-category-card" key={category.id}>
                  <div className="catalog-category-card__icon"><Tags size={20} /></div>
                  <div className="catalog-category-card__body"><strong>{category.name}</strong><small>{category.slug || 'بدون شناسه'}</small><span className={`catalog-pill ${category.is_active ? 'is-active' : 'is-inactive'}`}>{category.is_active ? 'فعال' : 'غیرفعال'}</span></div>
                  <div className="catalog-row-actions"><button type="button" className="catalog-icon-button" onClick={() => setCategoryDialog({ category })} aria-label={`ویرایش ${category.name}`} title="ویرایش"><Pencil size={16} /></button><button type="button" className={`catalog-icon-button ${category.is_active ? 'is-danger' : 'is-positive'}`} onClick={() => toggleCategory(category)} aria-label={category.is_active ? 'غیرفعال کردن دسته‌بندی' : 'فعال کردن دسته‌بندی'} title={category.is_active ? 'غیرفعال کردن' : 'فعال کردن'}>{category.is_active ? <CircleOff size={16} /> : <Check size={16} />}</button></div>
                </article>
              ))}
            </div>
          )}
          <p className="catalog-footnote">دسته‌بندی دارای محصول قابل حذف نیست؛ برای پنهان‌کردن آن، وضعیت را غیرفعال کن.</p>
        </section>
      ) : (
        <section className="catalog-panel" aria-labelledby="catalog-addons-heading">
          <div className="catalog-panel__heading">
            <div><span className="catalog-eyebrow">ADDONS</span><h2 id="catalog-addons-heading">کتابخانه افزودنی‌ها</h2></div>
            <button className="catalog-button" type="button" onClick={() => setAddonDialog({ addon: null })}><Plus size={17} /> افزودنی جدید</button>
          </div>
          {loading ? <div className="catalog-loading"><LoaderCircle className="catalog-spin" size={22} /> در حال دریافت افزودنی‌ها...</div> : addons.length === 0 ? (
            <div className="catalog-empty"><Puzzle size={25} /><strong>هنوز افزودنی‌ای ثبت نشده است</strong><span>ابتدا افزودنی‌ها را تعریف کن؛ سپس در فرم هر غذا قیمت مخصوص همان غذا را تعیین کن.</span></div>
          ) : (
            <div className="catalog-table-wrap">
              <table className="catalog-table catalog-addon-table">
                <thead><tr><th>افزودنی</th><th>توضیحات</th><th>وضعیت</th><th><span className="sr-only">عملیات</span></th></tr></thead>
                <tbody>
                  {addons.map(addon => (
                    <tr key={addon.id}>
                      <td><strong className="catalog-addon-name">{addon.name}</strong></td>
                      <td className="catalog-addon-description">{addon.description || 'بدون توضیحات'}</td>
                      <td><span className={`catalog-pill ${addon.is_active ? 'is-active' : 'is-inactive'}`}>{addon.is_active ? 'فعال' : 'غیرفعال'}</span></td>
                      <td><div className="catalog-row-actions"><button type="button" className="catalog-icon-button" onClick={() => setAddonDialog({ addon })} aria-label={`ویرایش ${addon.name}`} title="ویرایش"><Pencil size={16} /></button><button type="button" className={`catalog-icon-button ${addon.is_active ? 'is-danger' : 'is-positive'}`} onClick={() => toggleAddon(addon)} aria-label={addon.is_active ? 'غیرفعال کردن افزودنی' : 'فعال کردن افزودنی'} title={addon.is_active ? 'غیرفعال کردن' : 'فعال کردن'}>{addon.is_active ? <CircleOff size={16} /> : <Check size={16} />}</button></div></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <p className="catalog-footnote">قیمت افزودنی در سطح هر غذا ثبت می‌شود. برای حفظ سفارش‌های قبلی، افزودنی‌ها حذف فیزیکی نمی‌شوند و فقط غیرفعال خواهند شد.</p>
        </section>
      )}

      {itemDialog && <ItemDialog item={itemDialog.item} categories={categories} addons={addons} onClose={() => setItemDialog(null)} onManageAddons={() => { setItemDialog(null); setTab('addons') }} onSave={saveItem} saving={saving} />}
      {categoryDialog && <CategoryDialog category={categoryDialog.category} onClose={() => setCategoryDialog(null)} onSave={saveCategory} saving={saving} />}
      {addonDialog && <AddonDialog addon={addonDialog.addon} onClose={() => setAddonDialog(null)} onSave={saveAddon} saving={saving} />}
    </div>
  )
}
