# گزارش اعتبارسنجی مستندات پروژه

**مبنای اعتبارسنجی:** شاخه `main` در کامیت `e885de8` (`changed UI icon`)
**تاریخ بررسی:** ۲۰ دسامبر ۲۰۲۶
**دامنه بررسی:** ساختار مستندات، محتوای سندهای اصلی، تطبیق ادعاهای اجرایی با Model/URL/Router و لینک‌های پیشنهادی README.

> این گزارش، موارد نیازمند اصلاح را مشخص می‌کند؛ اسناد زیر در مخزن هنوز ویرایش نشده‌اند. برای جلوگیری از تغییر ناخواسته، فقط README ریشه و دو فایل راهنمای URL در بسته تحویلی آماده شده‌اند.

## اصلاحات ضروری — مغایرت با کد فعلی

| فایل / گروه فایل | تغییر لازم | دلیل |
|---|---|---|
| `docs/README.md` و `docs/README.fa.md` | مبنای نسخه را به `main@e885de8` تغییر دهید و خلاصه وضعیت را دوباره با همین Commit بسنجید. | هر دو فایل وضعیت را به `feature/api-documentation-openapi` و Commit `b5928ac` نسبت می‌دهند؛ این شاخه مبنای فعلی نیست. |
| `docs/02-requirements/implementation-status.en.md` و `.fa.md` | Baseline را از ترکیب `main@2776889` و `feature/ingredient-management` به `main@e885de8` تغییر دهید؛ وضعیت Ingredient UI و شواهد تست را بازبینی کنید. | مدل‌های `Ingredient` و `MenuItemIngredient` در همین main وجود دارند و `MenuItemDetailsPage`، کامپوننت `IngredientAccordion` را نمایش می‌دهد؛ عبارت «customer UI pending» دیگر درست نیست. |
| `docs/01-project/overview.en.md` و `.fa.md` | بازیگر Service و مرحله تحویل سفارش را در Actors و جریان اصلی اضافه کنید. | کد فعلی صفحه `/staff/service` دارد و `SERVICE`/`MANAGER` می‌توانند تحویل سفارش READY را ثبت کنند؛ عبارت دریافت غذا صرفاً توسط مشتری، جریان فعلی را ناقص نشان می‌دهد. |
| `docs/01-project/scope-and-mvp.en.md` و `.fa.md` | مورد «Fine-grained staff roles/permissions not implemented» را دقیق کنید: نقش‌های عملیاتی پیاده‌سازی شده‌اند؛ مجوزهای مدیریتی جزئی و پنل مدیریت React موجود نیستند. | `identity.User.staff_role` چهار مقدار `CUSTOMER/KITCHEN/SERVICE/MANAGER` دارد و APIها از `IsKitchenStaff` و `IsServiceStaff` استفاده می‌کنند. |
| `docs/01-project/glossary.en.md` و `.fa.md` | تعریف `COMPLETED` را اصلاح و نقش‌های مجاز ثبت تحویل را `SERVICE` و `MANAGER` معرفی کنید. | هر دو واژه‌نامه می‌گویند نقش مجاز هنوز مشخص نیست؛ `ServiceDeliveryView` این مجوز را به‌صورت اجرایی enforce می‌کند. |
| `docs/02-requirements/functional-requirements.en.md` و `.fa.md` | در FR-036 نقش مجاز ثبت `COMPLETED` را مشخص کنید و TBD را بردارید. | پیاده‌سازی فعلی فقط پس از READY شدن همه آیتم‌ها، تحویل توسط Service/Manager را می‌پذیرد. |
| `docs/02-requirements/business-rules.en.md` و `.fa.md` | قاعده BR-018 را از TBD به نقش‌های `SERVICE` و `MANAGER` تغییر دهید. | سند فعلی می‌گوید مجوز ثبت تحویل تعیین نشده، اما Permission و View مربوط در Backend وجود دارند. |
| `docs/02-requirements/use-cases.en.md` و `.fa.md` | UC-06 را تا ثبت تحویل توسط Service/Manager کامل کنید. | سناریو هنوز نقش نهایی را TBD معرفی می‌کند، با وجود وجود گردش‌کار واقعی در کد. |
| `docs/04-architecture/architecture-overview.en.md` و `.fa.md` | شرح دسترسی کارکنان را از `is_staff` به `staff_role` و Permissionهای عملیاتی تغییر دهید؛ جریان Service و `OrderActivity` را ذکر کنید. | متن فعلی، دسترسی عملیاتی آشپزخانه را مبتنی بر Django `is_staff` معرفی می‌کند؛ اما `KITCHEN/SERVICE/MANAGER` با Permissionهای اختصاصی enforce می‌شوند. |
| `docs/04-architecture/module-decomposition.en.md` و `.fa.md` | توضیح Staff Access را اصلاح کنید. | نبود Django App مستقل `staff_access` درست است، اما این به معنی نبود نقش نیست؛ نقش در `identity.User.staff_role` نگهداری می‌شود. |
| `docs/04-architecture/technology-decisions.en.md` و `.fa.md` | سطر Staff access را به OTP مشترک + `staff_role` + Permissionهای Kitchen/Service اصلاح کنید. | سند فعلی نقش‌های تفصیلی را کار آینده می‌داند، درحالی‌که نقش‌های عملیاتی اجرا شده‌اند. |
| `docs/04-architecture/user-model.en.md` و `.fa.md` | فیلد `staff_role` و تفاوت آن با `is_staff`/`is_superuser` را به مدل کاربر اضافه کنید. | مدل واقعی `identity.User` فیلد `staff_role` دارد؛ نقش تجاری از مجوز ورود به Django Admin جداست. |
| `docs/05-modeling/customer-access-class-design.en.md` و `.fa.md` | بخش Remaining gaps را اصلاح کنید تا وجود نقش‌های عملیاتی کارکنان را انکار نکند. | سند فعلی می‌گوید Permissionهای نقش‌محور کارکنان پیاده‌سازی نشده‌اند؛ APIهای Kitchen و Service در حال حاضر Permission اختصاصی دارند. |
| `docs/05-modeling/orders-class-design.en.md` و `.fa.md` | APIهای Kitchen/Service، مجوز تحویل و `OrderActivity` را مطابق کد اصلاح کنید. | متن فعلی `IsAdminUser` را مجوز API کارکنان معرفی می‌کند و می‌گوید Staff می‌تواند Order را تکمیل کند؛ کد فعلی از `IsKitchenStaff`/`IsServiceStaff` استفاده می‌کند و تحویل فقط برای Service/Manager است. |
| `docs/05-modeling/status-lifecycle.en.md` و `.fa.md` | انتقال `READY → COMPLETED` و Authorization note را به تحویل توسط Service/Manager اصلاح کنید. | عبارت «staff completes order» و یادداشت `IsAdminUser` با پیاده‌سازی فعلی ناسازگار است. |
| `docs/05-modeling/domain-model.en.md` و `.fa.md` | موجودیت‌های `Ingredient`، `MenuItemIngredient` و `OrderActivity` را به جدول موجودیت‌ها اضافه کنید؛ نقش کارکنان را روی `identity.User.staff_role` توضیح دهید. | این مدل‌ها در کد وجود دارند اما از فهرست موجودیت‌های فعلی حذف شده‌اند؛ سند در وضعیت فعلی تصویر ناقصی از Domain می‌دهد. |
| `docs/05-modeling/erd.en.md` و `.fa.md` | روابط `MenuItem–MenuItemIngredient–Ingredient` و `Order–OrderActivity–User` را به نمودار و فهرست موجودیت‌های پیاده‌سازی‌شده اضافه کنید. | ERD ادعا می‌کند هسته پیاده‌سازی‌شده را نشان می‌دهد، اما چند مدل واقعی Catalog و Orders را جا انداخته است. |
| `docs/05-modeling/class-diagrams.en.md` و `.fa.md` | کلاس‌های `Ingredient`، `MenuItemIngredient` و `OrderActivity` را به نمای هسته اضافه کنید. | نمودار فعلی تمام کلاس‌های واقعی این دو بخش را نشان نمی‌دهد و برای شناخت کد کامل نیست. |
| `docs/06-system-design/component-diagrams.en.md` و `.fa.md` | توضیح Staff Access را از `is_staff` به `staff_role` و Permissionهای فعلی تغییر دهید. | متن فعلی ادعای اشتباه دارد که دسترسی کارکنان صرفاً با `is_staff` انجام می‌شود. |
| `docs/06-system-design/api-outline.en.md` و `.fa.md` | بخش Restaurant را اضافه کنید: `GET /restaurant/public-info/` با مسیر کامل `/api/v1/restaurant/public-info/`. | این مسیر در `backend/config/urls.py` و `apps/restaurant_settings/urls.py` ثبت شده اما در فهرست API فعلی نیامده است. |
| `docs/07-decisions/0005-customer-account-otp.en.md` و `.fa.md` | یادداشت کارکنان را از `is_staff` و Roleهای آینده به OTP مشترک و Roleهای عملیاتی موجود تغییر دهید. | یادداشت انتهایی ADR با مدل و Permissionهای فعلی کارکنان تعارض دارد. |
| `docs/07-decisions/README.en.md` و `.fa.md` | مورد «چه کسی مجاز به ثبت handover است» را از Open Decisions حذف کنید؛ به‌جای آن مدیریت جزئی مجوزهای مدیریتی را باز نگه دارید. | نقش ثبت تحویل مشخص است؛ موارد باز فعلی مربوط به سطح دسترسی مدیریت، لغو/Refund و سیاست انقضای پرداخت‌اند. |

## اصلاحات مهم — کامل‌کردن مراجع و شفافیت مستندات

| فایل / گروه فایل | تغییر لازم | دلیل |
|---|---|---|
| `README.md` | بخش Documentation را به مسیر مطالعه مرتب با لینک مستقیم اسناد تبدیل کنید؛ راهنماهای URL Backend و Frontend را نیز لینک کنید. | بخش فعلی فقط چند راهنمای اجرایی را فهرست می‌کند و مسیر منطقی مطالعه محصول، نیازمندی، معماری، مدل‌سازی و سیستم را ارائه نمی‌دهد. این اصلاح در بسته تحویلی آماده شده است. |
| `README.md` | توضیح ایجاد حساب Kitchen را به تنظیم `staff_role=KITCHEN` تغییر دهید و تصریح کنید `is_staff` فقط Django Admin را کنترل می‌کند. | دستور فعلی به کاربر می‌گوید برای حساب آشپزخانه `is_staff` را فعال کند؛ این برای Endpointهای عملیاتی لازم نیست و ممکن است دسترسی Admin ناخواسته بدهد. |
| `README.md` و `README.fa.md` | قابلیت مواد اولیه و گردش تحویل Service را در خلاصه قابلیت‌ها پوشش دهید. | API و UI مواد اولیه و صفحه تحویل کارکنان در نسخه فعلی وجود دارند، اما معرفی محصول این قابلیت‌ها را به‌اندازه کافی منعکس نمی‌کند. |
| `docs/README.md` | لینک Start Here با عنوان Docker Demo Runbook را به `docker-strategy.en.md` با عنوان درست Docker Strategy تغییر دهید. | فایل `docker-demo-runbook.en.md` در مخزن وجود ندارد؛ سند انگلیسی مقصد یک Strategy است، نه Runbook اجرایی. |
| `docs/03-planning/README.en.md` و `.fa.md` | سند را به‌عنوان نقشه اولیه/تاریخی توسعه علامت بزنید یا فازها را با وضعیت فعلی به‌روزرسانی کنید. | توالی P0 تا P9 هنوز شبیه برنامه شروع پروژه نوشته شده، درحالی‌که هسته سفارش‌گیری، پرداخت، Kitchen و Service پیاده‌سازی شده است. |
| `docs/05-modeling/diagram-catalog.en.md` و `.fa.md` | مدخل/لینک مستند مواد اولیه و افزودنی‌ها را اضافه کنید. | سند مستقل `docs/05-domain-model/catalog-ingredients-and-addons.fa.md` وجود دارد اما در کاتالوگ نمودارها و مدل‌ها معرفی نشده است. |
| `docs/05-domain-model/catalog-ingredients-and-addons.fa.md` | در صورت نیاز به مستندات دو‌زبانه، نسخه `catalog-ingredients-and-addons.en.md` ایجاد کنید. | سند مدل مواد اولیه فعلاً فقط نسخه فارسی دارد؛ این نقص اجرایی نیست، اما با قرارداد دو‌زبانه مستندات هم‌سطح نیست. |
| `docs/07-decisions/0007-custom-user-model.fa.md` | ترجمه واقعی فارسی تهیه یا نام فایل اصلاح شود. | محتوای فعلی فایل با پسوند `.fa.md` همچنان انگلیسی است و قرارداد نام‌گذاری زبان را رعایت نمی‌کند. |

## اسنادی که در این مرحله مغایرت قطعی پیدا نشد

- `docs/06-system-design/workflows.en.md` و `.fa.md`: گردش ورود کارکنان، نقش‌های Kitchen/Service/Manager و تحویل سفارش را مطابق کد توضیح می‌دهند.
- `docs/05-modeling/catalog-class-design.en.md` و `.fa.md`: مدل‌های Ingredient و MenuItemIngredient و تفکیک Ingredient از AddOn را درست شرح می‌دهند؛ فقط سایر نمودارها باید با آن همگام شوند.
- `docs/05-modeling/staff-access-class-design.en.md` و `.fa.md`: نقش‌های عملیاتی و تفاوت آن‌ها با `is_staff` را به‌درستی مستند کرده‌اند.
- `docs/05-modeling/notifications-class-design.en.md` و `.fa.md`: نبود App/Model مستقل Notifications را درست بیان می‌کنند.
- `docs/08-operations/docker-demo-runbook.fa.md` و `mvp-demo-runbook.fa.md`: مقدار پیش‌فرض `APP_PORT=8080` و تغییر آن از طریق `.env.docker` را توضیح می‌دهند؛ این مقدار با Compose فعلی سازگار است.
- `docs/08-operations/table-qr-admin-runbook.en.md` و `.fa.md`، `catalog-admin-guide.fa.md`، `gaia-roots-seed.fa.md` و `ci-runbook.en/fa.md`: در مرور انجام‌شده مغایرت اجرایی قطعی مشاهده نشد.

## مراجع URL معتبر

دو فایل مستقل برای آدرس‌های ثبت‌شده تهیه شده‌اند:

- `backend/VALID_URLS.md`: فهرست Endpointهای واقعی Django، روش HTTP، ورودی‌ها، دسترسی و کاربرد هر مسیر.
- `frontend/VALID_URLS.md`: مسیرهای React Router، صفحه متناظر، کاربرد و جداسازی Routeهای عملیاتی از Placeholderهای مدیریت.

هر دو فایل بر اساس `backend/config/urls.py`، URLهای Appها، `frontend/src/app/router/router.jsx` و تنظیمات Nginx بررسی شده‌اند.

## محدوده اعتبارسنجی و اقدام بعدی

- وجود فایل‌های مورد ارجاع در README پیشنهادی با درخت مخزن Commit `e885de8` تطبیق داده شده است.
- مسیرهای Backend با `backend/config/urls.py` و فایل‌های URL هر App بررسی شده‌اند.
- مسیرهای Frontend با `frontend/src/app/router/router.jsx` تطبیق داده شده‌اند.
- این بررسی، اجرای مجدد تست‌های Backend/Frontend یا آزمون واقعی Sandbox زرین‌پال و Kavenegar نیست؛ نتیجه اجرای تست قبلی در سند وضعیت پیاده‌سازی باید به‌عنوان شواهد زمان‌دار حفظ یا دوباره اجرا شود.
- فایل‌های Legacy بدون پسوند زبان را جداگانه ویرایش نکنید؛ ابتدا مشخص کنید هنوز از جایی لینک می‌شوند یا نه و در صورت نیاز آن‌ها را فقط به نسخه `.en.md` یا `.fa.md` هدایت کنید.
