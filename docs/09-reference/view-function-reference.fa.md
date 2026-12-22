# مرجع توابع View و Handlerهای API

**نسخه مرجع:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶  
**دامنه:** توابع و متدهای موجود در فایل‌های View و API View برنامه‌های Django در Snapshot فعلی.

این سند توضیح مسئولیت هر Handler را در سطح رفتاری بیان می‌کند. جزئیات اعتبارسنجی فیلدها در Serializer، منطق دامنه در Service و ساختار ذخیره‌سازی در Model تعریف شده‌اند؛ بنابراین View لزوماً محل اجرای تمام منطق کسب‌وکار نیست.

## ۱. Catalog عمومی

**فایل:** `backend/apps/catalog/views.py`

| تابع / متد | مسئولیت |
|---|---|
| `get_public_menu_items()` | QuerySet غذاهای قابل نمایش را می‌سازد؛ غذا باید در دسترس و دسته‌بندی آن فعال باشد. افزودنی‌های مجاز و مواد اولیه فعال را با Prefetch دریافت می‌کند تا Queryهای تکراری کاهش یابند. |
| `PublicMenuView.get()` | دسته‌بندی‌های فعال و غذاهای عمومی را Serialize می‌کند و در یک پاسخ شامل `categories` و `items` برمی‌گرداند. دسترسی عمومی دارد. |
| `PublicMenuItemDetailView.get()` | غذای قابل نمایش را بر اساس `pk` پیدا می‌کند؛ اگر وجود نداشته یا قابل نمایش نباشد پاسخ 404 می‌دهد و در غیر این صورت جزئیات Serialize‌شده را برمی‌گرداند. |

## ۲. احراز هویت مشتری و کارکنان

**فایل:** `backend/apps/customer_auth/views.py`

| تابع / متد | مسئولیت |
|---|---|
| `OTPRequestView.post()` | شماره موبایل را با `OTPRequestSerializer` اعتبارسنجی می‌کند، IP اتصال مستقیم را می‌خواند، `request_otp` را با SMS Sender اجرا می‌کند و وضعیت موفق، Rate Limit (`429`) یا خطای سرویس (`503`) را برمی‌گرداند. این View با CSRF محافظت می‌شود. |
| `OTPVerifyView.post()` | شماره و OTP را اعتبارسنجی و با سرویس Redis بررسی می‌کند؛ برای کد نامعتبر/منقضی `400` و برای تلاش قفل‌شده `429` می‌دهد. پس از تأیید، حساب مشتری را دریافت/ایجاد می‌کند، حساب غیرفعال را رد می‌کند، Access JWT می‌سازد و Refresh Cookie را تنظیم می‌کند. |
| `StaffProfileView.get()` | حساب احراز‌شده را بررسی می‌کند؛ فقط `KITCHEN`، `SERVICE` و `MANAGER` را به‌عنوان پروفایل کارکنان می‌پذیرد و نقش و نام را برمی‌گرداند. حساب `CUSTOMER` پاسخ 403 می‌گیرد. |
| `TokenRefreshCookieView.post()` | Refresh Token را از Cookie به نام `refresh_token` می‌خواند، اعتبار امضا/Blacklist/Token Version را بررسی و در صورت اعتبار Access Token جدید صادر می‌کند. در Rotation، Refresh Cookie جدید تنظیم می‌شود؛ Cookie نامعتبر حذف می‌شود. |
| `set_refresh_cookie(response, refresh_token)` | Refresh Token را در Cookie با `HttpOnly`، `SameSite=Lax`، مسیر محدود `/api/v1/customer-auth/` و عمر مطابق تنظیم JWT می‌گذارد. ویژگی Secure در کد به `not DEBUG` وابسته است. |
| `delete_refresh_cookie(response)` | Cookie Refresh را با همان مسیر و SameSite حذف می‌کند. |
| `csrf_token_view(request)` | با GET و Decoratorهای CSRF، Cookie لازم را تضمین و مقدار `csrfToken` را در JSON برمی‌گرداند. |
| `LogoutView.post()` | Refresh Token فعلی را از Cookie می‌خواند و با Access Token جاری، نشست فعلی را Revoked می‌کند؛ سپس Refresh Cookie را حذف می‌کند. به احراز هویت و CSRF نیاز دارد. |
| `LogoutAllDevicesView.post()` | تمام نشست‌های کاربر را با سرویس Revocation و افزایش Token Version بی‌اعتبار می‌کند و Cookie فعلی را حذف می‌کند. به احراز هویت و CSRF نیاز دارد. |

## ۳. داشبورد مدیریت

**فایل:** `backend/apps/management/views/dashboard.py`

| تابع / متد | مسئولیت |
|---|---|
| `ManagementDashboardView.get()` | خلاصه عملیاتی را از `ManagementDashboardService.build_summary()` می‌گیرد، با Serializer داشبورد تبدیل و برای مدیر مجاز برمی‌گرداند. این عملیات Read-only است. |

## ۴. کاتالوگ مدیریت

**فایل:** `backend/apps/management/views/catalog.py`  
تمام Viewهای این فایل با `IsManager` محافظت شده‌اند.

| کلاس / تابع | مسئولیت |
|---|---|
| `ManagementCatalogItemListCreateView.get_queryset()` | غذاها را همراه دسته، ارتباط AddOn و مواد اولیه دریافت می‌کند و بر اساس `search`، `category_id` و `is_available` فیلتر می‌کند. مقدار Boolean نامعتبر برای `is_available` خطای Validation می‌دهد. |
| `ManagementCatalogItemListCreateView.get()` | فهرست غذاهای مدیریتی را با Serializer مدیریتی برمی‌گرداند. |
| `ManagementCatalogItemListCreateView.post()` | ایجاد غذا را به Generic View و Serializer مدیریتی می‌سپارد؛ ورودی JSON یا Multipart/Form قابل دریافت است. |
| `ManagementCatalogItemDetailView.get()` | یک غذا را همراه ارتباط‌های مرتبط دریافت می‌کند. |
| `ManagementCatalogItemDetailView.patch()` | تغییر جزئی غذا را اعمال می‌کند؛ Serializer در صورت ارسال `addon_links` ارتباط‌های افزودنی غذا را همگام می‌کند. |
| `ManagementCatalogItemDetailView.put()` | جایگزینی/به‌روزرسانی کامل فیلدهای قابل نوشتن غذا را انجام می‌دهد. |
| `ManagementAddonListCreateView.get_queryset()` | افزودنی‌ها را دریافت و بر اساس `search` و `is_active` فیلتر می‌کند؛ مقدار Boolean نامعتبر رد می‌شود. |
| `ManagementAddonListCreateView.get()` | فهرست افزودنی‌های قابل مدیریت را برمی‌گرداند. |
| `ManagementAddonListCreateView.post()` | رکورد اصلی AddOn را می‌سازد؛ قیمت به این رکورد تعلق ندارد و در رابطه غذا-افزودنی ثبت می‌شود. |
| `ManagementAddonDetailView.get()` | اطلاعات یک AddOn را بر اساس شناسه دریافت می‌کند. |
| `ManagementAddonDetailView.patch()` | نام، توضیح یا وضعیت فعال‌بودن AddOn را به‌روزرسانی می‌کند. |
| `ManagementCategoryListCreateView.get_queryset()` | دسته‌بندی‌ها را با ترتیب تعریف‌شده دریافت و در صورت وجود `search` بر اساس نام فیلتر می‌کند. |
| `ManagementCategoryListCreateView.get()` | فهرست دسته‌بندی‌ها را برمی‌گرداند. |
| `ManagementCategoryListCreateView.post()` | دسته‌بندی جدید می‌سازد؛ تولید Slug یکتا در Serializer انجام می‌شود. |
| `ManagementCategoryDetailView.get()` | یک دسته‌بندی را بر اساس شناسه دریافت می‌کند. |
| `ManagementCategoryDetailView.patch()` | تغییر جزئی دسته‌بندی را اعمال می‌کند. |
| `ManagementCategoryDetailView.put()` | به‌روزرسانی کامل فیلدهای قابل نوشتن دسته‌بندی را اعمال می‌کند. |

## ۵. مدیریت کارکنان

**فایل:** `backend/apps/identity/management_api/views.py`

| تابع / متد | مسئولیت |
|---|---|
| `StaffListCreateView.get()` | فهرست کارکنان مدیریت‌شده را می‌گیرد، فیلترهای `search`، `staff_role` و `is_active` را اعمال و نتیجه را با Pagination برمی‌گرداند. |
| `StaffListCreateView.post()` | ورودی ایجاد کارمند را با Serializer بررسی و از `create_staff_account` برای ساخت حساب `KITCHEN` یا `SERVICE` استفاده می‌کند؛ شماره تکراری به Conflict تبدیل می‌شود. |
| `StaffDetailView.get_staff_user()` | کاربر هدف را از QuerySet کارکنان قابل مدیریت پیدا می‌کند؛ حساب‌های خارج از محدوده API قابل دسترسی نیستند. |
| `StaffDetailView.get()` | جزئیات خواندنی حساب کارمند را Serialize می‌کند. |
| `StaffDetailView.patch()` | فیلدهای مجاز نام، نام خانوادگی، نقش عملیاتی و فعال‌بودن را اعتبارسنجی و از Service برای به‌روزرسانی استفاده می‌کند. تغییر نقش یا فعال‌بودن نشست‌های قبلی را بی‌اعتبار می‌کند. |

## ۶. Checkout و سفارش‌ها

**فایل‌ها:** `backend/apps/orders/views.py` و `backend/apps/orders/api_views.py`

| تابع / متد | مسئولیت |
|---|---|
| `_order_queryset()` | QuerySet سفارش‌های وابسته به کاربر را با داده‌های موردنیاز برای Serializer آماده می‌کند و مرز مالکیت مشتری را حفظ می‌کند. |
| `_kitchen_order_queryset()` | QuerySet مناسب عملیات Kitchen را برای سفارش‌های عملیاتی و تاریخچه مرتبط آماده می‌کند. |
| `_serialize_kitchen_order()` | ساختار پاسخ سفارش عملیاتی را از داده سفارش و آیتم‌ها تولید می‌کند. |
| `CheckoutView.post()` | `Idempotency-Key` را اجباری و طول آن را محدود می‌کند، ورودی Checkout را اعتبارسنجی و `create_order_from_checkout` را با مشتری و نشست میز اجرا می‌کند. وضعیت بسته‌بودن رستوران، نشست نامعتبر و تعارض Idempotency به پاسخ HTTP مناسب تبدیل می‌شوند. |
| `CustomerOrderListView.get()` | فقط سفارش‌های متعلق به مشتری احراز‌شده را فهرست می‌کند. |
| `CustomerOrderDetailView.get()` | جزئیات یک سفارش را فقط در محدوده مالکیت مشتری برمی‌گرداند؛ سفارش متعلق به کاربر دیگر قابل خواندن نیست. |
| `KitchenOrdersView.get()` | صف عملیاتی آشپزخانه و تاریخچه تحویل همان روز را برای نقش مجاز دریافت می‌کند. |
| `KitchenItemStatusView.patch()` | وضعیت یک آیتم سفارش را بررسی و به‌روزرسانی می‌کند؛ گذارهای نامعتبر رد می‌شوند. پس از READY شدن همه آیتم‌ها، سفارش نیز READY می‌شود و رویدادهای فعالیت ثبت می‌شوند. |
| `ServiceReadyOrdersView.get()` | سفارش‌هایی را که برای تحویل آماده‌اند، برای نقش Service مجاز برمی‌گرداند. |
| `ServiceDeliveryView.post()` | سفارش را با Lock تراکنشی بررسی می‌کند؛ فقط وقتی سفارش READY و همه آیتم‌ها READY باشند تحویل را ثبت می‌کند. وضعیت به COMPLETED تغییر کرده و زمان، کاربر تحویل‌دهنده و OrderActivity ذخیره می‌شوند. |

## ۷. پرداخت

**فایل:** `backend/apps/payments/views.py`

| تابع / متد | مسئولیت |
|---|---|
| `_frontend_result(order_id, result)` | URL صفحه نتیجه Frontend را با پارامترهای `status` و `order_id` می‌سازد و Redirect برمی‌گرداند. |
| `_payment_response(payment, attempt, created=False)` | پاسخ API شامل شناسه Payment، شناسه Order، شماره تلاش و Payment URL را تولید می‌کند؛ برای تلاش جدید Status 201 و برای ادامه تلاش Status 200 است. |
| `PaymentRequestView.post()` | مالکیت Payment را نسبت به کاربر بررسی می‌کند، Merchant ID را کنترل می‌کند، Order/Payment را در تراکنش Lock می‌کند، وضعیت تلاش‌های قبلی را می‌سنجد و در صورت مجاز بودن PaymentAttempt جدید می‌سازد. درخواست درگاه را اجرا و نتیجه موفق، ردشده یا نامشخص را ثبت می‌کند. |
| `ZarinpalCallbackView.get()` | `Authority` و `Status` را از Query می‌خواند، PaymentAttempt را پیدا می‌کند، وضعیت قبلی را بررسی و برای Callback موفق Verify سمت سرور را اجرا می‌کند. نتیجه ناموفق/نامشخص را ثبت می‌کند؛ فقط Verify موفق Payment را SUCCESS و Order را QUEUED می‌کند. |

## ۸. اطلاعات رستوران

**فایل‌ها:** `backend/apps/restaurant_settings/views.py` و `backend/apps/restaurant_settings/management_api/views.py`

| تابع / متد | مسئولیت |
|---|---|
| `PublicRestaurantInfoView.get()` | فیلدهای عمومی پروفایل رستوران را برای صفحات عمومی Frontend برمی‌گرداند؛ اطلاعات مدیریتی/حساس عملیاتی را از API عمومی افشا نمی‌کند. |
| `ManagementRestaurantSettingsView.get()` | Singleton تنظیمات رستوران را می‌خواند و با Serializer مدیریتی همراه Context درخواست برمی‌گرداند. |
| `ManagementRestaurantSettingsView.patch()` | تنظیمات را در تراکنش و با Lock دریافت یا ایجاد می‌کند، ورودی JSON/Multipart را اعتبارسنجی و ذخیره می‌کند؛ سپس Representation نهایی را برمی‌گرداند. فقط مدیر مجاز است. |

## ۹. نشست میز عمومی

**فایل:** `backend/apps/tables/views.py`

| تابع / متد | مسئولیت |
|---|---|
| `get_client_ip(request)` | IP اتصال مستقیم از `REMOTE_ADDR` را می‌خواند؛ به Forwarded Header بدون پیکربندی Proxy مورداعتماد تکیه نمی‌کند. |
| `build_session_response(table, session, raw_token)` | اطلاعات میز، خلاصه نشست و توکن خام نشست را در پاسخ 201 برمی‌گرداند؛ توکن خام برای ذخیره Hash در سرور جایگزین نمی‌شود و فقط یک‌بار به کلاینت داده می‌شود. |
| `QRResolveView.post()` | توکن QR را اعتبارسنجی، میز فعال و QR معتبر را Resolve و برای آن TableSession می‌سازد. |
| `ManualTableVerificationView.post()` | شماره میز و کد دسترسی را با Rate Limit بررسی می‌کند، در صورت اعتبار نشست می‌سازد و خطاهای کد اشتباه، محدودیت نرخ و میز غیرفعال را به HTTP تبدیل می‌کند. |
| `CurrentTableSessionView.get_session()` | هدر `X-Table-Session` را می‌خواند و در صورت اعتبار، نشست فعلی را بازیابی می‌کند؛ در نبود/اعتبار نداشتن Token مقدار None می‌دهد. |
| `CurrentTableSessionView.get()` | خلاصه نشست معتبر را برمی‌گرداند؛ در صورت نبود نشست معتبر پاسخ 401 می‌دهد. |
| `CurrentTableSessionView.delete()` | نشست معرفی‌شده در `X-Table-Session` را باطل می‌کند و در موفقیت پاسخ 204 برمی‌گرداند. |
| `AttachCustomerToTableSessionView.post()` | نشست میز را به مشتری احراز‌شده متصل می‌کند؛ نشست نامعتبر به 401 تبدیل می‌شود. |

## ۱۰. مدیریت میز و QR

**فایل:** `backend/apps/tables/management_api/views.py`  
تمام Endpointهای این بخش به `IsManager` نیاز دارند.

| تابع / متد | مسئولیت |
|---|---|
| `ManagementTableListCreateView.get()` | فهرست میزها را براساس `search` و `is_active` فیلتر، مقدار Boolean را اعتبارسنجی و با Pagination برمی‌گرداند. |
| `ManagementTableListCreateView.post()` | شماره میز و کد دسترسی ورودی را اعتبارسنجی و از Service برای ساخت میز، کد دسترسی و Payload QR یک‌باره استفاده می‌کند؛ شماره تکراری به 409 تبدیل می‌شود. |
| `ManagementTableDetailView.get_queryset()` | QuerySet میزهای قابل مدیریت را برمی‌گرداند. |
| `ManagementTableDetailView.get_serializer_class()` | برای GET از Serializer خواندنی و برای تغییر از Serializer ورودی استفاده می‌کند. |
| `ManagementTableDetailView.get()` | جزئیات خواندنی میز را برمی‌گرداند. |
| `ManagementTableDetailView.patch()` | شماره میز را اعتبارسنجی و از Service برای تغییر استفاده می‌کند؛ شماره تکراری پاسخ Conflict می‌گیرد. |
| `ManagementTableAccessCodeResetView.get_queryset()` | میز هدف برای بازنشانی کد را محدود می‌کند. |
| `ManagementTableAccessCodeResetView.post()` | کد شش‌رقمی جدید را اعتبارسنجی و ذخیره می‌کند؛ کد خام در همان پاسخ یک‌باره برگردانده می‌شود. |
| `ManagementTableQRRotateView.get_queryset()` | QuerySet میز هدف برای Rotate را محدود می‌کند. |
| `ManagementTableQRRotateView.post()` | QR جدید صادر و توکن QR قبلی میز را جایگزین می‌کند؛ Payload جدید در پاسخ برگردانده می‌شود. |
| `ManagementTableQRRevokeView.get_queryset()` | میز هدف برای ابطال QR را محدود می‌کند. |
| `ManagementTableQRRevokeView.post()` | QR یک میز را باطل می‌کند؛ نشست فعال میز را به‌تنهایی لغو نمی‌کند. |
| `ManagementTableQRRevokeAllView.post()` | همه QRهای صادرشده را باطل و تعداد و زمان عملیات سراسری را برمی‌گرداند؛ نشست‌های فعال میزها حفظ می‌شوند. |
| `_ManagementTableActivationView.get_queryset()` | QuerySet میز هدف برای عملیات فعال/غیرفعال‌سازی را محدود می‌کند. |
| `_ManagementTableActivationView.update_state()` | میز را با وضعیت فعال/غیرفعال به Service می‌سپارد و Representation جدید را برمی‌گرداند. |
| `ManagementTableActivateView.post()` | وضعیت میز را فعال می‌کند. |
| `ManagementTableDeactivateView.post()` | میز را غیرفعال و طبق Service نشست‌های فعال همان میز را لغو می‌کند. |

## ۱۱. ملاحظات خواندن Viewها

- متدهایی مانند `get()` و `post()` در GenericAPIView ممکن است منطق اصلی را به Generic View پایه واگذار کنند؛ توضیح این سند مسئولیت API را شرح می‌دهد، نه اینکه همه جزئیات داخلی DRF در همان متد نوشته شده باشد.
- Serializerها ورودی، نوع داده، محدودیت و Representation پاسخ را کنترل می‌کنند.
- Serviceها منطق دامنه و تراکنش را از View جدا می‌کنند.
- Permissionهای Backend مرجع نهایی کنترل دسترسی هستند؛ پنهان‌کردن صفحه در React به‌تنهایی کنترل امنیتی محسوب نمی‌شود.
- برای یافتن کد هر تابع، فایل و نام دقیق تابع/متد را در جدول‌های بالا جست‌وجو کنید.
