# نیازمندی‌ها (Requirements)

این بخش مرجع نیازمندی‌های محصول است. شناسه‌های `FR`، `BR` و `NFR` رفتار مورد انتظار و محدودیت‌های کیفی را بیان می‌کنند؛ اما **به معنی پیاده‌سازی‌شدن آن رفتار در کد نیستند**.

## معنی وضعیت‌ها

- `Confirmed`: نیازمندی یا قاعده محصول پذیرفته شده است.
- `Proposed`: پیشنهاد است و هنوز نیاز به تأیید دارد.
- `TBD`: تصمیم محصول یا سیاست مربوطه هنوز باز است.

وضعیت اجرایی جداگانه در [وضعیت پیاده‌سازی](implementation-status.fa.md) ثبت می‌شود: `Implemented`، `Partially implemented`، `Not implemented`، `Pending external verification` یا `Design only`.

## فایل‌ها

- `functional-requirements.fa.md` / `.en.md`: رفتار مورد انتظار سامانه.
- `business-rules.fa.md` / `.en.md`: قواعد دامنه مستقل از UI و فناوری.
- `non-functional-requirements.fa.md` / `.en.md`: امنیت، صحت، قابلیت اتکا، کارایی و نگهداشت‌پذیری.
- `use-cases.fa.md` / `.en.md`: سناریوهای تعامل بازیگران.
- `implementation-status.fa.md` / `.en.md`: تطبیق نیازمندی‌ها با کد فعلی.

صرف وجود کد، دلیل تغییر وضعیت یک نیازمندی به `Confirmed` نیست؛ همان‌طور که نیازمندی Confirmed نیز بدون شواهد کد و تست نباید Implemented معرفی شود.
