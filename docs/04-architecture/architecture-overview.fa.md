# نمای کلی معماری — پیاده‌سازی فعلی

## سبک معماری

Backend به‌صورت **Modular Monolith** و در قالب یک برنامه Django با چند Django App دامنه‌ای اجرا می‌شود. Frontend یک برنامه React مستقل است که در Docker Demo توسط Nginx ارائه می‌شود. ماژول‌ها Microservice مستقل نیستند.

## اجزای Runtime

| مؤلفه | فناوری فعلی | مسئولیت / وضعیت |
|---|---|---|
| رابط مشتری و کارکنان | React 19 + Vite 8 | منو، میز، Cart، Checkout، پیگیری سفارش، ورود OTP کارکنان و آشپزخانه |
| Reverse Proxy و Static Server | Nginx | ارائه React، Proxy مسیرهای `/api/` و `/admin/` و دسترسی به Volumeهای Static/Media |
| Backend | Python 3.13، Django 5.2، DRF | API، قواعد دامنه، احراز هویت، Checkout و پرداخت |
| Database | PostgreSQL 17 | کاربران، Catalog، نشست میز، سفارش و پرداخت دائمی |
| Temporary Store | Redis 8 | OTP Challenge، Cooldown و شمارنده‌های Rate Limit |
| SMS | آداپتور Kavenegar / Demo از نوع Console | مستقیماً از Customer Auth فراخوانی می‌شود؛ Django App مستقل Notifications وجود ندارد |
| Payment | آداپتور ZarinPal REST API v4 | درخواست پرداخت و Verify سمت سرور |

## Django Appهای موجود در مخزن

| App | وضعیت و مالکیت |
|---|---|
| `identity` | پیاده‌سازی شده؛ مدل سفارشی `User` مبتنی بر `AbstractUser` و مالک شماره موبایل/Token Version |
| `customer_auth` | پیاده‌سازی شده؛ OTP، ارسال SMS، Rate Limit در Redis، صدور/تمدید/خروج و ابطال JWT |
| `catalog` | پیاده‌سازی شده؛ Category، MenuItem، Addon، MenuItemAddon و API منوی عمومی |
| `tables` | پیاده‌سازی شده؛ RestaurantTable، TableSession، QR/ورود دستی و Rate Limit دسترسی میز |
| `restaurant_settings` | پیاده‌سازی شده؛ تنظیمات تک‌نمونه، ساعت کاری، منطقه زمانی و پذیرش سفارش |
| `orders` | پیاده‌سازی شده؛ Order، OrderItem، OrderItemAddon، Checkout، تاریخچه مشتری و عملیات آشپزخانه |
| `payments` | پیاده‌سازی شده؛ Payment، PaymentAttempt و درخواست/Verify درگاه زرین‌پال |
| `staff_access` | App/Model مستقل وجود ندارد؛ دسترسی فعلی کارکنان از User مشترک و `is_staff` استفاده می‌کند |
| `notifications` | App/Model مستقل وجود ندارد؛ ارسال OTP در قالب Service داخل Customer Auth انجام می‌شود |

## جریان‌های اصلی درخواست

### هویت و نشست مشتری

۱. Frontend ابتدا CSRF Token می‌گیرد.
۲. درخواست/تأیید OTP تحت CSRF و Rate Limit مبتنی بر Redis است.
۳. پس از تأیید موفق، `identity.User` ایجاد یا بازیابی می‌شود؛ Access JWT کوتاه‌عمر در Response و Refresh Cookie چرخشی از نوع HttpOnly تنظیم می‌شود.
۴. Access JWT فقط در حافظه Frontend می‌ماند؛ Refresh Cookie پس از Reload یا انقضای Access برای بازیابی نشست استفاده می‌شود.
۵. Logout، JTI توکن فعلی و Refresh متناظر را باطل می‌کند؛ Logout-all مقدار `token_version` را افزایش می‌دهد.

### زمینه میز

تأیید QR یا ورود دستی، `TableSession` ایجاد می‌کند. Token خام به Frontend برمی‌گردد و فقط Digest آن در PostgreSQL ذخیره می‌شود. Frontend آن را در `sessionStorage` نگهداری و در Header با نام `X-Table-Session` ارسال می‌کند. پس از OTP موفق، مشتری به همان نشست متصل می‌شود.

### Checkout، پرداخت و آشپزخانه

Checkout هویت مشتری، نشست فعال میز، ساعات رستوران، موجودبودن منو و قیمت جاری را بررسی می‌کند. Backend یک Order با Snapshot قیمت و یک Payment منطقی را در Transaction می‌سازد. آغاز پرداخت بعد از Commit و از طریق آداپتور زرین‌پال است. فقط Verify موفق سمت سرور سفارش را وارد وضعیت قابل مشاهده برای آشپزخانه می‌کند. Endpointهای آشپزخانه به `is_staff` نیاز دارند و فقط سفارش پرداخت‌شده را برمی‌گردانند.

## مرزهای نگهداری داده

- PostgreSQL منبع اصلی داده‌های دائمی کسب‌وکار است.
- Redis فقط وضعیت موقت نگه می‌دارد؛ OTP و Rate Limit ممکن است با Restart Redis از دست بروند.
- Token خام QR و TableSession ذخیره نمی‌شود؛ فقط Digest آن نگهداری می‌شود.
- OTP Challenge مدل Django ORM نیست.

## شکاف‌های شناخته‌شده

- CancellationRequest، Refund، تاریخچه مستقل اعلان و Role تفصیلی کارکنان پیاده‌سازی نشده‌اند.
- انقضا و پاک‌سازی خودکار پرداخت معلق وجود ندارد.
- کنترل Logout مشتری در UI و پنل کامل مدیریت React وجود ندارد.
- Docker Compose فعلی Demo محلی HTTP با `DJANGO_DEBUG=True` است، نه زیرساخت Production.
