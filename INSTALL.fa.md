# راه‌اندازی تاریخچه پویای Git در README

این بسته دو فایل دارد:

- `scripts/update_project_history.py` — تولید گراف SVG و به‌روزرسانی بخش تاریخچه در README.
- `scripts/project_history_config.json` — تنظیم تعداد Commitها و معیار انتخاب نقاط عطف.

## نصب

فایل ZIP را مستقیماً در ریشه Repository استخراج کن؛ فایل‌ها باید در پوشه `scripts` قرار بگیرند.

## اجرا در PowerShell

از ریشه پروژه:

```powershell
git fetch --all --prune
python scripts/update_project_history.py
```

اسکریپت این دو فایل را تغییر می‌دهد یا ایجاد می‌کند:

- `README.md`
- `docs/assets/git-development-graph.svg`

## نکات مهم

- گراف از تاریخچه واقعی Git و تمام refهای محلی موجود ساخته می‌شود؛ برای تازه‌شدن اطلاعات Remote، ابتدا `git fetch` اجرا کن.
- نقاط عطف از تاریخچه `--first-parent` شاخه اصلی و بر اساس Mergeها و کلیدواژه‌های تنظیم‌شده انتخاب می‌شوند.
- برای تغییر تعداد Commitها یا معیارهای Timeline، فایل `scripts/project_history_config.json` را ویرایش کن.
- اسکریپت هیچ Branchای را حذف نمی‌کند و خودش `commit` یا `push` انجام نمی‌دهد.
- پس از اجرا، خروجی `git status --short` را بررسی و فایل‌های تولیدشده را قبل از Commit بازبینی کن.
