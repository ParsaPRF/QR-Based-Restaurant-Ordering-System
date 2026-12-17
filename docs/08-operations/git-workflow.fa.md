# گردش‌کار Git

## الگوی نام‌گذاری Branch

- `feature/<name>` — قابلیت جدید.
- `fix/<name>` — رفع باگ.
- `refactor/<name>` — بازآرایی داخلی.
- `test/<name>` — تغییرات صرفاً تست.
- `docs/<name>` — مستندات.
- `chore/<name>` — نگهداشت و پیکربندی.

فهرست ثابت Branchها را در مستندات نگه ندار؛ وضعیت زنده Repository مرجع است.

## روال پیشنهادی

۱. از `main` به‌روز با Working Tree تمیز شروع کن.
۲. برای هر کار یک Branch متمرکز بساز.
۳. تا حد امکان تغییرات نامرتبط کد و مستندات را در Commitهای جدا ثبت کن.
۴. بررسی‌ها و تست‌های مرتبط را اجرا کن.
۵. در صورت وجود نسخه فارسی/انگلیسی جفت، هر دو را در همان تغییر هماهنگ کن.
۶. `git diff --check`، `git status` و فهرست Commitهای نهایی را بازبینی کن.
۷. Branch را Push کن و طبق فرآیند توافق‌شده Repository به `main` Merge کن.

## Conventional Commits

```text
feat(catalog): add menu item availability filter
fix(auth): preserve customer session between orders
docs(api): align documented endpoints with Django URLs
test(payments): cover duplicate callback handling
chore(ci): add backend and frontend checks
```

## بستن خودکار GitHub Issue

در پیام Commit یا Merge می‌توان از Keyword بستن Issue استفاده کرد:

```text
fix: preserve customer session - Closes #1
```

GitHub وقتی Commit/Merge دارای این Keyword به Branch پیش‌فرض مخزن برسد، Issue مربوط را می‌بندد. Push کردن چنین پیامی فقط روی Feature Branch به‌تنهایی Issue را نمی‌بندد. شماره Issue باید معتبر و متعلق به همان Repository باشد (یا Repository صریحاً مشخص شود).

## نکات ایمنی

- هرگز `.env`، `.env.docker`، Credential، OTP یا داده مشتری را Stage نکن.
- قبل از هر Commit، `git diff --cached` را بررسی کن.
- روی Branch مشترک بدون هماهنگی Force Push نکن.
