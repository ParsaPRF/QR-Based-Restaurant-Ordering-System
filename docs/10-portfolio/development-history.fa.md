# تاریخچه توسعه پروژه

**مبنای استخراج:** Git bundle ارسالی کاربر، شاخه `main` در Commit `5876477`  
**بازه:** ۳ تا ۲۲ دسامبر ۲۰۲۶  
**تعداد Commit در تاریخچه شاخه main:** ۹۹  
**تعداد Commit در مسیر first-parent ادغام‌ها:** ۴۸

این سند از تاریخچه Git استخراج شده است. تاریخ‌ها و Hashها در جدول ضمیمه با Git تطبیق داده شده‌اند. تاریخچه شامل Commitهای شاخه‌های ادغام‌شده نیز هست؛ به همین دلیل تعداد ۹۹ از تعداد Commitهای مسیر first-parent بیشتر است.

## نمای کلی مسیر توسعه

| تاریخ | مرحله | نتیجه قابل مشاهده در روند توسعه |
|---|---|---|
| ۳ دسامبر | آغاز مخزن و ساختار اولیه | ایجاد Initial Commit، پوشه مستندات و ساختار اصلی پروژه |
| ۴ دسامبر | پایه Backend و زیرساخت | تثبیت مستندات پایه، شروع تنظیمات Django، وابستگی‌ها و PostgreSQL با Compose |
| ۵ دسامبر | هویت و مدل کاربر | ایجاد User سفارشی مبتنی بر شماره تلفن و تکمیل تصمیم‌های معماری پایه |
| ۵ تا ۹ دسامبر | زیرساخت Redis | افزودن Redis و کلاینت مشترک برای نیازهای موقت و Rate Limit |
| ۹ تا ۱۰ دسامبر | احراز هویت و نشست‌ها | پیاده‌سازی OTP، سرویس پیامک، JWT، ابطال Token و خروج از یک یا همه نشست‌ها |
| ۱۱ تا ۱۲ دسامبر | آماده‌سازی Backend و Frontend | تکمیل وابستگی‌ها، پایه React و پشتیبانی Catalog و Media |
| ۱۲ تا ۱۴ دسامبر | منو، میز، Checkout و پرداخت | API عمومی منو، نشست امن میز، احراز هویت مشتری، Checkout و پرداخت؛ تکمیل MVP و Docker Demo |
| ۱۵ دسامبر | تجربه موبایل و QR | توسعه رابط کاربری رستوران، جزئیات سفارش و تولید QR قابل دریافت برای میزها |
| ۱۷ دسامبر | تثبیت جریان سفارش و عملیات | اصلاح ماندگاری نشست مشتری، بررسی مالکیت پرداخت، Kitchen و Service، برند GAIA ROOTS و صفحه About |
| ۱۹ دسامبر | مواد اولیه و OpenAPI | مدیریت مواد اولیه و نمایش آن‌ها، داده نمایشی GAIA ROOTS، Swagger و ReDoc |
| ۲۰ دسامبر | همگام‌سازی مستندات | اصلاح URLها و راهنماها و اضافه‌شدن تاریخچه توسعه خودکار به README |
| ۲۱ دسامبر | آغاز تکمیل پنل مدیریت | طراحی معماری مدیریت، Dashboard، کاتالوگ و مدیریت کارکنان |
| ۲۲ دسامبر | تکمیل پنل مدیریت | مدیریت میز و چرخه QR، تنظیمات رستوران، CRUD افزودنی‌ها و Merge نهایی روی main |

## نقاط عطف مهم در مسیر اصلی ادغام‌ها

| Commit | تاریخ | شرح |
|---|---|---|
| `9f5c652` | 2026-12-03 | Initial commit |
| `1d9d5da` | 2026-12-03 | create project structre |
| `45a70a6` | 2026-12-04 | merge: add project documentation baseline |
| `23570e2` | 2026-12-05 | merge: integrate backend foundation |
| `22fe31d` | 2026-12-05 | docs(adr): reorganize and document architectural decisions |
| `93c78ee` | 2026-12-05 | docs(architecture): align architecture documentation |
| `eae19dc` | 2026-12-05 | docs(system-design): update components and workflows |
| `e622bfd` | 2026-12-05 | docs(infrastructure): document Redis integration strategy |
| `17563d1` | 2026-12-05 | chore(infrastructure): add isolated Redis service |
| `e15332f` | 2026-12-05 | feat(backend): configure Redis connection |
| `9b69fea` | 2026-12-05 | feat(infrastructure): add shared Redis client |
| `0cca881` | 2026-12-09 | fix(infrastructure): validate Redis key components |
| `2129260` | 2026-12-09 | docs(auth): clarify OTP rate limiting policy |
| `851592f` | 2026-12-09 | build(backend): configure customer auth and SMS dependencies |
| `2c76a5a` | 2026-12-09 | feat(auth): implement OTP and SMS services |
| `6c2aa1e` | 2026-12-09 | feat(auth): implement OTP authentication and JWT revocation |
| `63e0bea` | 2026-12-10 | feat(auth): enforce JWT token versioning |
| `eef6d85` | 2026-12-10 | feat(auth): add current-session logout |
| `f96dc0c` | 2026-12-10 | docs(auth): document OTP and session policies |
| `61b0ab7` | 2026-12-10 | feat(auth): add logout from all devices |
| `d73fe40` | 2026-12-10 | chore(dev): configure django extensions |
| `a96c0d5` | 2026-12-10 | docs(modeling): remove legacy class design document |
| `fcf759c` | 2026-12-11 | chore(backend): finalize development dependencies and test formatting |
| `9437853` | 2026-12-12 | chore(git): ignore Node.js dependencies |
| `1c385d1` | 2026-12-12 | chore(backend): initialize catalog and media support |
| `9f32cc4` | 2026-12-12 | feat(catalog): add public catalog API |
| `b81bc64` | 2026-12-14 | merge: integrate frontend table flow |
| `eb4c5d7` | 2026-12-14 | merge: integrate checkout and payments |
| `e28fd16` | 2026-12-14 | merge: integrate MVP completion and Docker demo |
| `2590482` | 2026-12-14 | docs(readme): add Docker setup guide |
| `462dbcc` | 2026-12-15 | merge: integrate vegan mobile UI |
| `017c5fc` | 2026-12-15 | merge: add table QR code generation |
| `6f5ddc0` | 2026-12-15 | merge: update QR table documentation |
| `0c7c699` | 2026-12-17 | fix: resolve customer session persistence - Closes #1 |
| `bd21974` | 2026-12-17 | docs: align documentation with current implementation |
| `022a8d5` | 2026-12-17 | merge: fix payment ownership CI |
| `f8f9c74` | 2026-12-17 | merge: kitchen and service workflows |
| `10b2313` | 2026-12-17 | docs: update MVP handoff and staff workflow documentation |
| `5bf788d` | 2026-12-17 | merge: GAIA ROOTS branding and restaurant profile |
| `2776889` | 2026-12-17 | merge: GAIA ROOTS dynamic about page |
| `55f0f12` | 2026-12-19 | merge: ingredient management and GAIA ROOTS catalog |
| `d25c55d` | 2026-12-19 | merge: finalize API documentation and OpenAPI schema |
| `e885de8` | 2026-12-20 | changed UI icon |
| `7b0975e` | 2026-12-20 | docs: update project guide and URL references |
| `042ba36` | 2026-12-20 | docs: add automated project history and installation guide |
| `1cefa35` | 2026-12-20 | merge: align documentation with current implementation |
| `1677325` | 2026-12-21 | merge: add management panel architecture and staff provisioning |
| `5876477` | 2026-12-22 | merge: complete management panel implementation |


## نکته درباره تفسیر تاریخچه

- Commit `9f5c652` با پیام `Initial commit` ریشه تاریخچه این Snapshot است.
- Commit نهایی `5876477` در ۲۲ دسامبر ۲۰۲۶، Merge تکمیل Management Panel است.
- وجود Commit در Git به‌تنهایی به معنای تأیید عملکرد همه قابلیت‌ها در محیط واقعی نیست؛ وضعیت قابلیت‌ها باید در کنار Implementation Status و گزارش تست خوانده شود.
- فهرست کامل ۹۹ Commit در ضمیمه فنی این بسته آمده است. جدول بالا مسیر اصلی first-parent را برای فهم مرحله‌ای ارائه می‌کند.

## نحوه به‌روزرسانی

برای به‌روزرسانی این سند پس از Commitهای بعدی، از ریشه Repository اجرا کنید:

```powershell
git log main --reverse --date=short --format="%h|%cs|%s"
git log main --first-parent --reverse --date=short --format="%h|%cs|%s"
```

خروجی اول تاریخچه کامل شاخه main و خروجی دوم مسیر اصلی Commitها و Mergeها را می‌دهد. پیش از بازتولید این سند، شاخه، HEAD و تعداد Commitها را ثبت کنید.


## ضمیمه: فهرست کامل Commitهای تاریخچه شاخه main

| Hash | تاریخ | پیام Commit |
|---|---|---|
| `9f5c652` | 2026-12-03 | Initial commit |
| `0eb7278` | 2026-12-03 | Initial Docs directory |
| `1d9d5da` | 2026-12-03 | create project structre |
| `315cb3e` | 2026-12-04 | rename workdlows  to workflows |
| `0950abc` | 2026-12-04 | docs: restore complete project documentation |
| `94949cd` | 2026-12-04 | docs: add complete bilingual project documentation |
| `7bd2904` | 2026-12-04 | docs: finalize Toman money and gateway design |
| `d206cab` | 2026-12-04 | docs: add bilingual project README |
| `45a70a6` | 2026-12-04 | merge: add project documentation baseline |
| `56be4ec` | 2026-12-04 | merge: sync main into backend foundation |
| `eb65316` | 2026-12-04 | changed .env.example |
| `30a795e` | 2026-12-04 | build(backend): add initial Python dependencies |
| `3ec4af3` | 2026-12-04 | docs(backend): document Django configuration |
| `1cb5db7` | 2026-12-04 | build(infra): add PostgreSQL service with Docker Compose |
| `69e2451` | 2026-12-04 | build(backend): initialize Django project configuration |
| `d34702b` | 2026-12-05 | feat(identity): implement phone-based user model |
| `7b13c22` | 2026-12-05 | docs(identity): document custom user model |
| `77c1565` | 2026-12-05 | docs(identity): document custom user model |
| `23570e2` | 2026-12-05 | merge: integrate backend foundation |
| `22fe31d` | 2026-12-05 | docs(adr): reorganize and document architectural decisions |
| `93c78ee` | 2026-12-05 | docs(architecture): align architecture documentation |
| `eae19dc` | 2026-12-05 | docs(system-design): update components and workflows |
| `e622bfd` | 2026-12-05 | docs(infrastructure): document Redis integration strategy |
| `17563d1` | 2026-12-05 | chore(infrastructure): add isolated Redis service |
| `e15332f` | 2026-12-05 | feat(backend): configure Redis connection |
| `9b69fea` | 2026-12-05 | feat(infrastructure): add shared Redis client |
| `0cca881` | 2026-12-09 | fix(infrastructure): validate Redis key components |
| `2129260` | 2026-12-09 | docs(auth): clarify OTP rate limiting policy |
| `851592f` | 2026-12-09 | build(backend): configure customer auth and SMS dependencies |
| `2c76a5a` | 2026-12-09 | feat(auth): implement OTP and SMS services |
| `6c2aa1e` | 2026-12-09 | feat(auth): implement OTP authentication and JWT revocation |
| `63e0bea` | 2026-12-10 | feat(auth): enforce JWT token versioning |
| `eef6d85` | 2026-12-10 | feat(auth): add current-session logout |
| `f96dc0c` | 2026-12-10 | docs(auth): document OTP and session policies |
| `61b0ab7` | 2026-12-10 | feat(auth): add logout from all devices |
| `d73fe40` | 2026-12-10 | chore(dev): configure django extensions |
| `a96c0d5` | 2026-12-10 | docs(modeling): remove legacy class design document |
| `fcf759c` | 2026-12-11 | chore(backend): finalize development dependencies and test formatting |
| `00c9f33` | 2026-12-12 | feat(frontend): add initial React application foundation |
| `9437853` | 2026-12-12 | chore(git): ignore Node.js dependencies |
| `1c385d1` | 2026-12-12 | chore(backend): initialize catalog and media support |
| `9f32cc4` | 2026-12-12 | feat(catalog): add public catalog API |
| `f9bb4d9` | 2026-12-12 | Merge branch 'main' into feature/frontend-foundation |
| `71033dd` | 2026-12-12 | feat(frontend): integrate catalog API |
| `03b8529` | 2026-12-12 | feat(tables): add secure table access and sessions |
| `2e7db3e` | 2026-12-13 | feat(tables): implement table verification and sessions |
| `4aad4d7` | 2026-12-13 | Merge branch 'feature/frontend-foundation' into feature/frontend-table-flow |
| `50c881f` | 2026-12-14 | feat: connect customer auth and table session flow |
| `b81bc64` | 2026-12-14 | merge: integrate frontend table flow |
| `a718620` | 2026-12-14 | feat(orders): implement checkout, payments, and restaurant settings |
| `eb4c5d7` | 2026-12-14 | merge: integrate checkout and payments |
| `576bfe9` | 2026-12-14 | feat(mvp): complete checkout, payments, and Docker demo setup |
| `e28fd16` | 2026-12-14 | merge: integrate MVP completion and Docker demo |
| `2590482` | 2026-12-14 | docs(readme): add Docker setup guide |
| `30f0a03` | 2026-12-15 | feat(frontend): add vegan mobile restaurant theme |
| `076dbc8` | 2026-12-15 | feat(frontend): improve vegan order details and cart UI |
| `462dbcc` | 2026-12-15 | merge: integrate vegan mobile UI |
| `645ae2d` | 2026-12-15 | feat(tables): generate downloadable table QR codes |
| `017c5fc` | 2026-12-15 | merge: add table QR code generation |
| `6bb665c` | 2026-12-15 | docs(tables): document QR admin workflow |
| `6f5ddc0` | 2026-12-15 | merge: update QR table documentation |
| `05a0de9` | 2026-12-17 | fix(auth): preserve customer session between orders |
| `bf7f34b` | 2026-12-17 | fix(sms): apply configured Kavenegar timeout |
| `0c7c699` | 2026-12-17 | fix: resolve customer session persistence - Closes #1 |
| `4d2efe1` | 2026-12-17 | docs: align documentation with current implementation |
| `bd21974` | 2026-12-17 | docs: align documentation with current implementation |
| `b553b90` | 2026-12-17 | fix(payments): check payment ownership before gateway config |
| `022a8d5` | 2026-12-17 | merge: fix payment ownership CI |
| `5fba85c` | 2026-12-17 | feat(staff): implement kitchen and service workflows |
| `f8f9c74` | 2026-12-17 | merge: kitchen and service workflows |
| `10b2313` | 2026-12-17 | docs: update MVP handoff and staff workflow documentation |
| `9f1a26d` | 2026-12-17 | feat(restaurant): extend public restaurant profile |
| `79e81e1` | 2026-12-17 | feat(frontend): integrate GAIA ROOTS branding |
| `5bf788d` | 2026-12-17 | merge: GAIA ROOTS branding and restaurant profile |
| `8ebd96c` | 2026-12-17 | feat(restaurant): add dynamic GAIA ROOTS about page |
| `2776889` | 2026-12-17 | merge: GAIA ROOTS dynamic about page |
| `11c7916` | 2026-12-19 | feat(catalog): add ingredient management |
| `8b5f759` | 2026-12-19 | test(catalog): cover ingredient validation and visibility |
| `b3ad46d` | 2026-12-19 | docs(catalog): document ingredient management |
| `1b45e94` | 2026-12-19 | feat(catalog): add ingredient accordion to menu details |
| `1b06872` | 2026-12-19 | feat(catalog): add Persian GAIA ROOTS seed and documentation |
| `55f0f12` | 2026-12-19 | merge: ingredient management and GAIA ROOTS catalog |
| `b5928ac` | 2026-12-19 | feat(api): add OpenAPI documentation with Swagger and ReDoc |
| `b774fe1` | 2026-12-19 | docs: finalize API documentation and OpenAPI schema naming |
| `d25c55d` | 2026-12-19 | merge: finalize API documentation and OpenAPI schema |
| `e885de8` | 2026-12-20 | changed UI icon |
| `7b0975e` | 2026-12-20 | docs: update project guide and URL references |
| `042ba36` | 2026-12-20 | docs: add automated project history and installation guide |
| `f0795b6` | 2026-12-20 | docs: align documentation with current implementation |
| `1cefa35` | 2026-12-20 | merge: align documentation with current implementation |
| `caee82b` | 2026-12-21 | docs: add management panel architecture and staff provisioning |
| `1677325` | 2026-12-21 | merge: add management panel architecture and staff provisioning |
| `973ffa1` | 2026-12-21 | feat(management): implement manager dashboard |
| `ca1886e` | 2026-12-21 | feat(management): implement catalog management |
| `e0972ad` | 2026-12-21 | feat(management): implement staff management |
| `06694c6` | 2026-12-22 | feat(management): add table management and QR lifecycle |
| `5653c7d` | 2026-12-22 | feat(management): add restaurant settings management |
| `734ac49` | 2026-12-22 | feat(management): add addon management |
| `5876477` | 2026-12-22 | merge: complete management panel implementation |
