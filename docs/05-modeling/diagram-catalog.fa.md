# فهرست نمودارها و راهنمای روابط

نمودارهای مخزن به‌صورت کد Mermaid داخل Markdown نگهداری می‌شوند. نمودارها برای توضیح‌اند و ممکن است مفهوم آینده را نیز نمایش دهند؛ برای تشخیص Schema موجود از پیشنهادها، ماتریس وضعیت پیاده‌سازی و Migrationهای Django را بررسی کن.

| حوزه | سند اصلی | کاربرد |
|---|---|---|
| معماری | `docs/04-architecture/architecture-overview.fa.md` | مؤلفه‌های Runtime و مرز ماژول‌ها |
| ساختار پروژه | `docs/04-architecture/project-structure.fa.md` | ساختار واقعی Repository و ماژول‌های آینده |
| نمای یکپارچه کلاس | `docs/05-modeling/class-diagrams.fa.md` | Entityهای اصلی موجود در برابر کلاس‌های مفهومی آینده |
| مدل دامنه | `docs/05-modeling/domain-model.fa.md` | Entityها و روابط فعلی |
| مواد اولیه و افزودنی‌ها | `docs/05-domain-model/catalog-ingredients-and-addons.fa.md` / `.en.md` | ترکیب مواد اولیه، MenuItemIngredient، MenuItemAddon و نمایش عمومی Catalog |
| ERD | `docs/05-modeling/erd.fa.md` | موجودیت‌های رابطه‌ای موجود و مدل‌های آینده |
| چرخه سفارش | `docs/05-modeling/status-lifecycle.fa.md` | وضعیت واقعی Order/OrderItem/Payment و لغو/Refund آینده |
| طراحی کلاس‌های مدیریت | `docs/05-modeling/management-class-design.fa.md` | کلاس‌های Dashboard، DTO و مرز APIهای Domain |
| طراحی پنل مدیریت | `docs/06-system-design/management-panel-design.fa.md` | صفحات React، احراز هویت، API و جریان دسترسی مدیر |
| مؤلفه‌ها | `docs/06-system-design/component-diagrams.fa.md` | مسیر درخواست و مالکیت مؤلفه‌ها |
| گردش‌کارها | `docs/06-system-design/workflows.fa.md` | QR، OTP، Checkout/Payment و آشپزخانه |

نمودار مفهومی را برنامه Migration فرض نکن. کد فعلی را در `backend/apps/*/models.py`، `urls.py` و `migrations/` بررسی کن.
