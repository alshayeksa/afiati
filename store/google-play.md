# عافيتي — بيانات الرفع إلى Google Play

كل ما يُدخل في Google Play Console للإصدار **2.0**، بترتيب أقسام الموقع. أسماء الحقول بالإنجليزية كما تظهر هناك، والقيمة تُنسخ كما هي. النصوص الطويلة في [listing.md](listing.md).

## تعليمات لمن ينفّذ الرفع

1. أدخل القيم كما هي، ولا تُعد صياغة النصوص.
2. ما كُتب أمامه **«قرار صاحب التطبيق»** فيه اقتراح، ولا يُعتمد إلا بموافقته.
3. ارفع الحزمة إلى **Internal testing** أولًا. لا تضغط «Send for review» ولا «Start rollout to Production» إلا بطلب صريح من صاحب التطبيق.
4. لا تغيّر السعر بعد ضبطه مجانيًا: التطبيق المجاني لا يصير مدفوعًا لاحقًا.
5. **اسم الحزمة `com.alshayeksa.afiati` يصير دائمًا عند أول رفع.** تأكد منه قبل الرفع.
6. إن رفض الموقع قيمة فتوقف وانقل الرسالة كما ظهرت.

## 1. إنشاء التطبيق (Create app)

| الحقل | القيمة |
|---|---|
| App name | `عافيتي - أدويتي` (نفس اسم متجر Apple) — قرار صاحب التطبيق |
| Default language | Arabic – ar |
| App or game | App |
| Free or paid | Free |
| الإقرارات | يوافق عليها صاحب التطبيق بنفسه |

## 2. الحزمة (Internal testing ← Create new release)

| الحقل | القيمة |
|---|---|
| Package name | `com.alshayeksa.afiati` |
| Version name / code | `2.0` / `20` |
| الملف | `d:\projects\Afiati\store\upload\Afiati-2.0-build20.aab` |
| App signing | **Use Google-generated key** (الافتراضي). مفتاح الرفع يبقى عند صاحب التطبيق |
| أقل نظام / Target SDK | Android 8.0 (API 26) / 36 |

Release name: `2.0 (20)`

Release notes:

```
<ar>
أول إصدار من عافيتي: تذكير الأدوية، ومتابعة العائلة، وزر طلب المساعدة.
</ar>
<en-US>
The first release of Afiati: medicine reminders, family follow-up and a help button.
</en-US>
```

لكل رفع لاحق يُبنى ملف برقم أعلى: `AFIATI_BUILD_NUMBER=21 ./gradlew bundleRelease` داخل `native/android`.

## 3. Main store listing

اللغة الأساسية العربية، وتُضاف ترجمة **English (United States) – en-US** من Manage translations.

| الحقل | العربية | الإنجليزية |
|---|---|---|
| App name (30) | `عافيتي - أدويتي` | `Afiati` |
| Short description (80) | قسم «Short description» العربي في listing.md | قسم «Short description» الإنجليزي |
| Full description (4000) | قسم «Description» العربي | قسم «Description» الإنجليزي |

### Graphics

| الحقل | العربية | الإنجليزية |
|---|---|---|
| App icon (512×512) | `store\screenshots\play\icon-512.png` | نفسها |
| Feature graphic (1024×500) | `store\screenshots\play\feature-ar.png` | `store\screenshots\play\feature-en.png` |
| Phone screenshots | الست في `store\screenshots\play\ar\` بترتيب أرقامها | الست في `store\screenshots\play\en\` |
| Tablet screenshots | تُترك فارغة | تُترك فارغة |
| Video | يُترك فارغًا | يُترك فارغًا |

## 4. Store settings

| الحقل | القيمة |
|---|---|
| App category | Medical |
| Tags | Medical — وإن وُجد: Medication reminder / Health |
| Email | `support@alshaye.ai` |
| Website | `https://afiati.alshaye.ai/` |
| Phone | يُترك فارغًا — قرار صاحب التطبيق |
| External marketing | الافتراضي |

## 5. App content

| القسم | الإجابة |
|---|---|
| Privacy policy | `https://afiati.alshaye.ai/privacy/` |
| App access | All functionality is available without special access (لا يوجد تسجيل دخول) |
| Ads | No, my app does not contain ads |
| Target audience | 18 and over فقط — قرار صاحب التطبيق (اختيار أعمار أصغر يُدخل التطبيق في سياسة العائلات) |
| News app | No |
| Government app | No |
| Financial features | My app doesn't provide any financial features |
| Advertising ID | No (الحزمة لا تحمل إذن AD_ID) |

### Content rating (استبيان IARC)

- Email: `support@alshaye.ai`
- Category: **All other app types** (Utility, productivity, communication or other)
- عنف، جنس، لغة، مواد مخدّرة، قمار: **No** لكلها.
- هل يتبادل المستخدمون محتوى أو يتواصلون؟ **Yes** — قرار صاحب التطبيق. السبب: طلب المساعدة يحمل رسالة قصيرة إلى الأقارب الموافق عليهم فقط.
- هل يشارك التطبيق موقع المستخدم مع مستخدمين آخرين؟ **Yes** (مع طلب المساعدة فقط، وللأقارب الموافق عليهم).
- هل يسمح بشراء سلع رقمية؟ **No**.

### Data safety

تُنسخ من جدول «Google Play — Data safety» في listing.md، مع:

- Does your app collect or share any of the required user data types? **Yes**
- Is all of the user data encrypted in transit? **Yes**
- Account creation: التطبيق ينشئ حسابًا بلا كلمة مرور (الاسم فقط؛ رقم الجوال اختياري).
- Delete account URL: `https://afiati.alshaye.ai/delete-account/`
- هل يمكن حذف البيانات دون حذف الحساب؟ **No**
- لكل نوع بيانات: **Collected**، غير **Shared**، غير مؤقت (not processed ephemerally)، والغرض كما في الجدول.

### Health apps

- وصف الوظيفة: تذكير بمواعيد الأدوية التي يدخلها المستخدم؛ لا يقدم التطبيق تشخيصاً أو وصف علاج أو توصيات بالجرعات.
- إقرار Google Play: **Medication and treatment management**، لأن تعريف Google لهذه الفئة يشمل تذكيرات الأدوية صراحةً: https://support.google.com/googleplay/android-developer/answer/14738291
- لا تختَر **Emergency and first aid**: زر المساعدة يرسل طلب مساعدة عائلية فقط، ولا يقدم إرشادات إسعاف أو خدمة طوارئ.
- ليس جهازًا طبيًا ولا يقدّم تشخيصًا. قياس النبض تقديري، والتنبيه مكتوب في آخر الوصف.

### الأذونات (إن سأل الموقع عنها)

| الإذن | الغرض |
|---|---|
| SCHEDULE_EXACT_ALARM | تذكير الجرعة في وقتها الدقيق، وهو وظيفة التطبيق الأساسية |
| ACCESS_FINE_LOCATION / COARSE | الموقع مع طلب المساعدة فقط، والتطبيق مفتوح. لا موقع في الخلفية |
| CAMERA | قياس تقديري للنبض بالكاميرا الخلفية، ولا تُحفظ صورة |
| POST_NOTIFICATIONS | تذكير الجرعات وتنبيهات العائلة |

## 6. Countries / regions

قرار صاحب التطبيق. الاقتراح: كل الدول. رقم الإسعاف 997 في التطبيق خاص بالسعودية، ومعه خانة لرقم طوارئ يختاره المستخدم.

## 7. قبل النشر العام (Production)

- حسابات المطوّرين الشخصية المنشأة بعد نوفمبر 2023 يشترط Google لها اختبارًا مغلقًا بـ 12 مختبِرًا لمدة 14 يومًا قبل فتح Production. إن ظهر هذا الشرط في الحساب فيُنشأ مسار Closed testing أولًا.
- نسخة المتجر توقيعها يختلف عن النسخة المثبتة يدويًا على جوال صاحب التطبيق، فلا تُثبَّت فوقها. لا تُحذف النسخة الحالية قبل ترتيب نقل الحساب.
