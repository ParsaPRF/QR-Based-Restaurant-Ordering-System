# راهنمای CI (یکپارچه‌سازی مداوم)

Workflow مخزن در `.github/workflows/ci.yml` قرار دارد و با Push به `main`، `feature/**`، `fix/**`، `docs/**` و Pull Request به `main` اجرا می‌شود.

## Job مربوط به Backend

- Python 3.13
- سرویس PostgreSQL و Redis
- نصب `backend/requirements.txt`
- اجرای `python manage.py check`
- اجرای `python manage.py makemigrations --check --dry-run`
- اجرای `python manage.py test`

Secretهای Django/DB/Redis در CI فقط مقدارهای موقت تست هستند؛ آن‌ها را در `.env` واقعی کپی نکن.

## Job مربوط به Frontend

- Node.js 22
- `npm ci`
- `npm run lint`
- `npm run build`

## اجرای معادل در سیستم محلی

از فرمان‌های README ریشه یا Container Backend در Compose استفاده کن. تراکنش واقعی SMS و پرداخت در CI اجرا نمی‌شود و باید جداگانه با Sandbox/حساب مقصد بررسی شود.
