# فهرست URLهای معتبر Frontend

**نسخه مرجع:** شاخه `main`، Commit `5876477`، تاریخ ۲۲ دسامبر ۲۰۲۶
**مرجع اصلی:** `frontend/src/app/router/router.jsx`
**نوع مسیریابی:** React Router با `createBrowserRouter`

فقط مسیرهای ثبت‌شده در Router در این فهرست آمده‌اند. مسیرهای پارامتردار مانند `/items/:itemId` باید با مقدار واقعی جایگزین شوند.

## آدرس‌های مشتری

| مسیر | صفحه / کامپوننت | کاربرد | وضعیت دسترسی |
|---|---|---|---|
| `/` | `MenuPage` | منوی عمومی، دسته‌بندی‌ها، جست‌وجو و بخش‌های GAIA ROOTS | عمومی |
| `/q/:qrToken` | `QrEntryPage` | ورود از QR اختصاصی میز و درخواست ایجاد TableSession در Backend | عمومی؛ توکن QR لازم است |
| `/table` | `TableIdentificationPage` | شناسایی دستی میز با شماره و کد دسترسی | عمومی |
| `/login` | `LoginPage` | ورود مشتری با شماره موبایل و OTP | عمومی |
| `/about` | `AboutUsPage` | معرفی برند/رستوران از اطلاعات عمومی Backend | عمومی |
| `/items/:itemId` | `MenuItemDetailsPage` | جزئیات غذا، مواد اولیه و افزودنی‌های مجاز | عمومی |
| `/menu` | Redirect به `/` | مسیر سازگاری برای منوی اصلی | عمومی |
| `/cart` | `CartPage` | مشاهده و ویرایش سبد خرید | در UI فعلی برای مرور سبد قابل دسترسی است؛ سفارش نهایی نیازمند ورود و نشست میز معتبر است. |
| `/checkout` | `CheckoutPage` | ثبت Checkout و آغاز پرداخت | مشتری احراز‌شده + نشست معتبر میز |
| `/orders` | `OrderHistoryPage` | تاریخچه سفارش‌های مشتری واردشده | مشتری احراز‌شده |
| `/orders/:orderId` | `OrderDetailPage` | جزئیات سفارش متعلق به مشتری | مشتری احراز‌شده و مالک سفارش |
| `/payment/result` | `PaymentResultPage` | نمایش نتیجه بازگشت درگاه | صفحه نتیجه؛ اعتبار نهایی پرداخت را Backend با Verify تعیین می‌کند. |

## آدرس‌های کارکنان

| مسیر | صفحه / کامپوننت | نقش مجاز در رابط کاربری | کاربرد |
|---|---|---|---|
| `/staff/login` | `StaffLoginPage` | حساب‌های Provision‌شده کارکنان | ورود با شماره موبایل و OTP |
| `/staff` | Redirect به `/staff/orders` | کارکنان مجاز | مسیر پیش‌فرض پنل کارکنان؛ پس از بررسی نقش، مسیر عملیاتی تعیین می‌شود. |
| `/staff/orders` | `KitchenOrdersPage` | `KITCHEN` | صف آشپزخانه و تغییر وضعیت آماده‌سازی آیتم‌ها |
| `/staff/service` | `ServiceOrdersPage` | `SERVICE` | مشاهده سفارش آماده و ثبت تحویل |

نکته: Backend برای endpointهای صف Kitchen و Service، نقش `MANAGER` را نیز در Permissionهای مربوط می‌پذیرد؛ اما `StaffLayout` در React مدیر را از پنل عملیاتی کارکنان جدا می‌کند و مسیر اصلی او `/management` است.

## آدرس‌های مدیریت

تمام مسیرهای زیر برای حساب فعال با `staff_role=MANAGER` طراحی شده‌اند. `ManagementLayout` با `GET /api/v1/customer-auth/staff/me/` نقش را بررسی می‌کند و Backend نیز مجوز `IsManager` را جداگانه اعمال می‌کند.

| مسیر | صفحه / کامپوننت | کاربرد | وضعیت |
|---|---|---|---|
| `/management/login` | `ManagerLoginPage` | ورود مدیر با OTP و انتظار نقش `MANAGER` | پیاده‌سازی شده |
| `/management` | `ManagementLayout` + `ManagementDashboardPage` | داشبورد خلاصه عملیات رستوران | پیاده‌سازی شده |
| `/management/catalog` | `ManagementLayout` + `ManagementCatalogPage` | مدیریت دسته‌بندی‌ها، غذاها، افزودنی‌ها و ارتباط افزودنی با غذا | پیاده‌سازی شده؛ قیمت افزودنی برای هر غذا جداگانه تنظیم می‌شود. |
| `/management/tables` | `ManagementLayout` + `ManagementTablesPage` | فهرست و جست‌وجوی میز، کد دسترسی، فعال‌سازی، QR، Rotate و Revoke | پیاده‌سازی شده |
| `/management/staff` | `ManagementLayout` + `ManagementStaffPage` | ایجاد و مدیریت کارکنان `KITCHEN` و `SERVICE` | پیاده‌سازی شده |
| `/management/settings` | `ManagementLayout` + `ManagementSettingsPage` | ویرایش پروفایل، تصاویر، اطلاعات تماس، ساعت کاری و پذیرش سفارش | پیاده‌سازی شده |

در Router فعلی صفحه `/management/orders` ثبت نشده است. API مدیریتی برای جست‌وجو و عملیات سفارش‌ها نیز در این Snapshot وجود ندارد.

## نقش‌ها و سطح دسترسی در یک نگاه

| نقش | رابط اصلی | عملیات اصلی |
|---|---|---|
| `CUSTOMER` | `/`، `/login`، `/cart`، `/checkout`، `/orders` | مشاهده منو، ایجاد نشست میز، ورود OTP، سفارش و مشاهده سفارش‌های خود |
| `KITCHEN` | `/staff/orders` | مشاهده سفارش‌های پرداخت‌شده و به‌روزرسانی وضعیت آماده‌سازی آیتم‌ها |
| `SERVICE` | `/staff/service` | مشاهده سفارش‌های READY و ثبت تحویل نهایی |
| `MANAGER` | `/management` و زیرمسیرهای آن | داشبورد، کاتالوگ، افزودنی‌ها، کارکنان، میزها/QR و تنظیمات رستوران |

`is_staff` و `is_superuser` در Django مجوزهای Django Admin را کنترل می‌کنند و با `staff_role` یکسان نیستند.

## URL پایه و دسترسی

| حالت اجرا | Frontend | Backend / API |
|---|---|---|
| Docker نمونه | `http://localhost:8080/` | از همان Host زیر `/api/v1/`؛ Swagger در `/api/docs/` فقط در Debug |
| Docker محیط محلی پروژه | `http://localhost:8082/` در صورت تنظیم `APP_PORT=8082` | از همان Host زیر `/api/v1/` |
| اجرای مستقیم | `http://127.0.0.1:5137/` | `http://127.0.0.1:8000/api/v1/` |

در اجرای مستقیم، Vite روی پورت `5137` قرار می‌گیرد و درخواست‌های `/api` و `/media` را از طریق Proxy داخلی به Django روی `127.0.0.1:8000` می‌فرستد. در Docker، Nginx فایل‌های Frontend را ارائه می‌کند، `/api/` و `/admin/` را به Backend می‌فرستد و برای سایر مسیرها `index.html` را برمی‌گرداند تا React Router با Refresh مستقیم کار کند.

برای QR قابل اسکن از گوشی، `FRONTEND_BASE_URL` باید یک IP شبکه محلی یا دامنه‌ای باشد که تلفن همراه بتواند به آن دسترسی داشته باشد. `localhost` روی گوشی به خود گوشی اشاره می‌کند.

## فایل‌های مرجع پیاده‌سازی

- Router: `frontend/src/app/router/router.jsx`
- Root layout: `frontend/src/app/layouts/RootLayout.jsx`
- Staff guard/layout: `frontend/src/features/staff/layouts/StaffLayout.jsx`
- Management guard/layout: `frontend/src/features/management/layouts/ManagementLayout.jsx`
- API URL base: `VITE_API_BASE_URL` (پیش‌فرض `/api/v1`)
- Vite proxy: `frontend/vite.config.js`
- Nginx routes: `frontend/nginx.conf`
- Backend URLs: `backend/VALID_URLS.md`
