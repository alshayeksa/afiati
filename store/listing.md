# Afiati store listing (App Store and Google Play)

Copy each field as is. Character limits were checked with `python store/check_listing.py`.

Links:
- Privacy: https://afiati.alshaye.ai/privacy/ (English: https://afiati.alshaye.ai/en/privacy/)
- Support: https://afiati.alshaye.ai/support/ (English: https://afiati.alshaye.ai/en/support/)
- Marketing site: https://afiati.alshaye.ai/
- Account deletion (Google Play): https://afiati.alshaye.ai/delete-account/

Files to upload:
- App Store screenshots (iPhone 6.9-inch, 1320x2868): `store/screenshots/ar/` and `store/screenshots/en/`. The build is already in TestFlight.
- Google Play phone screenshots (1080x2100): `store/screenshots/play/ar/` and `store/screenshots/play/en/`.
- Google Play feature graphic (1024x500): `store/screenshots/play/feature-ar.png` and `feature-en.png`.
- Google Play icon (512x512): `store/screenshots/play/icon-512.png`.
- Google Play app bundle: `store/upload/Afiati-2.0-build20.aab` (not in git). Rebuild with a higher number for every later upload:
  `AFIATI_BUILD_NUMBER=21 ./gradlew bundleRelease` in `native/android`.
  It is signed with the upload key `native/android/afiati-upload.jks`, whose password is in `native/android/keystore.properties`. Both are outside git, so keep a backup copy of the two files.

---

## Arabic (primary language)

### App name (30)
عافيتي

### Subtitle — App Store (30)
تذكير الدواء وطمأنينة العائلة

### Short description — Google Play (80)
تذكير بكل جرعة في وقتها، وعائلتك تطمئن عليك وتصلها طلبات مساعدتك فورًا.

### Promotional text — App Store (170)
دواؤك في وقته، وعائلتك معك: تذكير واضح لكبار السن، وأبناؤهم يرون التزامهم بالدواء بموافقتهم، ويصلهم طلب المساعدة مع الموقع بضغطة واحدة.

### Description (4000)
عافيتي يذكّرك بكل جرعة في وقتها، ويُطمئن أبناءك وأقاربك عليك دون مكالمات قلقة ولا أسئلة متكررة.

صُمّم لكبار السن أولًا: خط كبير، وأزرار واضحة، وخطوات قليلة. ويعمل بالعربية والإنجليزية مع التاريخ الهجري.

تذكير لا يفوتك
• إشعار في الوقت الدقيق، تسجّل منه الجرعة بضغطة واحدة.
• داخل التطبيق تومض بطاقة الجرعة مع نغمة لمدة 15 دقيقة حتى تسجّلها، ويمكنك إيقاف النغمة من الإعدادات.
• جرعات اليوم مرتبة: الصباح والظهر والمساء والليل.
• سجّلت بالخطأ؟ تراجع بضغطة.

عائلتك معك
• ادعُ ابنك أو ابنتك برمز من 6 أرقام أو رمز QR.
• أنت من يوافق، وتختار ما يراه كل قريب: كل شيء، أو أخذتَ أم لا فقط، أو تنبيهات التأخير فقط.
• إن فاتتك جرعة ساعةً يصلهم تنبيه، ويستطيعون إرسال تذكير لطيف لك.
• إذا قارب دواء على النفاد يعرفون ليشتروه لك.

زر «أحتاج مساعدة»
• ضغطة واحدة تُرسل تنبيهًا عاجلًا لكل من يتابعك، مع موقعك على الخريطة إن سمحت به.
• يتكرر التنبيه حتى يرد أحدهم، وحين يرد يصلك «فلان قادم إليك» بنغمة هادئة.
• زر الاتصال بالإسعاف 997 ورقم الطوارئ أمامك دائمًا.

صحتك في مكان واحد
• أدويتك بجرعاتها ومواعيدها ومخزونها، مع تنبيه قبل النفاد.
• قياس تقديري للنبض بكاميرا الجوال، داخل جوالك ودون حفظ أي صورة.
• سجل للضغط والسكر والحرارة، وسجل التزامك بالأيام.

يعمل بدون إنترنت
التذكيرات وتسجيل الجرعات محفوظة على جوالك أولًا، وتُزامَن مع عائلتك حين يعود الاتصال.

خصوصيتك بيدك
لا كلمة مرور ولا إعلانات، ولا نبيع بياناتك. موقعك لا يُرسل إلا حين تطلب المساعدة، وتحذف حسابك وكل بياناتك من التطبيق متى شئت.

تنبيه: عافيتي مساعد للتذكير والمتابعة، ولا يقدّم تشخيصًا ولا يغني عن الطبيب أو الصيدلي. قراءات النبض تقديرية. في الطوارئ اتصل بالإسعاف 997 مباشرة.

### Keywords — App Store (100, comma-separated, no spaces after commas)
دواء,أدوية,منبه,تذكير,جرعة,كبار السن,والدين,عائلة,صحة,ضغط,سكر,نبض,مساعدة,طوارئ,صيدلية

### What's new
أول إصدار من عافيتي: تذكير الأدوية، ومتابعة العائلة، وزر طلب المساعدة.

---

## English

### Subtitle — App Store (30)
Medicine reminders for family

### Short description — Google Play (80)
A reminder for every dose, and a family that knows you're okay or need help.

### Promotional text — App Store (170)
Your medicine on time, your family by your side: clear reminders for older adults, and relatives who see how they're doing and get help requests with the location.

### Description (4000)
Afiati reminds you of every dose on time, and reassures your children and relatives without worried calls or repeated questions.

Designed for older adults first: large text, clear buttons and few steps. In Arabic and English, with the Hijri date.

Reminders you won't miss
• An on-time notification you can mark the dose from in one tap.
• In the app, the dose card flashes with a chime for 15 minutes until you mark it. You can turn the chime off in Settings.
• Today's doses, grouped by morning, noon, evening and night.
• Marked one by mistake? Undo it in one tap.

Your family with you
• Invite your son or daughter with a 6-digit code or a QR code.
• You approve, and you choose what each relative sees: everything, taken or not only, or missed-dose alerts only.
• If a dose is an hour late, they get an alert and can send you a gentle reminder.
• When a medicine is running low, they know so they can buy it.

The “I need help” button
• One tap sends an urgent alert to everyone who follows you, with your location on the map if you allow it.
• The alert repeats until someone answers. When they do, you hear “… is coming to you” with a calm chime.
• The 997 ambulance and your emergency number are always one tap away.

Your health in one place
• Your medicines with doses, times and stock, with a reminder before you run out.
• An estimate of your pulse with the phone camera, measured on your phone, with no photo saved.
• A log for blood pressure, blood sugar and temperature, and your adherence day by day.

Works offline
Reminders and dose logging are saved on your phone first, and sync with your family when you're back online.

Your privacy, your choice
No password and no ads, and we never sell your data. Your location is sent only when you ask for help, and you can delete your account and all your data from the app at any time.

Note: Afiati helps with reminders and follow-up. It does not diagnose and does not replace your doctor or pharmacist. Pulse readings are estimates. In an emergency, call 997 directly.

### Keywords — App Store (100)
medicine,medication,pill,reminder,dose,elderly,parents,family,caregiver,health,pulse,SOS,pharmacy

### What's new
The first release of Afiati: medicine reminders, family follow-up and a help button.

---

## Settings in App Store Connect

- **Primary category:** Medical. **Secondary:** Health & Fitness.
- **Age rating:** answer "None" to every question, which gives 4+. The app has no medical or treatment information, no user-to-user messaging and no web content.
- **Price:** free. No in-app purchases.
- **Copyright:** © 2026 Shaye Alshaye
- **App Review notes** (paste into "Notes"):
  - No login is needed: open the app, tap «لنبدأ / Let's start», type any name, then «ابدأ استخدام عافيتي». Only the name is required: phone number, gender and email are optional and can be left empty.
  - To see family features, install on a second device. On the first device: Family > Invite a family member, which shows a 6-digit code. On the second device: Family > I follow > Follow a relative by code. Approve on the first device.
  - The pulse measurement uses the back camera and flash on the device only. It is labelled as an estimate, not a diagnosis.
  - The help button alerts approved relatives only. It does not call emergency services by itself; the 997 button opens the phone dialer.
  - Account deletion: Settings > Delete my account and data.

## App Privacy (App Store) — what to declare

Tracking: **No.**

Data collected, all **linked to the user** and **not used for tracking**:

| Type | Data | Purpose |
|---|---|---|
| Contact Info | Name, Phone Number (optional), Email Address (optional) | App Functionality |
| Health & Fitness | Health (medicines and dose history) | App Functionality |
| Location | Precise Location (only with a help request) | App Functionality |
| Identifiers | Device ID (random app identifier) | App Functionality |
| Usage Data | Product Interaction (days the app was used) | Analytics |
| Location | Coarse Location (country only, from the connection) | Analytics |

Not collected:
- Pulse and vital signs stay on the phone.
- Photos: the camera image is never saved.
- Contacts.

## Google Play — Data safety

Collected: yes. Shared with third parties: no. Encrypted in transit: yes. Users can request deletion: yes (in the app and at /delete-account/).

| Category | Data type | Collected | Purpose | Optional |
|---|---|---|---|---|
| Personal info | Name | Yes | App functionality, Account management | Required |
| Personal info | Phone number | Yes | App functionality | Optional |
| Personal info | Email address | Yes | App functionality | Optional |
| Health and fitness | Health info (medicines, doses) | Yes | App functionality | Required |
| Location | Precise location | Yes | App functionality (help requests) | Optional |
| Location | Approximate location (country) | Yes | Analytics | Required |
| App activity | App interactions (active days) | Yes | Analytics | Required |
| Device or other IDs | Device ID (random) | Yes | App functionality | Required |

Pulse, vital signs and photos: not collected (they stay on the device).

The app reminds users about medication times they enter. It does not diagnose conditions, prescribe treatment or recommend dosages. For the Google Play health declaration, select "Medication and treatment management": Google's definition explicitly includes medication reminders (https://support.google.com/googleplay/android-developer/answer/14738291). Do not select "Emergency and first aid": the help button only sends a request to approved family members and provides no first-aid instructions or emergency service.
