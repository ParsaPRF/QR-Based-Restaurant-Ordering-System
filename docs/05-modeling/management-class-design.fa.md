# طراحی کلاس‌های Management — Dashboard و مرزهای Domain

**نوع سند:** طراحی مفهومی اولیه و مرجع تصمیم‌گیری؛ این سند نقشه دقیق کلاس‌های Runtime نیست. در نسخه `main@5876477`، `ManagementDashboardView`، سرویس خلاصه داشبورد و `IsManager` پیاده‌سازی شده‌اند و عملیات Catalog، Staff، Tables و Settings در APIهای Domain مالک قرار دارند. برخی DTOها، کلاس‌ها و قابلیت‌های پیشنهادی این سند هنوز بخشی از Runtime نیستند. برای وضعیت واقعی به [طراحی فعلی پنل مدیریت](../06-system-design/management-panel-design.fa.md)، [ساختار پروژه](../04-architecture/project-structure.fa.md) و [مرجع توابع View](../09-reference/view-function-reference.fa.md) مراجعه کنید.

## هدف

این سند ساختار Backend برای Feature فرانت‌اند در `/management` را توضیح می‌دهد. Django App با نام `management` فقط مسئول Dashboard و تجمیع‌های واقعاً مدیریتی است. CRUD کاتالوگ، میزها، کارکنان، سفارش و تنظیمات در Domain مالک باقی می‌ماند.

## احراز هویت و محدوده دسترسی مدیریتی

- حساب مدیر باید پیش از ورود توسط Superuser یا فرایند Provisioning مورداعتماد ایجاد شده، فعال باشد و `staff_role=MANAGER` داشته باشد. جریان OTP فقط مالکیت شماره را تأیید می‌کند و نقش مدیریتی اعطا نمی‌کند؛ شماره ناشناخته ممکن است در جریان فعلی به حساب `CUSTOMER` تبدیل شود و باید از پنل و APIهای مدیریت رد شود.
- `IsManager` یک Permission مشترک در `identity` است و باید روی تمام Endpointهای مدیریتی، چه در App `management` و چه در APIهای Domainهای مالک، اعمال شود. اتصال آن به Dashboard در نمودار کلاس‌ها نمونه‌ای از این استفاده مشترک است، نه محدود به Dashboard.
- API کارکنان در نسخه اول فقط حساب‌های `KITCHEN` و `SERVICE` را پوشش می‌دهد. حساب‌های `CUSTOMER` و `MANAGER`، حساب خود مدیر، ارتقای نقش به `MANAGER` و مجوزهای Django خارج از اختیار این جریان‌اند. این محدودیت باید سمت Backend enforce شود.
- صفحه Orders در نسخه اول Read-only است؛ جست‌وجو و مشاهده مجاز است، اما تغییر وضعیت، تأیید تحویل، لغو و Refund از این صفحه انجام نمی‌شود.
- کد دسترسی میز فقط به‌صورت خام هنگام ایجاد/بازنشانی نمایش داده می‌شود و Hash آن ذخیره می‌شود. توکن QR فقط به‌صورت Digest نگهداری می‌شود؛ مقدار خام یا تصویر QR حاوی آن فقط در پاسخ همان عملیات ایجاد/Rotate ارائه می‌شود و پس از آن قابل بازیابی نیست. Rotate توکن قبلی را باطل می‌کند؛ مقادیر خام نباید وارد Log یا پیام خطا شوند. غیرفعال‌سازی میز باید از Domain `tables` عبور کند تا نشست‌های فعال باطل شوند. بازنشانی کد، Rotate QR و فعال/غیرفعال‌سازی میز به تأیید صریح نیاز دارند.

## کلاس‌های مرکزی پیشنهادی

| کلاس | مسئولیت | محل پیشنهادی |
|---|---|---|
| `ManagementDashboardView` | دریافت درخواست Dashboard، اعمال Permission و برگرداندن پاسخ | `apps/management/views/` |
| `ManagementDashboardService` | اجرای Queryهای تجمیعی خواندنی از Domainها و محاسبه شاخص‌ها | `apps/management/services/` |
| `ManagementDashboardSerializer` | اعتبارسنجی/سریال‌سازی DTO خروجی Dashboard | `apps/management/serializers/` |
| `DashboardSummary` | ساختار داده محاسباتی و غیرماندگار پاسخ | DTO در لایه Service یا Serializer |
| `IsManager` | مجوز DRF مشترک برای تمام APIهای مدیریتی، از جمله APIهای قرارگرفته در Domainهای مالک | `apps/identity/permissions.py` |

این کلاس‌ها پیشنهاد طراحی هستند؛ هنگام پیاده‌سازی می‌توان نام فایل یا شکل Function/Class را با الگوی واقعی کد هماهنگ کرد، بدون تغییر مرز مسئولیت‌ها.

## DashboardSummary — DTO محاسباتی

فیلدهای اولیه پیشنهادی:

| فیلد | معنا |
|---|---|
| `business_date` | تاریخ محلی رستوران بر اساس Timezone تنظیم‌شده |
| `generated_at` | زمان تولید پاسخ |
| `today_order_count` | تعداد سفارش‌های ایجادشده در روز محلی جاری |
| `pending_payment_count` | تعداد سفارش‌های دارای وضعیت `PENDING_PAYMENT` در لحظه خواندن |
| `queued_count` | تعداد سفارش‌های جاری در `QUEUED` |
| `in_preparation_count` | تعداد سفارش‌های جاری در `IN_PREPARATION` |
| `ready_count` | تعداد سفارش‌های جاری در `READY` |
| `completed_today_count` | تعداد سفارش‌های تحویل‌شده در روز محلی جاری، با مبنای `delivered_at` |
| `active_menu_item_count` | تعداد غذاهای قابل نمایش در منوی عمومی (`is_available=True` و دسته‌بندی فعال) |
| `active_table_count` | تعداد میزهای فعال |
| `orders_enabled` | وضعیت فعال‌بودن پذیرش سفارش |
| `opening_time` / `closing_time` | ساعت کاری تنظیم‌شده |
| `timezone` | منطقه زمانی مرجع Dashboard |

`today_order_count` همه سفارش‌های ایجادشده در روز محلی جاری را بر اساس `created_at` می‌شمارد و سفارش‌های `PENDING_PAYMENT` را نیز شامل می‌شود. شمارنده‌های وضعیت جاری (`pending_payment_count`، `queued_count`، `in_preparation_count` و `ready_count`) Snapshot لحظه تولید پاسخ‌اند و به سفارش‌های ایجادشده امروز محدود نیستند. `completed_today_count` بر اساس `delivered_at` و روز محلی رستوران محاسبه می‌شود. `active_menu_item_count` فقط MenuItemهای قابل نمایش با `is_available=True` و Category فعال را می‌شمارد. تعریف Query و Pagination در قرارداد API زمان پیاده‌سازی نهایی می‌شود.

### مواردی که در نسخه اول Dashboard نمی‌آیند

- «درآمد» یا سود مالی؛ هنوز چرخه Refund و قواعد تطبیق مالی کامل نیست.
- موجودی انبار یا هشدار کمبود مواد اولیه؛ مدل Inventory در دامنه فعلی وجود ندارد.
- KPI عملکرد کارکنان؛ معیارهای آن تعریف نشده‌اند.

## جریان درخواست

```mermaid
sequenceDiagram
    participant M as Manager
    participant FE as React /management
    participant AUTH as Customer Auth فعلی
    participant VIEW as ManagementDashboardView
    participant PERM as IsManager
    participant SVC as ManagementDashboardService
    participant DB as PostgreSQL / Domain Models
    Note over M,AUTH: حساب MANAGER باید پیشاپیش توسط Superuser یا Provisioning مورداعتماد ایجاد و فعال شده باشد.
    M->>FE: ورود شماره و OTP
    FE->>AUTH: OTP Request / Verify
    AUTH-->>FE: Access JWT و Refresh Cookie
    FE->>AUTH: GET staff/me/
    alt پروفایل متعلق به حساب فعال با نقش MANAGER است
        AUTH-->>FE: staff_role=MANAGER
        FE->>VIEW: GET management/dashboard + Bearer
        VIEW->>PERM: بررسی User فعال با نقش MANAGER
        PERM-->>VIEW: اجازه
        VIEW->>SVC: ساخت DashboardSummary
        SVC->>DB: Query خواندنی Orders / Catalog / Tables / Settings
        DB-->>SVC: داده‌های Aggregate
        SVC-->>VIEW: DTO
        VIEW-->>FE: JSON Dashboard
    else شماره ناشناخته، حساب غیرفعال یا نقش غیر از MANAGER
        AUTH-->>FE: رد پروفایل / عدم دسترسی
        FE-->>M: ورود به پنل مدیریت رد می‌شود
    end
```

## مالکیت CRUD در Domainها

| بخش رابط مدیریت | Domain مالک | عملیات هدف |
|---|---|---|
| Catalog | `catalog` | Category، MenuItem، Ingredient، Addon و روابط/قیمت‌ها |
| Tables | `tables` | RestaurantTable، فعال‌سازی/غیرفعال‌سازی با ابطال نشست، کد دسترسی و Rotate QR با نمایش یک‌باره Secret |
| Staff | `identity` | ایجاد/ویرایش/غیرفعال‌سازی فقط حساب‌های `KITCHEN` و `SERVICE` |
| Orders | `orders` | جست‌وجو، فیلتر و مشاهده Read-only؛ بدون تغییر وضعیت یا تأیید تحویل در نسخه اول |
| Settings | `restaurant_settings` | پروفایل عمومی، ساعت کاری، Timezone و `orders_enabled` |

بسته‌های `management_api/` در هر Domain محل پیشنهادی View، Serializer، URL و در صورت نیاز Serviceهای مخصوص جریان مدیریت‌اند. Modelها و قواعد اعتبارسنجی اصلی در همان Domain می‌مانند.

## اصول وابستگی

۱. `management` می‌تواند برای Dashboard به مدل‌ها/Serviceهای Domainها وابستگی خواندنی داشته باشد؛ Domainها نباید به `management` وابسته شوند.
۲. عملیات نوشتن از API همان Domain عبور می‌کند و از Serviceهای مالک استفاده می‌کند.
۳. منطق قیمت، دسترس‌پذیری، Snapshot سفارش، Verify پرداخت و تغییر وضعیت سفارش در Management تکرار نمی‌شود.
۴. در Dashboard، Queryها Aggregate و Read-only باشند؛ N+1 و خواندن غیرضروری Relationها باید با `annotate`، `aggregate`، `select_related` یا `prefetch_related` کنترل شود.
۵. همه APIها مجوز Backend دارند. Route Guard فرانت‌اند فقط برای تجربه کاربری است.

## Persistence و Migration

در شروع، `DashboardSummary` فقط DTO حافظه‌ای است و هیچ Django Model یا Migration ایجاد نمی‌کند. اگر بعداً نیاز به ذخیره ترجیحات داشبورد، گزارش‌های ذخیره‌شده یا Audit Log مدیریتی ایجاد شد، هر نیاز باید جداگانه تحلیل و در ADR/Model مستقل مستند شود.

## اسناد مرتبط

- [نمودار یکپارچه کلاس‌ها](class-diagrams.fa.md)
- [طراحی پنل مدیریت](../06-system-design/management-panel-design.fa.md)
- [ADR-0009](../07-decisions/0009-management-interface-and-backend-boundaries.fa.md)
