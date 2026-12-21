# وضعیت پیاده‌سازی — ۲۱ دسامبر ۲۰۲۶

**مبنای وضعیت:** محتوای شاخه `feature/management-implementation` در ۲۱ دسامبر ۲۰۲۶ بازبینی و اعتبارسنجی شده است. پیاده‌سازی Dashboard و Catalog پیش‌تر در همین شاخه Commit شده بود؛ تغییرات Staff و مدیریت میز در زمان تهیه این Snapshot در Working Tree قرار داشتند. این سند وضعیت حاصل از این پیاده‌سازی را گزارش می‌کند، نه وضعیت شاخه `main`.

این سند آنچه را که در کد بازبینی‌شده و شواهد اعتبارسنجی موجود است گزارش می‌کند. وضعیت نیازمندی (`Confirmed` / `Proposed` / `TBD`) تصمیم محصول است؛ وضعیت پیاده‌سازی ارزیابی کد و مسیرهای API است. این دو نباید با هم اشتباه شوند.

## معنی وضعیت اجرایی

- **Implemented:** کد و Endpointهای فعلی از قابلیت پشتیبانی می‌کنند.
- **Partially implemented:** مسیر پایه وجود دارد، اما بخشی از سیاست، رابط کاربری یا عملیات هنوز ناقص است.
- **Not implemented:** در این Snapshot مدل/API/جریان اجرایی قابل استفاده وجود ندارد.
- **Pending external verification:** کد وجود دارد، اما آزمون واقعی Provider یا محیط مقصد هنوز لازم است.
- **Design only:** در نیازمندی یا مدل‌سازی آمده، ولی قابلیت Runtime فعلی نیست.

## مشتری، Catalog و میز

| قابلیت / شناسه | وضعیت فعلی | شواهد و محدودیت |
|---|---|---|
| منوی عمومی و جزئیات غذا (FR-001 تا FR-004) | پیاده‌سازی شده | `GET /api/v1/catalog/menu/` و `GET /api/v1/catalog/items/{id}/`؛ پاسخ‌ها مواد اولیه فعال هر غذا را نیز شامل می‌شوند |
| شناسایی میز با QR یا ورود دستی (FR-001، FR-002، FR-043 تا FR-046) | پیاده‌سازی شده | Resolve کردن QR با بررسی Digest، تاریخ انقضا و فعال‌بودن میز؛ ورود دستی همچنان فعال است |
| انقضا و ابطال توکن QR | پیاده‌سازی شده | پیش‌فرض ۳۰ روز با `TABLE_QR_TOKEN_TTL_SECONDS`؛ Rotate و ابطال تکی/سراسری از API مدیر؛ توکن قبلی پس از Rotate/ابطال نامعتبر می‌شود |
| مدیریت میز از React | پیاده‌سازی شده | `/management/tables`؛ فهرست/جست‌وجو/Pagination، ایجاد/ویرایش، فعال/غیرفعال‌سازی، بازنشانی کد دسترسی، نمایش/دانلود/چاپ QR و ابطال تکی/سراسری QR |
| نشست میز و اتصال مشتری | پیاده‌سازی شده | `TableSession` و `X-Table-Session`؛ نشست مشتری دیگر قابل تصاحب نیست؛ ابطال صرف QR نشست فعال را باطل نمی‌کند |
| مدیریت منو، دسته و افزودنی (FR-037 تا FR-042) | پیاده‌سازی شده با تفکیک سطح مدیریت | API/UI پنل مدیر دسته‌بندی و غذای منو را پوشش می‌دهد؛ گردش کامل نوشتن مواد اولیه/افزودنی و ارتباط‌های آن‌ها همچنان از Django Admin انجام می‌شود |
| مدیریت مواد اولیه و نمایش به مشتری | پیاده‌سازی شده | مدل‌های `Ingredient` و `MenuItemIngredient`؛ مدیریت در Django Admin؛ مواد اولیه فعال در API منو و جزئیات غذا برگردانده می‌شوند؛ صفحه جزئیات مشتری اطلاعات مواد اولیه را نمایش می‌دهد |
| حساب مشتری و OTP (FR-014 تا FR-017) | پیاده‌سازی شده | Custom User در `identity` و OTP شش‌رقمی، یک‌بارمصرف |
| Rate Limiting OTP | پیاده‌سازی شده | شمارنده Fixed Window در Redis؛ شماره ۵ درخواست در ۱۵ دقیقه، IP برابر ۵۰ درخواست در ۱۵ دقیقه و Cooldown برابر ۶۰ ثانیه |
| بازیابی نشست مشتری | پیاده‌سازی شده | Access JWT ده‌دقیقه‌ای، Refresh Cookie هفت‌روزه HttpOnly با Rotation، CSRF، Token Version و ابطال Access Token |
| API خروج از حساب | پیاده‌سازی شده | خروج از نشست فعلی و همه دستگاه‌ها؛ در UI فعلی کنترل Logout مشتری مشاهده نشد |

## سفارش، پرداخت، آشپزخانه و سرویس

| قابلیت / شناسه | وضعیت فعلی | شواهد و محدودیت |
|---|---|---|
| Cart و تعداد افزودنی (FR-006 تا FR-012) | پیاده‌سازی شده | سبد React؛ پیکربندی متفاوت یک غذا خط جداگانه دارد |
| Checkout و اعتبارسنجی قیمت (FR-020 تا FR-023) | پیاده‌سازی شده | Backend مبلغ را محاسبه می‌کند، Snapshot می‌سازد و مشتری/میز/ساعات را بررسی می‌کند |
| Idempotency در Checkout | پیاده‌سازی شده | Header `Idempotency-Key`، Fingerprint درخواست و Constraint یکتای Customer/Key |
| تاریخچه و جزئیات سفارش (FR-018، FR-019، FR-028) | پیاده‌سازی شده | `GET /orders/` و `GET /orders/{uuid}/` با محدودیت مالکیت؛ Invoice Endpoint مستقل وجود ندارد |
| درخواست پرداخت و Verify زرین‌پال (FR-024 تا FR-027) | در کد پیاده‌سازی شده؛ آزمون خارجی باقی است | آداپتور REST API v4، Callback و Verify سمت سرور؛ آزمون تراکنش واقعی Sandbox با Credential معتبر لازم است |
| Retry پرداخت | پیاده‌سازی شده با محدودیت | تلاش‌ها در `PaymentAttempt` ثبت می‌شوند؛ نتیجه UNKNOWN پیش از Retry نیازمند تطبیق است |
| صف و وضعیت آشپزخانه (FR-030 تا FR-035) | پیاده‌سازی شده | فقط سفارش پرداخت‌شده؛ GET صف برای `KITCHEN` و `MANAGER`؛ وضعیت هر آیتم `QUEUED → IN_PREPARATION → READY`؛ Polling پنج‌ثانیه‌ای |
| تحویل سفارش (FR-036) | پیاده‌سازی شده | `SERVICE` و `MANAGER` می‌توانند سفارش READY را تحویل‌شده ثبت کنند؛ Kitchen اجازه تکمیل/تحویل ندارد؛ `delivered_at` و `delivered_by` ذخیره می‌شوند |
| تاریخچه فعالیت سفارش | پیاده‌سازی شده | `OrderActivity` رویدادهای `ITEM_STATUS_CHANGED`، `ORDER_READY` و `ORDER_DELIVERED` را ثبت می‌کند |
| تاریخچه سفارش‌های تحویل‌شده آشپزخانه | پیاده‌سازی شده | صف آشپزخانه سفارش‌های `COMPLETED` تحویل‌شده در روز جاری را نیز برمی‌گرداند |
| انقضای پرداخت معلق (FR-029) | پیاده‌سازی نشده / TBD | مقدار `EXPIRED` در Enum سفارش وجود دارد، اما Workflow خودکار انقضا و پاک‌سازی وجود ندارد |

## مدیریت، لغو و اعلان

| قابلیت / شناسه | وضعیت فعلی | شواهد و محدودیت |
|---|---|---|
| تنظیمات و ساعت کاری مشترک (FR-051 تا FR-054) | پیاده‌سازی شده | Singleton `RestaurantSettings`، منطقه زمانی و `orders_enabled`؛ بازه عبوری از نیمه‌شب رد می‌شود |
| نقش عملیاتی کارکنان | پیاده‌سازی شده | `identity.User.staff_role` شامل `CUSTOMER`، `KITCHEN`، `SERVICE` و `MANAGER` است؛ دسترسی API با Permissionهای اختصاصی کنترل می‌شود |
| ورود کارکنان | پیاده‌سازی شده | OTP مشترک؛ `GET /customer-auth/staff/me/` نقش حساب را برمی‌گرداند؛ مشتری عادی پاسخ 403 می‌گیرد |
| ورود و مجوز Manager | پیاده‌سازی شده | `/management/login`، بررسی پروفایل Staff، گارد سمت Frontend و Permission سمت Backend با `IsManager` |
| مدیریت حساب کارکنان | پیاده‌سازی شده در UI/API مدیریت | `/management/staff`؛ فقط `KITCHEN` و `SERVICE`؛ جست‌وجو/فیلتر/Pagination سمت سرور؛ ایجاد/ویرایش/غیرفعال‌سازی؛ تغییر نقش یا فعال‌بودن نشست‌های قبلی را باطل می‌کند |
| Dashboard مدیر | پیاده‌سازی شده | `/management` و `GET /api/v1/management/dashboard/`؛ شمارنده‌های خواندنی و وضعیت ساعت کاری؛ بدون معیار درآمد |
| Catalog مدیر | پیاده‌سازی شده با محدودیت دامنه | `/management/catalog`؛ عملیات دسته‌بندی و غذا؛ گردش کامل نوشتن مواد اولیه/افزودنی در Django Admin باقی مانده است |
| مدیریت میز و QR توسط مدیر | پیاده‌سازی شده | `/management/tables` و خانواده Endpointهای `/api/v1/management/tables/`؛ انقضا، Rotate، ابطال تکی و سراسری QR |
| صفحه/API سفارش مدیر | پیاده‌سازی نشده | `/management/orders` هنوز Placeholder است و API جست‌وجوی سفارش مدیر ثبت نشده است |
| صفحه/API تنظیمات مدیر | پیاده‌سازی نشده | `/management/settings` هنوز Placeholder است و API نوشتن تنظیمات مدیر ثبت نشده است |
| درخواست/بررسی لغو (FR-048 و FR-049) | پیاده‌سازی نشده | مدل `CancellationRequest` و Route مربوط وجود ندارد |
| چرخه Refund (FR-050) | پیاده‌سازی نشده | مدل `Refund`، آداپتور بازپرداخت و Route مربوط وجود ندارد |
| ارسال OTP با SMS (FR-055) | ناقص / نیازمند آزمون خارجی | کلاینت Kavenegar وجود دارد؛ Docker Demo به‌صورت پیش‌فرض `SMS_PROVIDER=console` است؛ API Key و Template معتبر و تست ارسال واقعی لازم‌اند |
| تاریخچه مستقل تلاش ارسال (FR-057) | به‌عنوان قابلیت دامنه پیاده‌سازی نشده | مدل `Notification`/`NotificationAttempt` و اپ مستقل Notifications وجود ندارد |

## تنظیمات اجرایی مشاهده‌شده

- سرویس‌های Compose: PostgreSQL `17.12-alpine`، Redis `8.6.10-alpine`، Backend جنگو و Frontend با Nginx.
- نمونه Environment از پورت Host برابر `8080` استفاده می‌کند؛ محیط محلی اعتبارسنجی‌شده روی این شاخه Frontend را روی `8082` منتشر کرده است. پورت Host دیتابیس `5434` است؛ Redis و Backend در شبکه داخلی Compose هستند.
- TTL پیش‌فرض TableSession برابر `14400` ثانیه (۴ ساعت) است.
- TTL پیش‌فرض QR برابر `2592000` ثانیه (۳۰ روز) و با `TABLE_QR_TOKEN_TTL_SECONDS` کنترل می‌شود؛ این مقدار از انقضای نشست مستقل است.
- Migration `tables.0002_restauranttable_qr_token_expires_at` زمان انقضای QR را اضافه می‌کند و برای Tokenهای موجود هنگام اجرا TTL پیکربندی‌شده را اختصاص می‌دهد. تغییر بعدی تنظیم، تاریخ‌های ذخیره‌شده را بازنویسی نمی‌کند.
- OTP: شش رقم، TTL برابر ۱۲۰ ثانیه، Cooldown برابر ۶۰ ثانیه، حداکثر پنج تلاش تأیید.
- JWT: Access برابر ۱۰ دقیقه، Refresh برابر هفت روز، Rotation و Blacklist فعال.
- Demo محلی از HTTP و `DJANGO_DEBUG=True` استفاده می‌کند و Deployment عملیاتی نیست.

## موارد باز

۱. صفحه Orders و Settings مدیر و قرارداد APIهای Backend مربوط.
۲. گردش کامل ویرایش مواد اولیه، افزودنی‌ها و ارتباط‌هایشان از پنل React؛ این عملیات فعلاً در Django Admin انجام می‌شود.
۳. شرایط واجد شرایط بودن لغو، مرجع تصمیم‌گیر، جریان Refund و Audit History.
۴. سیاست انقضای پرداخت معلق، آزادسازی منابع و تطبیق تراکنش نامعلوم.
۵. آزمون واقعی تراکنش Sandbox زرین‌پال و حساب/Template کاوه‌نگار.
۶. HTTPS، Cookie امن، Backup، مانیتورینگ، نگهداری داده و Deployment Production.
۷. تنظیم امن تشخیص IP کاربر پشت Reverse Proxy؛ Viewها اکنون از `REMOTE_ADDR` استفاده می‌کنند، درحالی‌که Nginx هدرهای IP را Forward می‌کند.
۸. آزمون دستی اسکن دوربین و چاپ واقعی QR با دستگاه مشتری؛ بررسی مرورگر محلی، صفحه میزها، فهرست و وضعیت QR و نمایش QR/تاریخ انقضا را تأیید کرد و رفتار سرور در تست خودکار پوشش داده شده است.

## مرز اعتبارسنجی — ۲۱ دسامبر ۲۰۲۶

دستورهای زیر روی Working Tree شاخه `feature/management-implementation` اجرا شدند:

- `python manage.py test`: **۲۴۶ تست موفق**.
- `python manage.py test apps.tables.management_api.tests`: **۲۳ تست موفق**.
- `python manage.py test apps.tables apps.management`: **۷۷ تست موفق**. این مجموعه‌ها با Full Suite هم‌پوشانی دارند و نباید به‌عنوان تعداد تست یکتا با هم جمع شوند.
- `python manage.py makemigrations --check --dry-run`: پیام `No changes detected`.
- `python manage.py migrate`: Migration `tables.0002_restauranttable_qr_token_expires_at` اعمال شد؛ `showmigrations tables` هر دو Migration `0001_initial` و `0002...` را اعمال‌شده نشان داد.
- `python manage.py spectacular --validate`: **صفر Error و یک Warning**. هشدار مربوط به برخورد نام Enum در `staff_role` است که خودکار با نام `StaffRole07eEnum` حل شده است.
- `npm run lint` در Frontend: موفق.
- `npm run build` در Frontend: موفق؛ ۲۳۵۶ ماژول تبدیل شدند. Vite هشدار غیرمسدودکننده قبلی `INEFFECTIVE_DYNAMIC_IMPORT` را برای `tableService.js` نمایش داد.
- Imageهای Docker برای Backend و Frontend با موفقیت Build شدند. کانتینرهای Backend و Frontend بازسازی شدند؛ Backend وضعیت Healthy و Frontend وضعیت Started داشت و PostgreSQL/Redis سالم باقی ماندند.
- بررسی دستی مرورگر: `/management/tables` بدون خطا باز شد، فهرست و وضعیت میزها نمایش داده شد و نتیجه QR/تاریخ انقضا بررسی شد. اسکن دوربین گوشی و چاپ فیزیکی در این بررسی انجام نشد.

تراکنش واقعی ZarinPal Sandbox و ارسال واقعی Kavenegar با این گزارش تأیید نشده‌اند؛ پیش از اتکا به این اتصال‌های بیرونی، آن‌ها را با Credential معتبر جداگانه بررسی کن.
