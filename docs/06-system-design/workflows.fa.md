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

## ۴. آشپزخانه و پیگیری مشتری

۱. کارکنان با OTP وارد می‌شوند؛ API آشپزخانه به `is_staff` جنگو نیاز دارد.
۲. صف آشپزخانه فقط Orderهایی را برمی‌گرداند که Payment موفق و وضعیت مجاز دارند.
۳. کارمند وضعیت هر آیتم را از `QUEUED` به `IN_PREPARATION` و سپس `READY` تغییر می‌دهد.
۴. وقتی همه آیتم‌ها READY شوند، وضعیت کلی Order نیز READY می‌شود.
۵. Staff می‌تواند Order را تکمیل کند؛ کد فعلی نقش مستقل Kitchen/Manager ندارد.
۶. جزئیات سفارش مشتری و صف آشپزخانه با REST Polling هر پنج ثانیه تازه می‌شوند.

## ۵. گردش‌کارهای پیاده‌سازی‌نشده

بررسی لغو، آغاز/Verify Refund، انقضای خودکار پرداخت معلق، تاریخچه مستقل اعلان و نقش‌های تفصیلی کارکنان در Runtime فعلی وجود ندارند. نمودار مفهومی را مدرک وجود این جریان‌ها تلقی نکن.
