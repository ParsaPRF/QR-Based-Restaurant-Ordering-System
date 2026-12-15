# طراحی کلاس‌های Tables و Restaurant Settings

این سند بین مدل‌های پیاده‌سازی‌شده در ماژول Tables و مفهوم تنظیمات رستوران که هنوز در برنامه توسعه قرار دارد، تفاوت قائل می‌شود.

## ۱. `RestaurantTable` — پیاده‌سازی‌شده

**فیلدها**
- `id: UUID` — کلید اصلی.
- `table_number: string` — شناسه قابل‌نمایش و یکتای میز.
- `qr_token_digest: string | null` — Digest یکتای توکن QR فعلی؛ مقدار خام توکن ذخیره نمی‌شود.
- `access_code_hash: string` — خروجی Password Hasher برای کد دسترسی دستی شش‌رقمی.
- `is_active: boolean`
- `deactivated_at: datetime | null`
- `created_at: datetime`
- `updated_at: datetime`

**رفتارها**
- `rotate_qr_token()` توکن تصادفی و غیرقابل‌حدس جدید تولید می‌کند، فقط Digest آن را ذخیره می‌کند و مقدار خام را یک‌بار به فراخواننده برمی‌گرداند.
- `matches_qr_token(token)` توکن ورودی را با Digest ذخیره‌شده مقایسه می‌کند.
- `set_access_code(code)` قالب شش‌رقمی را اعتبارسنجی و نسخه Hash‌شده آن را ذخیره می‌کند.
- `check_access_code(code)` کد ورودی را با Hash ذخیره‌شده بررسی می‌کند.
- `activate()` میز را دوباره فعال می‌کند.
- `deactivate()` میز را غیرفعال کرده و نشست‌های فعال آن را باطل می‌کند.

**قواعد**
- توکن QR باید غیرقابل‌حدس باشد و فقط به‌صورت Digest ذخیره شود.
- با چرخاندن (Rotate) توکن QR، توکن قبلی نامعتبر می‌شود.
- کد دسترسی دستی دقیقاً شش رقم دارد و هرگز به‌صورت متن خام ذخیره نمی‌شود.
- میز غیرفعال نمی‌تواند نشست جدید ایجاد کند یا سفارش جدید بپذیرد.
- غیرفعال‌کردن میز، نشست‌های فعال آن را باطل می‌کند؛ سوابق تاریخی حفظ می‌شوند.
- به دلیل استفاده از `PROTECT` در رابطه نشست و میز، میزی که نشست به آن ارجاع می‌دهد قابل حذف نیست.

<!-- BEGIN: table-qr-admin-model-fa -->
## مدیریت کد QR از طریق Django Admin — پیاده‌سازی‌شده

Action با عنوان `Rotate QR token for one selected table` در فهرست Restaurant Tables پنل Django Admin قرار دارد. برای اجرای آن باید دقیقاً یک میز انتخاب شود. اجرای Action توکن QR جدید می‌سازد، پیش‌نمایش PNG و نشانی مشتری را نمایش می‌دهد.

نشانی بر اساس الگوی `FRONTEND_BASE_URL/q/<token>` ساخته می‌شود. توکن خام با `secrets.token_urlsafe(32)` تولید می‌شود؛ متد `RestaurantTable.rotate_qr_token()` فقط SHA-256 Digest آن را در فیلد `qr_token_digest` ذخیره می‌کند و مقدار خام را فقط یک‌بار برمی‌گرداند. تطبیق توکن با مقایسه زمان‌ثابت انجام می‌شود. با Rotate کردن، Digest قبلی جایگزین و QR چاپ‌شده قبلی بلافاصله نامعتبر می‌شود.

صفحه نتیجه لینک‌های `Download QR Code (PNG)` و `Back to Tables` را دارد. پیش از تولید QR قابل چاپ، مقدار `FRONTEND_BASE_URL` را روی نشانی‌ای تنظیم کنید که دستگاه مشتری به آن دسترسی داشته باشد؛ `localhost` در گوشی به خود گوشی اشاره می‌کند، نه سرور رستوران.
<!-- END: table-qr-admin-model-fa -->

## ۲. `TableSession` — پیاده‌سازی‌شده

**فیلدها**
- `id: UUID` — کلید اصلی.
- `table: FK(RestaurantTable)` — اجباری؛ حذف میز محافظت می‌شود.
- `customer: FK(User) | null` — مشتری احراز هویت‌شده و اختیاری؛ با حذف کاربر، این ارجاع `NULL` می‌شود.
- `token_digest: string` — Digest یکتای توکن نشست.
- `status: ACTIVE | EXPIRED | REVOKED`
- `created_at: datetime`
- `last_activity_at: datetime`
- `expires_at: datetime`
- `revoked_at: datetime | null`

**رفتارها**
- `generate_token()` توکن نشست را تولید می‌کند و فقط Digest آن را ذخیره می‌کند.
- `is_valid()` فعال‌بودن نشست و منقضی‌نشدن آن را بررسی می‌کند.
- `can_place_orders()` اعتبار نشست و فعال‌بودن میز مربوطه را بررسی می‌کند.
- `revoke()` نشست را باطل کرده و زمان ابطال را ثبت می‌کند.

**قواعد**
- نشست فقط پس از شناسایی موفق میز از طریق QR یا ورود دستی ایجاد می‌شود.
- توکن خام نشست به Client برگردانده می‌شود؛ فقط Digest آن در دیتابیس نگهداری می‌شود.
- Client برای Endpointهایی که به میز نیاز دارند، توکن را در هدر `X-Table-Session` ارسال می‌کند.
- نشست در ابتدا به‌صورت ناشناس ایجاد می‌شود. پس از احراز هویت با OTP، مشتری به آن متصل می‌شود.
- نشست متصل‌شده به یک مشتری نباید به مشتری دیگری منتقل شود.
- معتبر بودن نشست میز به‌تنهایی برای ثبت سفارش کافی نیست؛ مشتری باید احراز هویت شده و به همان نشست متصل باشد.
- غیرفعال‌کردن میز، نشست‌های فعال آن را باطل می‌کند.
- نشست منقضی‌شده باید منقضی تلقی شود و امکان استفاده از آن برای Checkout وجود ندارد.

**Indexها**
- ترکیب Table + Status + Expiry.
- ترکیب Customer + Status.

## ۳. `RestaurantSettings` — پیاده‌سازی‌شده

در MVP یک رکورد منطقی برای تنظیمات رستوران در اپ مستقل `restaurant_settings` نگهداری می‌شود.

**فیلدها**
- `opening_time: time`
- `closing_time: time`
- `orders_enabled: boolean`
- `timezone: string`
- `updated_at: datetime`

**رفتارها**
- `is_within_business_hours(now)`
- `can_accept_new_orders(now)`

**قاعده**

پذیرش سفارش جدید فقط زمانی مجاز است که `orders_enabled = true` باشد و زمان محلی رستوران در بازه نیمه‌باز `[opening_time, closing_time)` قرار بگیرد. ساعت شروع باید قبل از ساعت پایان باشد؛ عبور از نیمه‌شب، برنامه هفتگی و روزهای تعطیل در MVP پشتیبانی نمی‌شوند. تنظیمات از Django Admin مدیریت می‌شوند.

## نمودار کلاس

```mermaid
classDiagram
    class RestaurantTable {
      UUID id
      string table_number
      string qr_token_digest
      string access_code_hash
      bool is_active
      datetime deactivated_at
      rotate_qr_token()
      matches_qr_token(token)
      set_access_code(code)
      check_access_code(code)
      activate()
      deactivate()
    }

    class TableSession {
      UUID id
      string token_digest
      string status
      datetime created_at
      datetime last_activity_at
      datetime expires_at
      datetime revoked_at
      generate_token()
      is_valid()
      can_place_orders()
      revoke()
    }

    class User
    RestaurantTable "1" --> "0..*" TableSession : owns
    User "0..1" --> "0..*" TableSession : attached customer
```

## تصمیم‌های باز

- امکان عبور ساعات کاری از نیمه‌شب و نحوه مدیریت روزهای تعطیل.
- Rotate کردن QR از طریق Action پنل Django Admin انجام می‌شود و به انتخاب دقیقاً یک میز نیاز دارد.
- پشتیبانی از چند رستوران خارج از محدوده MVP فعلی است؛ نسخه فعلی تک‌رستورانی است.
- API عمومی برای خواندن تنظیمات رستوران خارج از محدوده MVP است؛ منو و تاریخچه سفارش حتی هنگام توقف سفارش‌گیری در دسترس می‌مانند.
