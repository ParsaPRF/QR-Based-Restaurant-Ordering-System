# گردش‌کارهای سیستم — MVP فعلی

## ۱. QR و زمینه میز

۱. مدیر RestaurantTable را ایجاد و کد دستی شش‌رقمی آن را در Django Admin تنظیم می‌کند.
۲. دقیقاً یک میز انتخاب می‌شود و Action با نام `Rotate QR token for one selected table` اجرا می‌شود.
۳. Django توکن تصادفی QR تولید می‌کند، فقط Digest آن را ذخیره می‌کند و PNG مربوط به `FRONTEND_BASE_URL/q/<token>` را می‌سازد.
۴. مشتری QR را اسکن می‌کند یا شماره میز/کد دسترسی را وارد می‌کند.
۵. Backend میز را اعتبارسنجی می‌کند، تلاش‌های دستی را با Redis محدود می‌کند و TableSession می‌سازد.
۶. مرورگر Token خام TableSession را در `sessionStorage` نگهداری و در Header با نام `X-Table-Session` ارسال می‌کند.
۷. غیرفعال‌کردن میز نشست‌های فعال آن را باطل می‌کند. TTL پیش‌فرض TableSession چهار ساعت است.

## ۲. احراز OTP و بازیابی نشست

۱. Frontend ابتدا CSRF Token می‌گیرد.
۲. مشتری درخواست OTP می‌دهد. Redis محدودیت Fixed Window شماره/IP و Cooldown را اتمیک بررسی و HMAC Digest کد را با TTL برابر ۱۲۰ ثانیه ذخیره می‌کند.
۳. سرویس SMS از Provider تنظیم‌شده استفاده می‌کند. در Docker Demo محلی، `SMS_PROVIDER=console` کد را در Log Backend چاپ می‌کند و فقط در DEBUG مجاز است. Kavenegar به API Key و Template نیاز دارد.
۴. مشتری OTP را همراه CSRF ارسال می‌کند. Redis کد را به‌صورت اتمیک Verify و مصرف می‌کند؛ حداکثر پنج تلاش مجاز است.
۵. Backend، `identity.User` را می‌سازد/بازیابی می‌کند، Access JWT ده‌دقیقه‌ای برمی‌گرداند و Refresh Cookie هفت‌روزه HttpOnly تنظیم می‌کند.
۶. Frontend Access را در حافظه نگه می‌دارد و Customer را به TableSession فعال متصل می‌کند.
۷. بعد از Reload یا انقضای Access، Frontend با Cookie و CSRF عملیات Refresh را انجام می‌دهد. Refreshها Rotate و Token قبلی Blacklist می‌شود.
۸. Logout، JTI فعلی و Refresh متناظر را باطل می‌کند؛ Logout-all مقدار `token_version` را افزایش می‌دهد.

## ۳. Checkout و پرداخت

۱. Frontend شناسه MenuItem/AddOn و تعدادها را همراه `Idempotency-Key` و `X-Table-Session` می‌فرستد.
۲. Backend هویت مشتری، اتصال نشست به همان مشتری، وضعیت میز، `orders_enabled`، ساعت/منطقه زمانی رستوران و موجودبودن/قیمت جاری Catalog را بررسی می‌کند.
۳. Backend مبلغ را با Decimal و تومان محاسبه می‌کند، Snapshot می‌سازد و یک Order و یک Payment منطقی را در Transaction دیتابیس ایجاد می‌کند.
۴. Frontend درخواست آغاز پرداخت می‌دهد. آداپتور Payments یک PaymentAttempt می‌سازد و URL پرداخت زرین‌پال را دریافت می‌کند.
۵. زرین‌پال مرورگر را با پارامترهای `Authority` و `Status` به GET Callback برمی‌گرداند.
۶. Backend PaymentAttempt را server-to-server با زرین‌پال Verify می‌کند. فقط موفقیت تأییدشده Payment را موفق می‌کند و Order را به `QUEUED` می‌برد.
۷. نتیجه انتقال نامعلوم به‌عنوان موفقیت تلقی نمی‌شود و پیش از Retry نیازمند تطبیق است.

## ۴. کارکنان، آشپزخانه و تحویل

۱. مدیر از Django Admin حساب کارکنان را با شماره، نام، نام خانوادگی و `staff_role` می‌سازد. `is_staff` فقط مجوز ورود به Django Admin است و برای دسترسی عملیاتی لازم نیست.
۲. کارکنان از OTP مشترک استفاده می‌کنند. پس از ورود، Frontend با `GET /api/v1/customer-auth/staff/me/` نقش را می‌خواند؛ حساب `CUSTOMER` اجازه ورود به پنل کارکنان ندارد.
۳. نقش‌های عملیاتی عبارت‌اند از `KITCHEN`، `SERVICE` و `MANAGER`. نقش `MANAGER` به هر دو گردش عملیاتی دسترسی دارد.
۴. `KITCHEN` از `GET /api/v1/orders/kitchen/` سفارش‌های پرداخت‌شده فعال و سفارش‌های تحویل‌شده همان روز را می‌گیرد. آشپزخانه مجاز به تحویل یا تکمیل سفارش نیست.
۵. آشپز برای هر OrderItem وضعیت `QUEUED → IN_PREPARATION → READY` را ثبت می‌کند. وضعیت Order وقتی `READY` می‌شود که همه آیتم‌ها READY باشند؛ در همان لحظه `ready_at` مقدار می‌گیرد.
۶. `SERVICE` از `GET /api/v1/orders/service/ready/` سفارش‌های آماده را می‌گیرد. ترتیب پیش‌فرض بر اساس قدیمی‌ترین `ready_at` است.
۷. نیروی سرویس پس از تأیید تحویل، `POST /api/v1/orders/service/orders/{order_id}/deliver/` را ارسال می‌کند. Backend وضعیت Order را `COMPLETED` می‌کند و `delivered_at` و `delivered_by` را ذخیره می‌کند.
۸. `OrderActivity` رویدادهای تغییر وضعیت آیتم، آماده‌شدن سفارش و تحویل را با Actor، Order، زمان و وضعیت قبل/بعد ثبت می‌کند.
۹. رابط‌های Kitchen و Service با REST Polling پنج‌ثانیه‌ای تازه می‌شوند. Kitchen زمان انتظار را از `created_at` و Service زمان انتظار پس از آماده‌شدن را از `ready_at` محاسبه می‌کند.

## ۵. گردش‌کارهای پیاده‌سازی‌نشده

بررسی لغو، آغاز/Verify Refund، انقضای خودکار پرداخت معلق، تاریخچه مستقل اعلان و پنل مدیریتی React در Runtime فعلی وجود ندارند. نقش‌های عملیاتی Kitchen/Service/Manager پیاده‌سازی شده‌اند، اما این نقش‌ها معادل پنل مدیریت کامل رستوران نیستند. نمودار مفهومی را مدرک وجود جریان‌های پیاده‌سازی‌نشده تلقی نکن.
