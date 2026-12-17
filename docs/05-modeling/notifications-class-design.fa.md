# Notifications — وضعیت فعلی

در مخزن فعلی Django App مستقلی با نام `notifications` یا مدل‌های `Notification`، `NotificationAttempt` و `NotificationTemplate` وجود ندارد.

ارسال OTP از Customer Auth و از طریق `apps.customer_auth.services.sms.send_otp_sms` انجام می‌شود:

- Provider با نام `console` فقط برای توسعه است، به DEBUG جنگو نیاز دارد، شماره را Mask می‌کند و OTP را در Log Backend چاپ می‌کند.
- Provider با نام `kavenegar` از Verify Lookup API استفاده می‌کند و به `SMS_API_KEY`، `SMS_TEMPLATE_NAME` و Timeout تنظیم‌شده نیاز دارد.
- خطاهای Provider به `SMSDeliveryError` تبدیل می‌شوند و جزئیات خام Provider به مشتری برگردانده نمی‌شود.

خود OTP توسط Customer Auth ساخته و اعتبارسنجی می‌شود و وضعیت موقت آن در Redis قرار دارد. سرویس ارسال SMS مالک اعتبار OTP نیست.

وقتی محصول به تاریخچه تلاش ارسال، Template، Retry، Callback وضعیت تحویل، اعلان آماده‌شدن سفارش یا چند کانال ارتباطی نیاز پیدا کند، ایجاد Notifications App توجیه خواهد داشت. این قابلیت‌ها در MVP فعلی وجود ندارند.
