# Project Log

## 2026-11-27 - Help button (زر المساعدة)

### Change
- Worker (`worker/src/help.ts`):
  - `POST /v1/help` creates a request and pushes an urgent alert to every approved relative, whatever privacy level they were given. The alert includes the elder's phone number so they can call. Pressing again while a request is open alerts the family again instead of creating a second request. Limit: 10 requests per hour.
  - `POST /v1/help/:id/acknowledge` is "I'm coming". The first relative to answer is kept. The elder gets "<name> قادم إليك" and the other relatives are told who responded. Strangers get 404.
  - `POST /v1/help/:id/resolve` is "I'm fine" (elder only). It is recorded as cancelled if nobody had answered yet, otherwise resolved. The family is told.
  - `GET /v1/help/active` returns the elder's own active request and active requests of people the user follows (12 hours).
  - Cron trigger every minute (`wrangler.jsonc`): unanswered requests are pushed again every 2 minutes, up to 5 alerts in total, for one hour. Repeat alerts are not stored again in the notifications list.
- Android:
  - A red "أحتاج مساعدة" card on Today shows the current state ("sent", "<name> قادم إليك").
  - The help screen counts down 5 seconds with "Send now" and "Cancel, I'm fine", then shows a waiting screen and finally "<name> قادم إليك" with an "I'm fine now" button.
  - The "Call ambulance 997" button and the emergency contact button are always visible and work without internet. They open the dialer and never call by themselves.
  - New "رقم للطوارئ" setting, kept on the phone only.
  - Relatives see a pulsing red card at the top of every tab, with "Call" and "I'm coming".
  - Help alerts use a new "طلبات المساعدة العاجلة" channel with the alarm sound and a long vibration. The notification has "I'm coming" (answers without opening the app) and "Call" buttons. Alerts for one request replace each other instead of piling up.
- Fixed: the join-code sheet now opens the number keyboard by itself.

### Verification
- Local end-to-end with the mock Google server: 32/32 passed (urgent push to all relatives including alerts-only, phone number only for relatives, permissions, second press, first responder kept, notifications to the elder and other relatives, resolve and cancel, cron re-alert and its 2-minute spacing, no duplicate stored alerts).
- Production sync 20/20 and family 26/26 after deploying.
- Samsung SM-A566B, elder side: help button, 5-second countdown, "sent" screen, a relative answered by API, the phone showed "Khalid قادم إليك" and updated the screen, and "I'm fine now" notified the relative.
- Samsung, relative side: the phone followed a test elder. Her help request arrived as an urgent notification with "I'm coming" and "Call". Tapping "I'm coming" on the notification answered her request, and she received "Abu Khalid قادم إليك". The in-app red card appeared at the top of the tab.

### Not done
- Sharing the elder's location with the alert. The server accepts latitude and longitude, but the app does not ask for location permission yet.

## 2026-11-27 - Family push notifications (Firebase Cloud Messaging)

### Change
- Firebase project `afiati-89b21`. `native/android/app/google-services.json` and the service account key in `push-notification/` are kept out of git. The key is stored as the Worker secret `FCM_SERVICE_ACCOUNT`.
- Worker (`worker/src/fcm.ts`): sends FCM HTTP v1 data messages at high priority. It signs the OAuth assertion with the service account key (RS256), caches the access token, and clears tokens that Google reports as gone. `PUT /v1/me/push-token` accepts FCM tokens as well as Expo tokens. Expo tokens still go to Expo Push.
- Android: `PushService` shows family alerts on a new "تنبيهات العائلة" channel, and family reminders on the medication channel. The token is registered during sync and re-sent when Firebase rotates it. Tapping an "invite request" alert opens Family and shows the approval sheet; other alerts open the notifications sheet.

### Verification
- Local end-to-end against a mock Google server: 14/14 passed (assertion signature and scope, high priority, string data, channel, token reuse, stale token cleared).
- Production sync 20/20 and family 26/26 after deploying.
- Real Google OAuth accepted the service account key.
- Samsung SM-A566B (Android 17): with the app in the background, a join request and a family reminder both arrived as phone notifications. Tapping the join request opened the approval sheet. Test data was then removed from the phone and the server.

## 2026-11-27 - Native Android app (Kotlin + Jetpack Compose)

### Why
The owner asked for real native apps (Kotlin for Android, Swift/SwiftUI for iOS) with the look of the Mawja app (`D:\projects\mawja`), and a redesign that is easier for elderly users. Android comes first because it can be built and tested on this Windows machine.

### Change
- New project in `native/android` (package `com.alshayeksa.afiati`, minSdk 26, targetSdk 36). The Expo app is untouched and keeps working until the native apps replace it.
- Design taken from Mawja: near-black background with a soft top glow, glass cards, glowing primary button, animated wave ribbon, floating pill tab bar with a round add button, Tajawal font, six colour themes plus dark, light and automatic modes. The default theme is ocean blue to match the Afiati logo. Text is larger than Mawja's, with an extra "large text" switch.
- Screens: welcome and profile setup; Today (greeting, Gregorian and Hijri date, save/sync status, adherence ring, a focus card with one big "I took it" button for the due dose, doses grouped by morning, noon, evening and night, low-stock cards); My medications (swipe or long-press to add stock or stop a medication, details sheet); History (7-day and 30-day adherence, full-day streak, 30-day strip, per-day doses); Family (followers and following, pending request card, invite sheet with 6-digit code, QR and share, join sheet, approval sheet with privacy levels, relative's day screen with "send a gentle reminder"); notifications sheet; settings sheet (notification and exact-alarm status, theme, large text, sync status, about); profile sheet.
- Add medication: six short steps with large controls. Doses can be halves. A new large-button time picker replaces the clock dial. At most 4 times a day, matching the server limit (the Expo wizard allowed 5, which the server rejects).
- Taking a dose shows "Undo" for 5 seconds before it is saved. A dose more than an hour early asks for confirmation.
- Reminders: one exact alarm per medication time (`AlarmManager`), rescheduled after boot, app update and time changes. The notification has "I took it" (records the dose directly) and "Remind me in 10 minutes".
- Data: the same SQLite tables, outbox and conflict rules as the Expo app. Dose ids use the same `sha256(medication_id|scheduled_at)` UUID. Logs are created for today and the 6 previous days (from the day a medication was added), so missed days show as missed. Doses scheduled before a medication was added are not created.
- Sync: the same order as the Expo engine (register once, push profile, push outbox in batches of 25, pull by server cursor). Background sync through `JobScheduler`: every 15 minutes, and soon after any change once the network is available.
- Unexpected errors in background work show a short message instead of closing the app.
- CI: `.github/workflows/android.yml` runs unit tests and builds a debug APK when `native/android/**` changes.

### Server
- Deployed the Worker to `https://afiati-api.alshayeksa.workers.dev` with a new D1 database `afiati` (`424e4dd1-5315-4db6-917b-a2785aadfa4f`). The end-to-end sync and family tests passed against production, and the test data was then deleted.

### Verification
- Unit tests (JVM): 9/9 passed (dose id matches the TypeScript algorithm, ISO format, local schedule times, weekday numbering, next occurrence, conflict rules).
- Emulator (Android 11, 1080x1920): onboarding, adding a medication, taking a dose with undo, all four tabs, invite code from the server, a test relative joining by API, approval in the app, the relative reading the day and sending a reminder, notifications and settings sheets.
- Production D1 received the profile, device, medication and dose logs from the emulator.

### Known gaps
- Push notifications: family alerts did not pop up on the phone. *(Done: see the Firebase entry above.)*
- iOS (Swift/SwiftUI) is not started yet.

## 2026-11-27 - Move backend to Cloudflare (step 3: family + notifications)

### Change
- Worker endpoints replace the Supabase Edge Functions `generate-invite-code`, `join-family`, `approve-family-link`, `send-family-reminder` and the RLS read rules:
  `GET /v1/family`, `POST /v1/family/invitations`, `POST /v1/family/join`, `POST /v1/family/respond`,
  `GET /v1/family/patients/:id/today`, `POST /v1/family/patients/:id/remind`, `GET /v1/notifications`, `POST /v1/notifications/read-all`.
- Privacy levels are enforced in the Worker: `full` returns medications and dose logs, `status_only` returns dose logs only, `alerts_only` returns neither.
- Fixed the old RLS hole: only the patient can approve a pending request. A caregiver can no longer insert an active link for themselves.
- One invite code is still valid for several relatives for 24 hours, and each join still needs the patient's approval. A new code revokes the old one. Each device may try at most 10 codes per hour.
- Family reminders are limited to 1 per caregiver per patient every 10 minutes.
- Responses expose only the other person's name, never their phone number or email.
- Every notification is stored in `notifications_log` and pushed through Expo Push to the user's devices.
- App: added `lib/family.ts`. `familyStore`, `invite`, `join`, `privacy-approval`, `patient/[id]` and `notifications` now use the Worker. Removed `lib/supabase.ts`, `@supabase/supabase-js` and `react-native-url-polyfill`.

### Known gap
The app has never registered an Expo push token: no `getExpoPushTokenAsync` call existed, even with Supabase. Notifications are stored and appear in the notifications screen, but they do not pop up on the phone yet. Token registration needs an EAS project id and FCM credentials, and is planned together with the help button.

### Verification
- App TypeScript: passed. App tests: 8/8 passed. Android Metro bundle export: passed.
- Worker TypeScript: passed. Worker end-to-end against local D1: family 26/26, sync 20/20.

## 2026-11-27 - Move backend from Supabase to Cloudflare (steps 1-2: database + sync)

### Why
The free Supabase project pauses after a period of inactivity, and keep-alive pings did not work reliably. Cloudflare Workers + D1 are free at this scale, never pause, and include cron triggers for scheduled tasks.

### Change
- New `worker/` folder (Cloudflare Worker + D1). The schema is in `worker/migrations/0001_init.sql`, converted from `supabase/migrations/*.sql`, plus `devices` (replaces Supabase Auth) and `help_requests` (help button).
- Identity: on first sync the phone registers with `POST /v1/register` and receives a device token, stored in `sync_state.device_token`. `patients_local.auth_user_id` now holds the Worker device id. Registering an existing profile id is refused, so a profile cannot be taken over.
- Sync: `POST /v1/sync/push` (max 25 operations per request) and `GET /v1/sync/pull` with a server-side `server_seq` cursor per table, so phone clocks no longer affect sync. The conflict rules are unchanged: a newer medication wins, and a `taken` dose never reverts.
- Dose log ids are now derived from `sha256(medication_id|scheduled_at)` (`lib/sync/ids.ts`), so the same dose has the same id on every device.
- Outbox: operations the server rejects 5 times stop being sent, so they cannot block newer operations.
- The app reads the Worker URL from `EXPO_PUBLIC_API_URL`. Without it, sync reports `not_configured` and the app keeps working locally.

### Still on Supabase (next step)
Family screens (invite, join, approval, patient view, notifications) still call Supabase and will show a connection error until they are moved to the Worker. *(Done in step 3.)*

### Verification
- App TypeScript: passed. App tests: 8/8 passed.
- Worker TypeScript: passed.
- Worker end-to-end against local D1: 20/20 passed (UTF-8 Arabic, conflict rules, patient isolation, rejection of invalid rows, limits, paging order).

## 2026-07-24 - Elderly-friendly step 1 medication name screen

### Change
Rebuilt step 1 of `app/add-medication.tsx` per the elderly UX spec:

- Placeholder is now `اكتب اسم الدواء من العلبة`.
- Permanent quick suggestions (5 chips): دواء السكري، دواء الضغط، مسكن، دواء القلب، دواء المعدة.
- `عرض المزيد` button reveals 6 additional categories (فيتامينات، الحساسية، الكوليسترول، العين، الربو، المفاصل); tapping a category shows its sub-options under `اختر النوع` (max 6 per level) with a back button.
- Tapping any suggestion fills the name input and highlights the selected chip; the input stays editable and manual text is never overwritten.
- Empty name on `التالي` shows `اكتب اسم الدواء أولًا`.
- Design rules applied: no level shows more than 6 items, fonts >= 18, chips >= 56px, progressive disclosure (categories and sub-options hidden until requested).

### Verification
- TypeScript: passed.

## 2026-07-24 - Wheel time picker for medication schedule

### Context
In `app/add-medication.tsx`, step 4 (`متى تأخذ الدواء؟`) used a plain `TextInput` for each dose time, which was error-prone and unprofessional.

### Change
- Added `components/TimeWheelPicker.tsx`: a modal wheel picker (hours 1-12, minutes 00-59, ص/م toggle) built with `FlatList` snap scrolling. Pure React Native, no new native dependency, so no rebuild is required.
- Step 4 now shows each dose as a tappable row (`الجرعة الأولى`...) with the formatted time and a clock icon; tapping opens the picker.
- Times are still stored as `HH:mm` 24-hour strings, so repositories, notifications, and sync are unchanged.
- The confirmation step now displays times via `formatTime` (Arabic 12-hour format) like the rest of the app.

### Verification
- TypeScript: passed.
- Tests: 5/5 passed.

## 2026-06-23 - RTL alignment inside Add Medication card

### Context
In `app/add-medication.tsx`, the first card in the add-medication flow contains the title `ما اسم الدواء؟`.
Although the text itself is Arabic and uses RTL text styles, it appeared on the left side of the card.

### Goal
Keep the title visually aligned to the right side of the card without forcing the title to stretch across the full card width and without adding `flex: 1`.

### Fix
The card container for the medication-name step uses `direction: 'rtl'`.
Inside an RTL container in React Native, `flex-start` represents the visual start of the RTL row, which is the right side.

So the fix was:

```ts
nameCard: {
  direction: 'rtl',
  alignItems: 'flex-start',
  borderWidth: 1.5,
  borderColor: Colors.line,
  padding: 16,
  gap: 12,
}
```

The suggestions row also uses:

```ts
alignSelf: 'flex-start'
```

### Why
Using `alignItems: 'flex-end'` in an RTL container did not move the title to the right as expected. In this layout, `flex-start` is the correct value because it follows the RTL writing direction. This keeps compact text like `ما اسم الدواء؟` naturally sized while placing it on the right.

### Rule of Thumb
For manually controlled RTL layouts in this project:

- Use `direction: 'rtl'` on the relevant container.
- Use `flex-start` when you want children to begin from the right in that RTL container.
- Avoid `flex: 1` or forced full-width text unless the element truly needs to fill the row.

## 2026-06-23 - Removed medication image scanning

### Context
The medication image scanning experiment was removed because it made the add-medication flow too slow.

### Goal
Keep the add-medication screen fast and focused on manual entry plus quick suggestion chips.

### Fix
Removed the camera/photo buttons, image-reading logic, related permissions, and unused image/OCR dependencies.

- `تصوير الدواء`
- `من الصور`


### Why
Manual entry is currently faster and more reliable for the target flow.

## 2026-07-15 - Offline-first SQLite transition

### Implemented

- Upgraded the project and native Android build to Expo SDK 56.
- Added `expo-sqlite`, `expo-network`, `expo-crypto`, `expo-background-task`, and `expo-task-manager`.
- Added a versioned `afiati.db` database with WAL and foreign keys.
- Added a stable, locally generated UUID for each patient. The patient UUID does not change after cloud sync.
- Added first-run local profile setup: name and phone are required; email is optional.
- Added Repository-based local reads and writes for medications and medication logs.
- Added local daily-log generation, stock decrement, soft deletion, and duplicate-medication warning.
- Added local daily medication reminders.
- Added an Outbox whose operations survive app restarts and are retried after connectivity returns.
- Added sync triggers on app start, foreground resume, network recovery, and best-effort background execution.
- Added conflict rules: newer medication versions win, and a `taken` dose never returns to `pending`.
- Restricted family, invitations, remote notifications, and patient-following screens to online operation.
- Added a real online family patient view and a family reminder Edge Function source.
- Applied `20260715090000_offline_first.sql` to the remote Supabase database, including the new identity columns and RLS policies.

### Verification

- TypeScript: passed.
- Sync conflict/offline tests: 5/5 passed.
- Expo Doctor: 21/21 passed.
- Android SDK 56 Debug build: passed for `arm64-v8a`.
- Samsung device: installed and opened without runtime or SQLite errors.
- Samsung offline test: created a local patient, added a medication and daily dose, force-stopped the app, reopened it offline, and confirmed the data persisted.
- Wi-Fi and mobile data were restored after the test.

### Cloud activation remaining

- Supabase Anonymous Sign-Ins are currently disabled. They must be enabled for silent cloud identity creation and Outbox upload.
- Edge Function deployment requires `SUPABASE_ACCESS_TOKEN`; the database service-role key cannot deploy functions.
- Legacy records owned by the old fixed `DEV_USER` were left untouched. Reassign them only after the real patient identity is verified; automatic claiming by an unverified name, email, or phone would be insecure.
- Until those two cloud settings are completed, personal features continue to work locally, while sync and family activation report a controlled error and retain pending Outbox operations.

## 2026-11-27 - Scheduled family alerts: missed doses and low stock

### Change
- Worker (`worker/src/alerts.ts`, migration `0002_scheduled_alerts.sql`, same cron every minute as help):
  - Missed doses: a dose still not taken one hour after its time (and at most 3 hours old) is reported once to every approved relative, in a single message per elder ("فاتت <name> جرعتان"). Medicine names are shown only to full-privacy relatives. If the elder's phone has not reached the server since the dose, the message says the dose may have been taken but not synced. The server never changes dose status; `medication_logs.family_notified_at` records that the dose was reported.
  - Low stock: a medicine at or below its alert level is reported once to full-privacy relatives, only between 09:00 and 21:59 in the elder's time zone. It is reported again only after a refill above the level. Tracked in `medications.stock_alerted_at`.
  - The phone sends its IANA zone in `X-Timezone`. It is stored in `devices.timezone` (invalid values are ignored; default Asia/Riyadh).
  - Bookkeeping columns are hidden from sync pull. The cron runs each job separately, so one failure does not stop the others.
- Android:
  - Each sync creates today's and tomorrow's doses first, so the server knows about doses before they are due even if the app is not opened.
  - "أخذتها" from the notification now syncs immediately (8 seconds at most, then a background job), so the family does not get a false missed-dose alert.
  - Local low-stock notification for the elder after taking a dose, once per crossing, cleared by a refill. Works offline.
  - Tapping a missed-dose or low-stock alert opens that relative's day with the remind button.

### Verification
- Local end-to-end with the mock Google server: 30/30 passed (grouping, privacy, once only, late take, offline remark, no family, stopped medicine, stock once and again after refill, night hold and morning send, invalid zone). Help regression 32/32.
- Production sync 20/20 and family 26/26 after deploying. The Samsung reports Asia/Riyadh to the server.
- Not yet seen on a real phone as a relative: the owner's real profile is on the Samsung, so no test family was linked to it.

## 2026-11-27 - Heart rate with the camera (قياس النبض)

### Change
- Android only, fully on the phone: no image is stored or sent, and readings stay in local SQLite (`heart_rate_local`, database version 2 with an upgrade step).
- PPG: the back camera (CameraX 1.7.0, 320x240 YUV) with the torch on. Each frame is reduced to the mean luma and chroma of the central half.
- Finger detection by strong red chroma. Measurement starts only after the finger is on, ignores the first 3 seconds while exposure settles, and restarts if the finger is lifted for more than 0.7 seconds.
- `pulse/PulseMath.kt`: resample to 30 Hz, two-way Butterworth band-pass 0.7–3.5 Hz, autocorrelation and sub-frame peak timing. A number is shown only when the two methods agree within 10%, autocorrelation clarity is at least 0.45, and 70% of beat intervals are steady. Otherwise the app asks to measure again and never guesses.
- 30 seconds of measuring. A provisional number appears after 10 seconds only if it passes the same checks.
- The torch turns off when measuring finishes, is stopped, the app goes to the background, the phone gets hot (thermal status severe), or after 90 seconds without a complete reading. The screen stays on while measuring.
- UI: a «قياس النبض» card on Today with the last reading, plus an intro with drawing and tips, a live progress ring and wave, the result with save and «measure again», and the last 5 readings. A gentle note appears outside 50–110 at rest, and «قراءة تقديرية وليست تشخيصًا طبيًا» is always shown.

### Verification
- Unit tests: 7 rates from 48 to 160 bpm with noise, lighting drift, uneven frame rate and a dicrotic wave, all within 2 bpm. Twenty pure-noise signals and a flat signal gave no number.
- Samsung SM-A566B: camera permission, torch on, live wave with clear beats and dicrotic notch, result 70 bpm saved. The camera was closed afterwards. The upgrade from database version 1 kept the owner's data.

### Not done
- Health Connect (Android) and HealthKit (iOS) export.
- Accuracy against a reference device on elderly users.

## 2026-11-27 - Help request: location on Google Maps, reason, time, grammatical gender

### Change
- Worker (migration `0003_help_details.sql`, `worker/src/arabic.ts`, `worker/src/help.ts`):
  - `profiles.gender` (male/female/NULL), set at registration and by `PUT /v1/me`. Older builds that do not send it keep the stored value.
  - Help messages follow the elder's gender (يحتاج/تحتاج، ضغط/ضغطت، اتصل به/بها) and the responder's gender (قادم/قادمة، في طريقه/طريقها). Unknown gender uses the masculine form.
  - The alert body: the chosen reason, then the press time in the elder's zone («ضغطت زر المساعدة الساعة 2:15 م»), then «موقعها مرفق، اضغط «الخريطة»» when located.
  - Location: `latitude`, `longitude`, `accuracy` with the request, or later through `POST /v1/help/:id/location`. If nobody has answered, the family is alerted again with the map (not stored twice). If answered, a quiet `help_location` message is sent.
  - The push carries `map_url` (`https://www.google.com/maps/search/?api=1&query=lat,lng`). Coordinates go only to relatives; the elder gets `location_shared` only.
- Android:
  - «أنا: رجل / امرأة» in onboarding (required) and in «ملفي». Local database version 3.
  - Help screen:
    - Four quick reasons during the countdown (سقطت، أشعر بدوخة، ألم في الصدر، ضيق في التنفس). Tapping one sends immediately with it.
    - Location: the last known location (up to 10 minutes old) is sent with the request, and a fresh fix follows when found. Sending is never delayed.
    - The sent screen shows «وصل موقعك لعائلتك», a button to allow location, or a button to turn location on.
  - Location permission row in Settings. Location is read only while the help screen is open, never in the background.
  - Relatives: a «الخريطة» button on the urgent notification (next to «أنا قادم» and «اتصال»), and «موقعها على خرائط Google · بدقة 12 م تقريبًا» in the red card.
  - Onboarding text corrected: the phone number and location reach the family only when help is requested.

### Verification
- Local end-to-end: new help details 27/27 (gender both ways, time in Riyadh, reason, map link, late location re-alert and quiet update, permissions, invalid coordinates, older-build profile update). Help regression 32/32 and alerts 30/30.
- Production after deploy: sync 20/20, family 26/26. Test accounts removed; only the owner's account remains.
- Not yet installed on the Samsung: it disconnected from the computer before installation.

## 2026-11-27 - Daily greetings from the database, smaller titles

### Change
- D1 table `greetings` (migration `0004_greetings.sql`) seeded with the owner's 30 greetings. Public `GET /v1/greetings` returns the active ones.
  - Add: `INSERT INTO greetings (text) VALUES ('...');`
  - Hide: `UPDATE greetings SET is_active = 0 WHERE id = ...;`
- Android: the home screen shows the day's greeting (30sp, glow colour) instead of the time-of-day greeting and the name, which is already in the top bar.
  - A random order is fixed per cycle, so every greeting appears once before any repeats, and the same day always shows the same greeting.
  - The list is cached on the phone, bundled for first launch offline, and refreshed at most every 12 hours (also on returning to the app).
- Titles of «أدويتي», «السجل» and «العائلة» reduced from 40 to 32sp.

### Verification
- Production: `/v1/greetings` returns 30 greetings with correct Arabic.
- Unit tests: no repeat within a cycle, stable per day, empty and single lists. All 20 unit tests pass.
- Not yet installed on the Samsung (not connected).

## 2026-11-27 - Home screen rework, pulse wave, vital signs

### Change
- Home (Today):
  - Today's doses come first and the daily progress card comes last.
  - The «أحسنت · أخذتها 3:36 م» note sits inside the dose card. The separate "next dose" card is gone; upcoming doses say "in 4 hours".
  - The help button moved to the Family tab so it is not pressed by mistake. Home shows it only while a request is active.
  - A small «العلامات الحيوية» link sits on the left of the greeting.
  - Lighter typography: headings 23–40 scaled by 0.87, line height 1.6, section titles 19.
- Pulse wave (`PulseWave` in Theme.kt): a ribbon of thin glowing lines that gathers into two ECG-shaped heartbeats beating once a second. A white head draws the line from edge to edge every 3.6 seconds, with a start glow and an end glow, and colours shifting between violet, blue, cyan and sea green.
- Vital signs (`ui/Vitals.kt`, `data/Vitals.kt`, local table `vital_readings_local`, database version 4):
  - Pulse by camera, plus manual blood pressure, blood sugar (fasting, after a meal, any time) and temperature.
  - Each card shows the last value with unit, a status chip (normal / slightly high / high / very high / low / very low), the time and the normal range.
  - Ranges: AHA for blood pressure, ADA for sugar, oral temperature, resting pulse.
  - Urgent readings advise calling a doctor or 997. Input is validated (typos, systolic must exceed diastolic). Each sign keeps its last 5 readings, deletable.
  - Readings stay on the phone.
- Fixed during review: blood pressure fields read «120 / 80» left to right, numeric ranges no longer render reversed in Arabic text, and the sugar context chips are no longer cut off.

### Verification
- Unit tests: vital ranges (4), plus 20 earlier tests.
- On the Samsung: home order, vital signs screen, and the blood pressure and sugar entry sheets.

## 2026-11-27 - Arabic / English interface

### Change
- `L10n.kt`: `Lang` (saved choice, Arabic by default, loaded in AfiatiApp so notifications follow it too) and `tr(ar, en)`.
  - A script replaced 644 Arabic UI literals after a per-line review. Stored values stay Arabic: dose units, which the server checks.
  - Enums and top-level lists read the language at use time.
- «ع/E» button in the top bar between «i» and the gear, and «اللغة · Language» at the top of Settings.
- The layout direction follows the language (RTL / LTR). Dates, the Hijri calendar, AM/PM, weekdays, dose plurals («1 tablet», «2 tablets»), greetings, notification channel names and notification actions all switch.
- Worker (migration `0005_language.sql`):
  - The phone sends `X-Language`, stored in `devices.language`.
  - `notifyUser` takes Arabic and English text and writes each family message in the reader's language. Older builds without the header get Arabic.
  - `greetings.text_en` holds the English of the 30 greetings, and `/v1/greetings` returns it.

### Verification
- Local end-to-end: language 15/15 (English and Arabic readers of the same alert, an older build, switching language, family reminder, greetings). Regression: help details 27/27, help 32/32, alerts 30/30.
- Production after deploy: sync 20/20, family 26/26. Test accounts removed.
- On the Samsung: the home screen in English, LTR layout, English dates and units.

## 2026-11-27 - Native iOS app (SwiftUI) and iPhone push

### Change
- `native/ios` (XcodeGen, iOS 16+, bundle id `ai.alshaye.afiati`): the same features and look as the Android app.
  - Medicines, the 6-step add wizard, history, family (invite code with QR, approval, following a relative), help with location, camera pulse (AVFoundation + torch, same PPG algorithm), vital signs, Arabic/English, appearance and larger text.
  - Same SQLite schema (version 4), outbox sync and conflict rules; dose ids match the server and Android.
  - Reminders are local notifications with «Taken» and «Remind me in 10 minutes». iOS keeps at most 64, so the nearest 56 doses are scheduled and refreshed on open, on every change or notification action, and in background refresh (BGAppRefreshTask).
- `.github/workflows/ios.yml`: unit tests on the simulator and an unsigned IPA on every push to `native/ios`. TestFlight is manual (`testflight` input) and skips with a notice until the app exists in App Store Connect.
- Worker `src/apns.ts`: iPhone tokens (`apns:<hex>`, `apns-dev:<hex>`) are pushed through APNs.
  - Help alerts carry the HELP_REQUEST category («I'm coming», Call, Map) and are Time Sensitive. Location updates carry the Map button.
  - Stale tokens (410) are cleared. Needs the secrets APNS_KEY, APNS_KEY_ID and APNS_TEAM_ID; without them, notifications are only stored.

### Verification
- GitHub Actions (macOS, Xcode 27): build succeeded, 16/16 unit tests (dose ids, ISO time, schedule, conflicts, reminder window, vital ranges, greetings, pulse algorithm), IPA produced.
- Local worker with a mock APNs that verifies the ES256 token: 22/22.
- TestFlight: signed with aps-environment production and uploaded ("UPLOAD SUCCEEDED with no errors").
- Worker deployed to production (version fa13b8c2). Production regression: sync and family all passed. Test accounts removed.
- Not yet: the APNS_* secrets on the worker, and a run on a real iPhone.

## 2026-11-27 - Owner controls: /forceupdate (service switch, forced update)

### Change
- Worker (`src/control.ts`, migration `0006_app_settings.sql`):
  - `/forceupdate`: a plain HTML form behind Cloudflare Access. The worker also verifies the Access JWT (RS256, audience, issuer, expiry) and requires the save to come from the page itself (Origin).
  - Per platform: enable forced update, minimum build, update link, and «refuse old builds on the server too».
  - Service switch: while paused, every API request gets 503 `service_off`, and the scheduled family alerts stop. Local medicine reminders keep working.
  - `/v1/app-config` is what the apps read. `/update` shows the store link in a browser.
  - The control page is served on `afiati.alshaye.ai` (custom domain). The API stays on workers.dev.
- Android and iOS:
  - Send `X-Platform` and `X-App-Build`.
  - Read the config on every open, every two minutes, and after a refused sync. The last state is kept offline.
  - Show a full-screen block («The service is paused» or «An Afiati update is available» with the update link). It keeps the emergency-contact and 997 call buttons.

### Verification
- Local: control 23/23 (Access refused without a token, or with a forged, expired or wrong-audience one; a cross-site save is refused; the service switch; forced update with and without enforcement; builds without headers).
- Production: `/v1/app-config` answers. `/forceupdate` returns 403 without Access. Sync and family regression all passed. Test accounts removed.
- Android unit tests and build passed; installed on the Samsung (data kept).

## 2026-11-28 - Edit a medicine, undo a dose, heart in the pulse wave, «I'm coming» sound

### Change
- Edit a medicine (Android and iOS): «Edit medicine» in the medicine sheet opens the wizard on a details page with an «Edit» link per line (name, dose, times, repeat, stock).
  - When the schedule changes, untaken doses from today on that are not in the new schedule become `skipped`, and new times already past today are recorded as `skipped` so they do not show as late.
  - `skipped` doses are hidden in the apps and in the family view.
- Today: tapping a dose no longer opens the medicine details; the row only marks the dose.
- Undo a dose: tapping the lit check asks «Didn't take it?» and puts the dose back to pending (stock +1).
  - Server: a `taken` dose still never reverts, except through the explicit `undo_taken` flag from the user's own phone, when newer than the stored row.
- Fixed: stopping a medicine left its future pending doses visible. Stopping now marks them `skipped`, and doses already stuck this way are filtered out (apps and family view).
- Pulse wave: a beating heart in the middle; the wave passes through it.
- «I'm coming» reaches the elder with a crystal chime (synthesized here) on its own channel `help-coming` instead of the alarm sound. iOS: `coming.wav` named in the APNs payload.

### Verification
- Local worker: undo 7/7 (plain pending cannot undo, stale undo ignored, explicit undo applies, retake works, skipped hidden from family), sync regression passed.
- Android unit tests and build passed. On the Samsung: the heart wave, the edit screen opens prefilled, tapping a dose row opens nothing, the stuck dose of a stopped medicine disappeared.
- Not yet verified on a device: saving an edit and undoing a dose (not done on the owner's real data), and the chime on a real «I'm coming».

## 2026-11-28 - Dose alert inside the app, crescent on the ambulance button

### Change
- Android and iOS: when a dose is due, its card in «Today's doses» flashes with an orange frame until the dose is marked. The flashing stops by itself after 15 minutes.
- A short chime (synthesized here, `dose_alert.ogg` / `dose-alert.wav`) repeats every 7 seconds while a dose is flashing and the app is open. It respects silent mode.
- Settings: new switch «Medicine time alert sound» (key `alert.sound`, on by default). Turning it off stops the chime and keeps the flashing.
- The usual notification is unchanged.
- The «Call ambulance» button shows a crescent instead of a cross (Help screen and the service-paused screen).

### Verification
- Android unit tests and build passed; installed on the Samsung; the new switch shows in Settings.
- iOS build and tests passed on CI (run 46106823458).
- Not yet verified on a device: the flashing and the chime (the owner's dose is at 8 PM and their data was not changed), and the crescent (the Help screen sends a real request, so it was not opened).

## 2026-11-28 - Control page: statistics, server address, medical partners

### Change
- `/forceupdate` redesigned as a dashboard. It has five sections: statistics, service, forced update, server address and medical partners. It uses no scripts.
- Statistics:
  - total users, plus new this week and this month;
  - devices active today, in the last 7 days and in the last 30 days;
  - a daily-active chart for 30 days, with a table view;
  - countries with flags, and the iPhone/Android split;
  - active medicines, doses taken, help requests and family links.
  - How it is collected: the country comes from Cloudflare (`request.cf.country`), stored per device with no IP. Activity goes in `device_days`, one row per device per day (migration `0007`).
- Server address:
  - The apps read `https://afiati.alshaye.ai/v1/app-config`, which is fixed in the apps, falling back to the current server. It now carries `api_url`.
  - The apps switch to the new address only after its `/health` answers.
  - The page also checks `/health` before saving.
  - Empty means the built-in address.
- Medical partners (ambulance, hospitals):
  - Each partner gets an API key and a webhook secret, shown once. The page can add, deactivate, rotate keys and delete (with confirmation).
  - Help requests go to active partners serving the elder's country, as signed webhooks (`help.created`, `help.location`, `help.resolved`). This only happens when the elder turned on `partner_consent`, which is off by default and not yet in the apps.
  - Partners answer with `POST /v1/partner/help/:id/status`. The elder and the family are notified.
  - Failed deliveries are retried by the cron.
  - Contract: `docs/partner-api.md`.
- Stopping the service now asks for a confirmation tick.
- Abuse limits (the server address is public by nature, so it is protected by limits, not by hiding it):
  - New accounts: 30 per network per hour (D1 counter keyed by a hash of the IP). It is generous because carriers share addresses.
  - Requests: 120 per device per minute (Workers rate-limiting binding `DEVICE_LIMIT`, in memory, no database writes). Excess gets 429 `rate_limited`.
  - Old rate-limit counters are pruned hourly by the cron.

### Verification
- Local worker: partners and control 47/47, cron retry 3/3, limits 6/6. Regression passed: control 23/23, undo, sync and family.
- Android build and unit tests passed. Installed on the Samsung, where the app reached the server.
- The iOS build runs on CI.
- Production: not deployed yet. This needs migration 0007 and a deploy.

## 2026-11-28 - Website, account deletion, wording for women

### Change
- Website at `afiati.alshaye.ai`, built by `site/build.mjs` (with `site/prepare_assets.py`) into `worker/public` and served by the Worker as static assets.
  - Pages, Arabic and English: home (focused on the family link), privacy, support, terms, and account deletion (`/delete-account/`, the URL for Google Play).
  - The site uses no JavaScript and no third-party requests, under a strict CSP.
  - Screenshots are real app screens from an Android emulator with demo data on a local server (`site/shots`), not user data.
- Account deletion, which Apple and Google require:
  - Settings > «Delete my account and data» (Android and iOS).
  - `DELETE /v1/me` removes the profile, devices, medicines, logs, help requests, notifications, invitations, family links in both directions, and device days. The app then wipes the phone and returns to the start.
- Wording when the elder or a relative is a woman:
  - «ابقي في مكانك واطمئني»
  - «ترى» / «أدويتها»
  - «التزامها» / «أخذت»
  - The family view shows «أُخذت 8:27» instead of «أحسنت» addressed to the relative.
  - The family overview now carries each person's gender.
- The help message is quoted with “” in English.
- Unknown non-API paths return 404 JSON.
- Debug builds can reach `10.0.2.2` over http (emulator testing only).

### Verification
- Local worker: account deletion 9/9, plus every earlier suite (partners, control, undo, sync, family, limits).
- On the Android emulator:
  - Deleting through the app removed the server account and the family link, wiped the phone and showed the welcome screen.
  - The corrected wording and the crescent were seen on screen.
- Android build passed, with the production URL in the APK.
- Site pages render on desktop and mobile widths.
- Not deployed yet. iOS builds on CI.

## 2026-11-28 - App Store screenshots and store listing

### Change
- `.github/workflows/ios-screenshots.yml` (manual) produces real iPhone screenshots:
  - It starts a local server on the Mac and creates demo families with `native/ios/Screenshots/seed.mjs`.
  - `AfiatiUITests` then walks the app on the largest iPhone simulator (1320x2868, 6.9-inch) in Arabic and English.
  - The demo sign-in (`DemoLaunch.swift`) and the local http server are Debug-only. Release builds are unchanged, apart from `NSAllowsLocalNetworking`.
- `store/render_frames.py` adds a caption above each screenshot. Output is in `store/screenshots/{ar,en}`, with the raw captures in `store/screenshots/raw`.
- `store/listing.md` holds the App Store and Google Play text, App Privacy and Data safety answers, and the review notes. `store/check_listing.py` checks the character limits.

### Verification
- The workflow run 46118430979 captured all 12 screens (no real data).
- Field limits: all within.

## 2026-11-28 - Google Play images and the signed Android bundle

### Change
- `store/render_frames.py` now also makes the Google Play set from the Android emulator screenshots (`python store/render_frames.py site/shots play`): 6 phone screenshots per language (1080x2100), the feature graphic (1024x500) and the 512 icon, in `store/screenshots/play`.
- Android upload key created (`native/android/afiati-upload.jks` with `keystore.properties`, both outside git) and the first signed bundle built: version 2.0, build 20, copied to `store/upload/` (outside git).
- Top bar on Android: the name pill now shrinks on narrow screens. Before, at a width of 320dp (small phones, or a large display size setting) the Settings button was pushed off the screen and could not be tapped.

### Verification
- The release build (minified with R8, signed) was installed on an emulator against production: sign-up, home, the family invite code and account deletion all worked, with no crash. The test account was deleted through the app.
- Bundle signature verified; it contains only the production addresses. Unit tests passed.
- iOS was checked for the same top bar problem: the name already truncates there, so no change.

## 2026-11-30 - App Store text and screenshots sent to App Store Connect

### Change
- `.github/workflows/app-store-listing.yml` (manual) runs `store/asc_upload.py` with the App Store Connect API key:
  - `inspect` prints what is there and changes nothing.
  - `upload` writes the subtitle, description, keywords, promotional text, links, copyright, categories and review notes from `store/listing.md`, and replaces the 6.9-inch iPhone screenshots from `store/screenshots/{ar,en}`.
  - It never submits for review, and leaves the build, price, age rating, App Privacy and an existing app name alone.

### Verification
- Run 46351880582 uploaded Arabic and English. Read back from App Store Connect: version 2.0 in "Prepare for Submission", 6 screenshots per language, descriptions and keywords present.
- The app name in App Store Connect is «عافيتي - أدويتي» (set by the owner); the English name was created as "Afiati".
- Left for the owner in App Store Connect: choose the build, App Privacy answers, age rating, price, review contact details, then submit.

## 2026-11-30 - App Store review status, Google Play upload sheet

- `store/asc_upload.py build <number>` selects a TestFlight build for the version being prepared (workflow input `mode: build`). `inspect` now shows the attached build.
- Read from App Store Connect: version 2.0 is in "Waiting for Review" with build 18 attached (submitted by the owner), so nothing was changed. The version shows the Arabic localization only.
- `store/google-play.md`: every Google Play Console field for release 2.0 (build 20), in the order of the console sections. The upload itself is manual, as there is no Play API key.

## 2026-11-30 - Google Play listing and first bundle uploaded

- `store/play_upload.py` (service account key at `native/android/play-key.json`, outside git): `inspect`, `listing`, `bundle <file>`.
- Uploaded and read back from Play Console: Arabic and English text, icon, feature graphic and 6 phone screenshots per language, contact email and website; bundle 20 as a draft release "2.0 (20)" on internal testing.
- Nothing was rolled out. Left for the owner: the App content forms (see `store/google-play.md`), countries, and starting the release.

## 2026-12-01 - iOS account deletion fixed (App Review asked for a recording)

### Change
- Account deletion did not work on iPhone (builds 18 and 22). Two faults:
  - The confirmation dialog was drawn under the Settings sheet, so tapping the row showed nothing. Dialogs are now also drawn above any open sheet (`SheetDialogHost` in `Components.swift`).
  - After the server deleted the account, the welcome screen did not appear (most likely the Settings sheet stayed above it). The sheet is now closed first, then the phone is wiped (`wipeAfterAccountDeletion`).
- UI test `testZDeleteAccount` covers the whole path, ending with a check that the server no longer knows the account. `ios-screenshots.yml` takes an `only` input to run one test.
- `store/play_upload.py production <code>` prepares a draft production release. Google answered "Precondition check failed": production is not open for this app yet.

### Verification
- Run 46738593728: the deletion test passed on the iPhone simulator; the final screenshot is the welcome screen.
- Build 24 uploaded to TestFlight (run 46741040886). Not yet tried on a real iPhone.
- App Review (guideline 2.1) asked for a screen recording and notes; the notes text was given to the owner.


## 2026-12-10 - Phone number and gender are optional (App Review 5.1.1(v))

### Change
- App Review rejected the build because sign-up required a phone number and gender. Only the name is required now, on iPhone and Android.
  - Onboarding and "My profile": both fields are labelled "(optional)". A phone number is checked only when one is typed. Tapping the chosen gender again clears it.
  - Without a phone number the family sees no Call button on a help request. Without a gender, messages use the masculine form, as before.
- Server: `phoneText` in `worker/src/http.ts` stores a missing or empty phone as `''` (register and `PUT /v1/me`). No migration.
- Privacy and account deletion pages (`site/build.mjs`), App Review notes, App Privacy and Data safety tables (`store/listing.md`, `store/google-play.md`) say phone and gender are optional.
- UI test `testZZSignUpNameOnly`: sign-up with a name only, then the profile must reach the server.

### Verification
- Local server: register with an empty phone and with no phone field, add then clear the phone, help request without a phone. A phone longer than 20 characters and an empty name are still refused.
- Run 48443977667: the name-only sign-up test passed on the iPhone simulator. iOS and Android builds passed (commit 63bb1fb).
- Worker deployed (version 8892783e). On production: a name-only account was registered, read back with an empty phone and no gender, then deleted.
- Build 26 uploaded to TestFlight (run 48445699939). Not yet tried on a real iPhone.
- Build 26 attached to version 2.0 (run 48449184480); text, screenshots and review notes uploaded again (run 48449282392). Read back: version 2.0 in "Prepare for Submission" with build 26. Resubmitting is left for the owner.

## 2026-12-11 - Afiati is on the App Store; website link and forced update

- Version 2.0 (build 26) was approved but not visible: no countries were chosen in App Store Connect. The owner set availability (175 countries; the 27 EU countries wait for the trader status declaration). `store/asc_upload.py inspect` now also shows release settings, countries and price.
- Website (Arabic and English): the home page links to the App Store (`APP_STORE_URL` in `site/build.mjs`); Google Play still says "coming soon". The pages' date is 10 December 2026.
- Forced update for iPhone: on, minimum build 26, link to the App Store, without server refusal (set directly in D1, `app_settings.control`). The default iPhone link in `worker/src/control.ts` is the App Store instead of TestFlight. Android is unchanged (off).
- Verified live: `/v1/app-config` returns `min_build` 26 with the App Store link; both home pages show the App Store button; the store page opens in SA, AE and US. Worker version e32f102d.
