# گردش‌کارهای سیستم — Snapshot فعلی

**نسخه مرجع:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶

## ۱. ایجاد میز و چرخه QR

۱. مدیر از `/management/tables` میز را ایجاد می‌کند و شماره میز و کد دسترسی را تعیین می‌کند.
۲. Backend کد دسترسی را Hash می‌کند و در دیتابیس نگه می‌دارد؛ مقدار خام فقط در پاسخ ایجاد/بازنشانی در اختیار مدیر قرار می‌گیرد.
۳. مدیر QR میز را تولید یا Rotate می‌کند. توکن QR با `secrets.token_urlsafe(32)` ساخته می‌شود؛ SHA-256 Digest و زمان انقضا ذخیره می‌شود و توکن خام دوباره قابل بازیابی نیست.
۴. مشتری QR را اسکن می‌کند یا شماره میز و کد دسترسی را دستی وارد می‌کند.
۵. Backend میز و توکن/کد را بررسی و `TableSession` ایجاد می‌کند. تلاش‌های ورود دستی با Redis محدود می‌شوند.
۶. Frontend توکن خام TableSession را در `sessionStorage` نگهداری و در Header با نام `X-Table-Session` ارسال می‌کند.
۷. غیرفعال‌سازی میز نشست‌های فعال همان میز را باطل می‌کند. TTL پیش‌فرض TableSession چهار ساعت و TTL پیش‌فرض QR سی روز است؛ این دو مستقل‌اند.
۸. Rotate یا Revoke کردن QR به‌تنهایی نشست میز فعال را باطل نمی‌کند.

## ۲. احراز OTP و بازیابی نشست

۱. Frontend ابتدا CSRF Token می‌گیرد.
۲. مشتری یا کارمند درخواست OTP می‌دهد. Redis محدودیت شماره/IP و Cooldown را اعمال و Challenge را با TTL برابر ۱۲۰ ثانیه ذخیره می‌کند.
۳. سرویس SMS از Provider پیکربندی‌شده استفاده می‌کند. در Docker Demo، `SMS_PROVIDER=console` کد را در Log Backend چاپ می‌کند؛ پیامک واقعی ارسال نمی‌شود. Kavenegar به API Key و Template معتبر نیاز دارد.
۴. کاربر OTP را همراه CSRF ارسال می‌کند. حداکثر پنج تلاش مجاز است و Challenge با موفقیت مصرف می‌شود.
۵. Backend کاربر `identity.User` را می‌سازد یا بازیابی می‌کند، Access JWT ده‌دقیقه‌ای برمی‌گرداند و Refresh Cookie هفت‌روزه HttpOnly تنظیم می‌کند.
۶. مشتری پس از ورود به نشست میز فعال متصل می‌شود. کارکنان و مدیر نیز از همان مسیر OTP استفاده می‌کنند، اما نقش عملیاتی از پروفایل موجود خوانده می‌شود و OTP به‌تنهایی نقش Staff یا Manager اعطا نمی‌کند.
۷. پس از Reload یا انقضای Access، Frontend با Refresh Cookie و CSRF عملیات Refresh را انجام می‌دهد. Refreshها Rotate و Token قبلی Blacklist می‌شود.
۸. Logout، نشست جاری را باطل می‌کند؛ Logout-all مقدار `token_version` را افزایش می‌دهد.

## ۳. Checkout و پرداخت

۱. Frontend شناسه MenuItem/AddOn و تعدادها را همراه `Idempotency-Key` و `X-Table-Session` می‌فرستد.
۲. Backend هویت مشتری، اتصال نشست به همان مشتری، وضعیت میز، `orders_enabled`، ساعت/منطقه زمانی رستوران و موجودبودن/قیمت جاری Catalog را بررسی می‌کند.
۳. Backend مبلغ را با Decimal و تومان محاسبه می‌کند، Snapshot می‌سازد و یک Order و یک Payment منطقی را در Transaction دیتابیس ایجاد می‌کند.
۴. Frontend درخواست آغاز پرداخت می‌دهد. Adapter Payments یک PaymentAttempt می‌سازد و URL پرداخت زرین‌پال را دریافت می‌کند.
۵. زرین‌پال مرورگر را با پارامترهای `Authority` و `Status` به GET Callback برمی‌گرداند.
۶. Backend PaymentAttempt را server-to-server با زرین‌پال Verify می‌کند. فقط موفقیت تأییدشده Payment را موفق می‌کند و Order را به `QUEUED` می‌برد.
۷. نتیجه انتقال نامعلوم به‌عنوان موفقیت تلقی نمی‌شود و پیش از Retry نیازمند تطبیق است.

## ۴. مدیریت کاتالوگ و افزودنی‌ها

۱. مدیر از `/management/catalog` دسته‌بندی و غذا ایجاد یا ویرایش می‌کند.
۲. افزودنی عمومی از بخش AddOn ایجاد، ویرایش یا غیرفعال می‌شود.
۳. مدیر هنگام ویرایش غذا، افزودنی‌ها را در `addon_links` متصل می‌کند. قیمت در `MenuItemAddon.price` ذخیره می‌شود؛ در نتیجه یک AddOn می‌تواند در دو غذا قیمت متفاوت داشته باشد.
۴. Backend افزودنی‌های غیرفعال یا Linkهای نامجاز را از منوی مشتری حذف می‌کند. غیرفعال‌سازی، Snapshot سفارش‌های گذشته را تغییر نمی‌دهد.
۵. مواد اولیه در منوی عمومی و جزئیات غذا نمایش داده می‌شوند؛ CRUD مدیریتی کامل مواد اولیه در پنل React موجود نیست و مسیر مدیریت فعلی آن‌ها Django Admin است.

## ۵. مدیریت کارکنان

۱. مدیر از `/management/staff` حساب عملیاتی جدید برای نقش `KITCHEN` یا `SERVICE` می‌سازد.
۲. Backend شماره یکتا، داده‌های ورودی و نقش مجاز را اعتبارسنجی می‌کند؛ تبدیل حساب CUSTOMER به Staff از این API مجاز نیست.
۳. حساب Manager باید از قبل با فرایند مورداعتماد Provision شده باشد؛ API Staff برای ایجاد Manager نیست.
۴. کارمند از `/staff/login` با OTP وارد می‌شود. Frontend از `GET /api/v1/customer-auth/staff/me/` نقش را می‌خواند و مسیر عملیاتی مناسب را نمایش می‌دهد.
۵. تغییر نقش یا فعال‌بودن حساب نشست‌های قبلی را با سازوکار Token Version بی‌اعتبار می‌کند.

## ۶. آشپزخانه و تحویل

۱. `KITCHEN` از `GET /api/v1/orders/kitchen/` سفارش‌های پرداخت‌شده فعال را دریافت می‌کند.
۲. آشپز برای هر OrderItem وضعیت `QUEUED → IN_PREPARATION → READY` را ثبت می‌کند.
۳. وضعیت کلی Order وقتی `READY` می‌شود که همه آیتم‌ها READY باشند.
۴. `SERVICE` از `GET /api/v1/orders/service/ready/` سفارش‌های آماده را می‌گیرد.
۵. نیروی سرویس پس از تأیید تحویل، `POST /api/v1/orders/service/orders/{order_id}/deliver/` را ارسال می‌کند. Backend سفارش را `COMPLETED` می‌کند و `delivered_at`، `delivered_by` و `OrderActivity` را ثبت می‌کند.
۶. `MANAGER` در Permissionهای Backend برای هر دو گردش عملیاتی مجاز است، اما رابط اصلی او `/management` است.

## ۷. گردش‌کارهای خارج از محدوده فعلی

- صفحه و API مدیریتی برای جست‌وجو و عملیات سفارش‌ها (`/management/orders`) وجود ندارد.
- Cancellation Request و چرخه Refund پیاده‌سازی نشده‌اند.
- انقضای خودکار و تطبیق کامل Paymentهای معلق پیاده‌سازی نشده‌اند.
- تاریخچه مستقل اعلان‌ها و Notification Attempt وجود ندارد.
- CRUD کامل مواد اولیه از پنل React مدیریت وجود ندارد.

برای مسیرهای دقیق، `backend/VALID_URLS.md` و `frontend/VALID_URLS.md` مرجع‌اند.
