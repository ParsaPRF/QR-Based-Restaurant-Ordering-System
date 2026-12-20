# ساختار پروژه — وضعیت فعلی و توسعه آینده

این سند بین مسیرهای موجود در مخزن و ماژول‌های احتمالی آینده تفاوت می‌گذارد. برای ساختار امروز، Tree واقعی Repository مرجع است.

## ساختار فعلی مخزن

```text
.
├── backend/
│   ├── apps/
│   │   ├── identity/
│   │   ├── customer_auth/
│   │   ├── catalog/
│   │   ├── tables/
│   │   ├── restaurant_settings/
│   │   ├── orders/
│   │   └── payments/
│   ├── config/
│   ├── tests/
│   ├── Dockerfile
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/app/
│   ├── src/features/
│   ├── src/shared/
│   ├── Dockerfile
│   └── nginx.conf
├── infra/docker/compose.yaml
├── docs/
├── .env.example
└── .env.docker.example
```

## مالکیت Django Appها

| App | مسئولیت فعلی |
|---|---|
| `identity` | مدل مشترک و سفارشی User جنگو |
| `customer_auth` | OTP، ارسال SMS، Rate Limit در Redis، چرخه JWT و ابطال Token |
| `catalog` | Category، MenuItem، Addon، MenuItemAddon و منوی عمومی |
| `tables` | RestaurantTable، TableSession و دسترسی QR/دستی |
| `restaurant_settings` | ساعت کاری، منطقه زمانی و پذیرش سفارش در رکورد تک‌نمونه |
| `orders` | Order/OrderItem/OrderItemAddon، Checkout و API مشتری/آشپزخانه |
| `payments` | Payment، PaymentAttempt و آداپتور زرین‌پال |

در مخزن فعلی Django App مستقلی با نام `staff_access` یا `notifications` نداریم. این مفاهیم فعلاً به شکل حداقلی با `is_staff` جنگو و سرویس SMS داخل `customer_auth` پوشش داده شده‌اند.

## Featureهای Frontend

پوشه‌های واقعی شامل `authentication`، `catalog`، `customer`، `cart`، `checkout`، `orders`، `staff` و `management` هستند. Routeهای مدیریت فعلاً Placeholder نمایش می‌دهند و پنل کامل React نیستند.

## زیرساخت

`infra/docker/compose.yaml` چهار سرویس `db`، `redis`، `backend` و `frontend` را تعریف می‌کند. Volumeهای نام‌دار داده PostgreSQL، Media و Static را نگه می‌دارند. Redis موقت است و Persistence آن عمداً خاموش است. Nginx، Frontend را ارائه می‌کند و مسیرهای `/api/` و `/admin/` را به Django می‌فرستد.

## ماژول‌های احتمالی آینده

- `staff_access`: فقط در صورت نیاز واقعی به مدل دامنه نقش/مجوز فراتر از `is_staff` و Django Groups.
- `notifications`: فقط در صورت افزودن تاریخچه ارسال، Template، Retry و اعلان‌های فراتر از OTP.
- `management`: اپلیکیشن برنامه‌ریزی‌شده برای داشبورد و هماهنگی درخواست‌های مدیریتی؛ درخت فعلی مخزن هنوز این App را ندارد. این App مالک مدل‌های Catalog، Tables، Orders یا Identity نخواهد بود.
- مدل و API لغو/Refund: پیش از معرفی این گردش‌کارها به‌عنوان قابلیت پیاده‌سازی‌شده لازم‌اند.

برای هماهنگی ظاهری با یک نمودار، پوشه خالی نساز. هنگام شروع پیاده‌سازی یک ماژول آن را ایجاد کن و همین سند را در همان تغییر به‌روز کن.
