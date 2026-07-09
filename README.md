# WP-HW3 — ChatGPT-like Backend (Django + DRF)

بک‌اند یک نرم‌افزار مشابه ChatGPT، پیاده‌سازی‌شده با Django و Django REST Framework
برای تمرین سوم درس برنامه‌سازی وب (دانشگاه صنعتی شریف).

## لینک مستندات Swagger

پس از بالا آوردن سرور به صورت لوکال، مستندات API از این آدرس‌ها در دسترس است:

- Swagger UI: **http://127.0.0.1:8000/api/docs/**
- Redoc: http://127.0.0.1:8000/api/redoc/
- OpenAPI schema (raw): http://127.0.0.1:8000/api/schema/

## پشته فنی

- Python 3.12 / Django 6
- Django REST Framework + SimpleJWT (احراز هویت JWT)
- drf-spectacular (تولید خودکار مستندات OpenAPI/Swagger)
- SQLite (طبق الزام تمرین)

## راه‌اندازی پروژه

```bash
python3 -m venv venv
source venv/bin/activate        # ویندوز: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_data      # ایجاد چند مدل هوش مصنوعی، پلن اشتراک، دستیار عمومی و یک سوپریوزر
python manage.py createsuperuser   # اختیاری، اگر بخواهید سوپریوزر دیگری بسازید

python manage.py runserver
```

پس از اجرای `seed_data` یک سوپریوزر با مشخصات زیر ساخته می‌شود (در صورت عدم وجود):

```
username: admin
password: AdminPass123
```

## اجرای تست‌ها

```bash
python manage.py test
```

پروژه شامل **۳۸ تست** (بیش از حداقل ۱۰ تست الزامی) روی تمام اپ‌هاست: ثبت‌نام/ورود،
جابجایی بین حساب‌ها، ایزوله‌سازی داده‌ها بین کاربران، مدیریت اشتراک، دسترسی به مدل‌های
هوش مصنوعی، دستیارهای عمومی/اختصاصی، پروژه‌ها، مکالمات، ارسال پیام + پاسخ Mock هوش
مصنوعی، آپلود و دریافت فایل پیوست، و throttling سهمیه روزانه پیام.

## ساختار پروژه

```
config/            تنظیمات کلی، URLConf ریشه
users/             User سفارشی، ثبت‌نام/ورود JWT، پروفایل، جابجایی بین حساب‌ها
ai_models/         مدل‌های هوش مصنوعی (فقط سوپریوزر می‌تواند ویرایش کند)
assistants/        دستیارهای هوشمند عمومی/اختصاصی
subscriptions/     پلن‌های اشتراک، وضعیت سهمیه، خرید/ارتقا
projects/          پروژه/فضای کاری برای دسته‌بندی مکالمات
conversations/     مکالمه، پیام، پیوست، throttle سهمیه روزانه، منطق پاسخ Mock هوش مصنوعی
```

## نقاط پایانی اصلی (API Endpoints)

### احراز هویت
| Method | URL | توضیح |
|---|---|---|
| POST | `/api/auth/register/` | ثبت‌نام کاربر جدید |
| POST | `/api/auth/login/` | ورود با username یا email، دریافت JWT |
| POST | `/api/auth/token/refresh/` | تمدید access token |
| GET/PATCH | `/api/auth/profile/` | مشاهده/ویرایش پروفایل |

### جابجایی بین حساب‌ها
| Method | URL | توضیح |
|---|---|---|
| POST | `/api/auth/account-link/` | اتصال یک حساب دیگر (با تایید نام‌کاربری/رمز آن) |
| GET | `/api/auth/accounts-linked/` | لیست حساب‌های متصل‌شده |
| POST | `/api/auth/switch/` | جابجایی به حساب متصل‌شده و دریافت JWT جدید |

### اشتراک
| Method | URL | توضیح |
|---|---|---|
| GET | `/api/subscription/status/` | وضعیت و سهمیه باقی‌مانده روزانه |
| GET | `/api/subscription/plans/` | لیست پلن‌های قابل خرید |
| POST | `/api/subscription/purchase/` | خرید/ارتقای اشتراک |

### مدل‌های هوش مصنوعی و دستیارها
| Method | URL | توضیح |
|---|---|---|
| GET | `/api/models/` | لیست مدل‌های پشتیبانی‌شده (Read-only برای کاربران عادی) |
| GET/POST | `/api/assistants/` | لیست/ایجاد دستیار (عمومی + اختصاصی خودم) |
| GET/PATCH/DELETE | `/api/assistants/{id}/` | مدیریت یک دستیار اختصاصی |

### پروژه‌ها
| Method | URL | توضیح |
|---|---|---|
| GET/POST | `/api/projects/` | لیست/ایجاد پروژه |
| PATCH/DELETE | `/api/projects/{id}/` | ویرایش/حذف پروژه (حذف = حذف کامل مکالمات آن) |
| GET | `/api/projects/{id}/conversations/` | مکالمات یک پروژه |

### مکالمات و پیام‌ها
| Method | URL | توضیح |
|---|---|---|
| GET/POST | `/api/conversations/` | لیست/ایجاد مکالمه |
| PATCH/DELETE | `/api/conversations/{id}/` | ویرایش تنظیمات / حذف منطقی (Soft Delete) |
| GET | `/api/conversations/{id}/messages/` | تاریخچه پیام‌ها (صفحه‌بندی‌شده) |
| POST | `/api/conversations/{id}/messages/` | ارسال پیام (+ فایل اختیاری) و دریافت پاسخ Mock |
| GET | `/api/messages/{message_id}/attachments/` | لیست/دانلود پیوست‌های یک پیام |

## نکات پیاده‌سازی

- **احراز هویت**: JWT با `djangorestframework-simplejwt`. هدر لازم:
  `Authorization: Bearer <access_token>`
- **ایزوله‌سازی داده‌ها**: تمام ViewSetها روی `request.user` فیلتر می‌شوند و
  permission‌های اختصاصی (`IsConversationOwner`, `IsProjectOwner`, ...) دسترسی متقاطع
  بین کاربران را با ۴۰۳/۴۰۴ مسدود می‌کنند.
- **اعتبارسنجی ارجاعات**: هنگام ارسال پیام، مالکیت مکالمه از طریق `get_object()` که
  `IsConversationOwner` را چک می‌کند enforce می‌شود؛ کاربر دیگر حتی با ID درست هم
  دسترسی نخواهد داشت.
- **حذف منطقی مکالمه**: `DELETE` روی مکالمه رکورد را پاک نمی‌کند، فقط
  `status='deleted'` می‌کند تا از لیست خارج شود ولی برای تحلیل باقی بماند.
- **پاسخ Mock هوش مصنوعی**: در `conversations/services.py`، متنی ثابت که نام مدل
  (و دستیار در صورت وجود) را ذکر می‌کند، بدون فراخوانی واقعی هیچ سرویس هوش مصنوعی.
- **Throttling سهمیه روزانه**: `conversations/throttles.py` → `DailyMessageThrottle`
  فقط عملیات POST به `/messages/` را محدود می‌کند؛ کاربران رایگان روزانه ۵۰ پیام و
  کاربران ویژه بدون محدودیت.
- **مدل‌های هوش مصنوعی**: فقط Superuser مجاز به ایجاد/ویرایش/حذف است
  (`ai_models/permissions.py` → `IsSuperUserOrReadOnly`).
- **فایل پیوست**: با `multipart/form-data` و فیلد `file` در همان endpoint ارسال پیام
  آپلود می‌شود؛ در `MEDIA_ROOT/attachments/user_<id>/` ذخیره می‌شود.

## داده‌های اولیه (Seed)

دستور `python manage.py seed_data` این موارد را ایجاد می‌کند:
- سه مدل هوش مصنوعی: GPT-3.5 (رایگان)، GPT-4 و Claude-3 (ویژه)
- دو پلن اشتراک: Free و Premium Monthly
- یک دستیار عمومی پیش‌فرض
- یک سوپریوزر (`admin` / `AdminPass123`) در صورت عدم وجود
