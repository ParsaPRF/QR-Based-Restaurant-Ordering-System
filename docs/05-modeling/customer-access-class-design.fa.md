# طراحی Customer Access — پیاده‌سازی فعلی

## `identity.User` — پیاده‌سازی شده

مدل سفارشی Django مبتنی بر `AbstractUser` با مشخصات زیر:

- `phone_number`: شماره اجباری و یکتا با اعتبارسنجی E.164؛ مقدار `USERNAME_FIELD`.
- `phone_verified_at`: زمان تأیید موفق شماره با OTP.
- `token_version`: نسل Token برای نامعتبرکردن JWTهای قبلی.
- `staff_role`: یکی از مقادیر `CUSTOMER`، `KITCHEN`، `SERVICE` یا `MANAGER` که Permissionهای عملیاتی DRF بررسی می‌کنند.
- فیلدهای استاندارد Django، گروه‌ها، مجوزها، `is_staff` و `is_superuser` حفظ شده‌اند.

## OTP Challenge — وضعیت Redis، نه Django Model

سرویس Customer Auth یک OTP شش‌رقمی رمزنگاری‌شده می‌سازد. فقط HMAC Digest آن با TTL برابر ۱۲۰ ثانیه در Redis ذخیره می‌شود. Verify یک‌بارمصرف است و با Lua Script به‌صورت اتمیک انجام می‌شود. حداکثر تلاش هر Challenge برابر پنج بار است.

محدودیت‌ها: پنج درخواست به‌ازای هر شماره در پنجره ثابت ۱۵ دقیقه‌ای؛ ۵۰ درخواست به‌ازای هر IP در همان بازه؛ Cooldown شماره برابر ۶۰ ثانیه. زمان Redis برای محاسبه پنجره استفاده می‌شود و در صورت قطع Redis، عملیات متوقف می‌شود.

## چرخه نشست JWT — پیاده‌سازی شده

- عمر Access Token: ده دقیقه؛ فقط در حافظه Frontend نگهداری می‌شود.
- عمر Refresh Token: هفت روز؛ در Cookie از نوع HttpOnly قرار می‌گیرد.
- چرخش Refresh و Blacklist کتابخانه SimpleJWT فعال‌اند.
- هر دو نوع Token شامل `token_version` کاربر هستند.
- `RevocationAwareJWTAuthentication` ابطال JTI و تطبیق Token Version را بررسی می‌کند.
- Logout دستگاه فعلی، JTI ارسالی را باطل و Refresh معتبر متعلق به همان User را Blacklist می‌کند.
- Logout-all با افزایش `token_version` نشست‌های قبلی را نامعتبر می‌کند.
- CSRF Token از Endpoint مربوط دریافت و در POSTهای احراز هویت با Header `X-CSRFToken` ارسال می‌شود.

## نشست میز، Context جداگانه است

`tables.TableSession` زمینه میز فعال را مشخص می‌کند. این مدل Digest Token، وضعیت Active/Expired/Revoked، زمان انقضا و رابطه اختیاری Customer دارد. Token خام در `sessionStorage` Frontend نگهداری و با Header `X-Table-Session` ارسال می‌شود. پس از OTP موفق، مشتری به نشست متصل می‌شود. نشست متصل به مشتری دیگر قابل واگذاری به فرد دیگری نیست.

## شکاف‌های باقی‌مانده

- OTP Challenge و وضعیت Rate Limit به‌عنوان سوابق Audit رابطه‌ای ذخیره نمی‌شوند.
- APIهای Backend برای Logout وجود دارند، اما کنترل خروج مشتری در UI فعلی مشاهده نشد.
- کارکنان همان جریان احراز هویت OTP مشتری را استفاده می‌کنند و سامانه اعتبارنامه جداگانه‌ای برای آن‌ها ندارد. مجوز عملیاتی با `staff_role` و کلاس‌های `IsKitchenStaff`/`IsServiceStaff` پیاده‌سازی شده است. Permissionهای جزئی برای CRUD مدیریتی هنوز خارج از پیاده‌سازی فعلی‌اند.
