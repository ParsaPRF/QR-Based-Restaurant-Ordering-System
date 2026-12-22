# ساختار پروژه — Snapshot نهایی پنل مدیریت

**نسخه مرجع:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶

این سند ساختار موجود در همین Snapshot را توصیف می‌کند. ماژول‌های موجود را از ایده‌های احتمالی آینده جدا کرده‌ایم؛ پوشه یا App آینده در اینجا به‌عنوان قابلیت موجود معرفی نمی‌شود.

## ساختار اصلی مخزن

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
│   │   ├── payments/
│   │   └── management/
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
│   ├── nginx.conf
│   └── vite.config.js
├── infra/docker/compose.yaml
├── docs/
├── .env.example
└── .env.docker.example
```

## مسئولیت Django Appها

| App | مسئولیت موجود |
|---|---|
| `identity` | User سفارشی، نقش عملیاتی، اعتبارسنجی/مجوزهای هویت و Token Version |
| `customer_auth` | CSRF، OTP، Provider پیامک، Redis Rate Limit، JWT Refresh و Logout |
| `catalog` | Category، MenuItem، AddOn، MenuItemAddon، Ingredient، MenuItemIngredient و منوی عمومی |
| `tables` | RestaurantTable، QR token، کد دسترسی و TableSession |
| `restaurant_settings` | پروفایل عمومی، ساعت کاری، Timezone، پذیرش سفارش و API مدیریتی تنظیمات |
| `orders` | Order، OrderItem، Snapshot افزودنی، Checkout، صف Kitchen، تحویل Service و OrderActivity |
| `payments` | Payment، PaymentAttempt، درخواست پرداخت و Verify درگاه |
| `management` | Dashboard و Serializerهای مدیریتی؛ عملیات دامنه‌ای در App مالک همان داده باقی می‌ماند |

`management` مالک مدل Category، MenuItem، User، Table یا RestaurantSettings نیست؛ فقط APIهای مدیریتی را در Namespace مشترک `/api/v1/management/` منتشر می‌کند.

## Featureهای Frontend

| Feature | مسئولیت |
|---|---|
| `authentication` | OTP و وضعیت احراز هویت |
| `catalog` | منو و جزئیات غذا |
| `customer` | ورود به میز و تجربه مشتری |
| `cart` | سبد خرید |
| `checkout` | ثبت سفارش و پرداخت |
| `orders` | تاریخچه و جزئیات سفارش |
| `staff` | ورود کارکنان، Kitchen و Service |
| `management` | Dashboard، Catalog، AddOn، Staff، Tables و Settings |
| `shared` | API Client، ابزارها، اجزا و منطق مشترک |

## زیرساخت و مرزهای Runtime

Compose چهار سرویس `db`، `redis`، `backend` و `frontend` دارد. Backend با Gunicorn اجرا می‌شود؛ Nginx در Container فرانت‌اند فایل‌های React را ارائه و مسیرهای `/api/` و `/admin/` را به Backend هدایت می‌کند. Volumeهای PostgreSQL، Media و Static پایدارند؛ Redis در پیکربندی فعلی Demo با Persistence خاموش اجرا می‌شود.

## مواردی که هنوز ماژول مستقل یا قابلیت کامل نیستند

- App مستقل `notifications` یا تاریخچه اعلان‌ها وجود ندارد؛ OTP از Serviceهای `customer_auth` ارسال می‌شود.
- App مستقل `staff_access` وجود ندارد؛ نقش‌ها و Permissionها در `identity` تعریف شده‌اند.
- پنل React برای مدیریت سفارش‌ها (`/management/orders`) و API تجمیعی مدیریتی سفارش‌ها در این Snapshot وجود ندارد.
- CRUD کامل مواد اولیه در پنل React مدیریت وجود ندارد؛ مدیریت فعلی آن‌ها از Django Admin انجام می‌شود.
- Cancellation/Refund و فرایند کامل انقضای خودکار Payment معلق پیاده‌سازی نشده‌اند.

برای Routeها به `backend/VALID_URLS.md` و `frontend/VALID_URLS.md` مراجعه کنید. برای توضیح اتصال سرویس‌ها، `architecture-overview.fa.md` و راهنمای فنی Portfolio را ببینید.
