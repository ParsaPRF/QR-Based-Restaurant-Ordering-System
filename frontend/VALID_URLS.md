# فهرست URLهای معتبر Frontend

**مبنای بررسی:** شاخه `main`، کامیت `e885de8`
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

## آدرس‌های مدیریت — فعلاً Placeholder

این URLها در Router وجود دارند، اما پنل مدیریت کامل React نیستند و عملیات مدیریتی اصلی باید از Django Admin انجام شود.

| مسیر | رفتار فعلی |
|---|---|
| `/management/login` | صفحه Placeholder با راهنمای استفاده از Django Admin |
| `/management` | صفحه Placeholder مدیریت رستوران |
| `/management/catalog` | Placeholder مدیریت منو؛ عملیات واقعی در Django Admin |
| `/management/tables` | Placeholder مدیریت میز و QR؛ عملیات واقعی در Django Admin |
| `/management/staff` | Placeholder مدیریت کارکنان؛ ساخت حساب و تعیین `staff_role` در Django Admin |
| `/management/settings` | Placeholder تنظیمات رستوران؛ تنظیمات واقعی در Django Admin |

## سایر رفتارهای مسیریابی

| مسیر | رفتار |
|---|---|
| هر مسیر ثبت‌نشده | `NotFoundPage` |

## URL پایه و دسترسی در Docker

- URLهای Frontend روی همان Host و Port سرویس Frontend باز می‌شوند.
- پورت پیش‌فرض Docker Compose برابر `8080` است و با `APP_PORT` در `.env.docker` تغییر می‌کند.
- نمونه محلی با پورت سفارشی `8082`: `http://localhost:8082/`؛ نمونه پیش‌فرض: `http://localhost:8080/`.
- Nginx مسیرهای `/api/` و `/admin/` را به Django می‌فرستد و برای سایر مسیرها `index.html` را برمی‌گرداند تا لینک مستقیم و Refresh صفحات React کار کند.
- Django Admin در مسیر `/admin/` و در همان Host/Port فرانت‌اند قابل دسترسی است؛ این صفحه بخشی از React Router نیست.
- برای QR قابل استفاده با گوشی، `FRONTEND_BASE_URL` باید آدرس LAN قابل دسترسی از گوشی باشد؛ `localhost` روی گوشی به خود گوشی اشاره می‌کند.

## فایل‌های مرجع پیاده‌سازی

- Router: `frontend/src/app/router/router.jsx`
- راه‌اندازی React Router: `frontend/src/App.jsx`
- تنظیم API base در سرویس‌ها: `import.meta.env.VITE_API_BASE_URL` با مقدار پیش‌فرض `/api/v1`
- Nginx و SPA fallback: `frontend/nginx.conf`
- URLهای Backend: `backend/VALID_URLS.md`
