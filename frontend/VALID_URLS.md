# فهرست URLهای معتبر Frontend

**مبنای بررسی:** محتوای فعلی `frontend/src/app/router/router.jsx` در شاخه `feature/management-implementation`، در تاریخ ۲۲ دسامبر ۲۰۲۶
**مرجع اصلی:** `frontend/src/app/router/router.jsx`
**نوع مسیریابی:** React Router با `createBrowserRouter`

مسیرهای زیر در Router فعلی ثبت شده‌اند. بخش‌هایی که با پارامتر نوشته شده‌اند باید با مقدار واقعی جایگزین شوند؛ برای مثال `/items/12`.

## آدرس‌های مشتری

| مسیر | صفحه / کامپوننت | کاربرد و رفتار |
|---|---|---|
| `/` | `MenuPage` | صفحه اصلی مشتری؛ نمایش منوی عمومی، دسته‌بندی‌ها، جست‌وجو و بخش‌های GAIA ROOTS |
| `/q/:qrToken` | `QrEntryPage` | ورود از QR اختصاصی میز؛ توکن را برای Backend می‌فرستد تا میز شناسایی و `TableSession` ایجاد شود |
| `/table` | `TableIdentificationPage` | شناسایی دستی میز با شماره میز و کد دسترسی |
| `/login` | `LoginPage` | ورود مشتری با شماره موبایل و OTP |
| `/about` | `AboutUsPage` | صفحه معرفی رستوران/برند؛ اطلاعات عمومی از API رستوران دریافت می‌شود |
| `/items/:itemId` | `MenuItemDetailsPage` | جزئیات غذا، ترکیبات/مواد اولیه، افزودنی‌ها و انتخاب تعداد برای سبد |
| `/menu` | Redirect به `/` | مسیر سازگاری؛ منوی اصلی در ریشه سایت ارائه می‌شود |
| `/cart` | `CartPage` | مشاهده و ویرایش سبد خرید |
| `/checkout` | `CheckoutPage` | تکمیل سفارش؛ نیازمند مشتری احراز‌شده و نشست معتبر میز |
| `/orders` | `OrderHistoryPage` | فهرست سفارش‌های مشتری واردشده |
| `/orders/:orderId` | `OrderDetailPage` | جزئیات سفارش و وضعیت هر OrderItem متعلق به مشتری |
| `/payment/result` | `PaymentResultPage` | نمایش نتیجه بازگشت پرداخت؛ Callback معمولاً Queryهای `status` و `order_id` را به این صفحه می‌فرستد |

## آدرس‌های کارکنان

| مسیر | صفحه / کامپوننت | کاربرد و دسترسی |
|---|---|---|
| `/staff/login` | `StaffLoginPage` | ورود کارکنان با شماره موبایل و OTP؛ نقش از Backend دریافت می‌شود |
| `/staff` | Redirect به `/staff/orders` | مسیر پیش‌فرض پنل کارکنان |
| `/staff/orders` | `KitchenOrdersPage` | صف آشپزخانه؛ نقش‌های `KITCHEN` و `MANAGER` |
| `/staff/service` | `ServiceOrdersPage` | مشاهده سفارش‌های آماده و ثبت تحویل؛ نقش‌های `SERVICE` و `MANAGER` |

## آدرس‌های مدیریت

صفحات زیر در React Router ثبت شده‌اند. Dashboard، Catalog، Tables، Staff و Settings صفحات پیاده‌سازی‌شده‌اند؛ صفحه Orders هنوز در Router ثبت نشده است.

| مسیر | صفحه / کامپوننت | کاربرد و وضعیت |
|---|---|---|
| `/management/login` | `ManagerLoginPage` | ورود مدیر با سازوکار OTP کارکنان و بررسی نقش Manager |
| `/management` | `ManagementLayout` + `ManagementDashboardPage` | داشبورد مدیریتی و نمای کلی وضعیت عملیات |
| `/management/catalog` | `ManagementLayout` + `ManagementCatalogPage` | مدیریت دسته‌بندی‌ها و اقلام منو از طریق Management API |
| `/management/tables` | `ManagementLayout` + `ManagementTablesPage` | مدیریت میزها، کد دسترسی، صدور/چرخش QR، مشاهده وضعیت و تاریخ انقضا، ابطال QR تکی و سراسری |
| `/management/staff` | `ManagementLayout` + `ManagementStaffPage` | مدیریت کارکنان عملیاتی با نقش‌های `KITCHEN` و `SERVICE` |
| `/management/settings` | `ManagementLayout` + `ManagementSettingsPage` | ویرایش اطلاعات برند، تصاویر، تماس، ساعات کاری، منطقه زمانی و وضعیت پذیرش سفارش از طریق Management API |

**مرزهای مدیریت:** APIهای پنل زیر پیشوند `/api/v1/management/` قرار دارند. مدیریت میزها و QR در `/api/v1/management/tables/` پیاده‌سازی شده است. جزئیات Endpointها در `docs/06-system-design/api-outline.fa.md` و `docs/06-system-design/api-outline.en.md` ثبت شده‌اند. عملیات واقعی مدیریت میز و QR دیگر صرفاً به Django Admin محدود نیست.

## سایر رفتارهای مسیریابی

| مسیر | رفتار |
|---|---|
| هر مسیر ثبت‌نشده | `NotFoundPage` |

## URL پایه و دسترسی در Docker

- URLهای Frontend روی همان Host و Port سرویس Frontend باز می‌شوند.
- پورت میزبان از طریق تنظیمات Docker Compose و `.env.docker` تعیین می‌شود؛ نمونه محلی بررسی‌شده در این پروژه از `8082` استفاده می‌کند: `http://localhost:8082/`.
- Nginx مسیرهای `/api/` و `/admin/` را به Django می‌فرستد و برای سایر مسیرها `index.html` را برمی‌گرداند تا لینک مستقیم و Refresh صفحات React کار کند.
- Django Admin در مسیر `/admin/` و در همان Host/Port فرانت‌اند قابل دسترسی است؛ این صفحه بخشی از React Router نیست.
- برای QR قابل استفاده با گوشی، `FRONTEND_BASE_URL` باید آدرس LAN یا دامنه‌ای باشد که گوشی بتواند به آن دسترسی داشته باشد؛ `localhost` روی گوشی به خود گوشی اشاره می‌کند.

## فایل‌های مرجع پیاده‌سازی

- Router: `frontend/src/app/router/router.jsx`
- راه‌اندازی React Router: `frontend/src/App.jsx`
- تنظیم API base در سرویس‌ها: `import.meta.env.VITE_API_BASE_URL` با مقدار پیش‌فرض `/api/v1`
- Nginx و SPA fallback: `frontend/nginx.conf`
- URLهای Backend: `backend/VALID_URLS.md`
- طراحی پنل مدیریت: `docs/06-system-design/management-panel-design.fa.md` و `docs/06-system-design/management-panel-design.en.md`
- قرارداد API مدیریت: `docs/06-system-design/api-outline.fa.md` و `docs/06-system-design/api-outline.en.md`
