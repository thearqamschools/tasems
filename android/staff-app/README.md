# TASEMS Staff — Android app (R25, project lead 3 Dec 2026)

A small Android app (WebView) that opens `https://tasems.thearqamschools.com/staff-app/` full screen: staff sign in
once and stay signed in; photos can be chosen for About me; phone numbers, other sites and PDFs open in the phone's
own apps; without internet a short page (English and Urdu) offers "Try again". Android 6 and later.

Build (Ubuntu): `apt-get install aapt apksigner android-sdk-platform-23 dalvik-exchange zipalign`, a JDK, Python with
Pillow, then `sh build_apk.sh <keystore> <password> [out.apk]`.

**The signing key** is not in this repository (the repository is public). The lead keeps `tasems-staff.keystore` and
its password: every later version must be signed with the same key, or phones refuse the update. For a new version,
raise `android:versionCode` (1 → 2 …) and `versionName` in AndroidManifest.xml.

Giving it to staff (lead, 17 Dec 2026): the signed .apk of each new version goes in `release/` (named
`TASEMS-Staff-<version>.apk`, the old one removed) and is committed; every installer carries it, and the sign-in
screen's **Download app (Android)** link gives the highest version by itself. The signing key is kept in the
project's files (not in this repository). A file in the school computer's `%LOCALAPPDATA%\TASEMS-data\media\staff-app\`
folder is used only when its version is higher —
the staff app's sign-in screen then shows **Download app (Android)** (R30) — or send the .apk on WhatsApp.

**Version 1.1 (R74, 15 Dec 2026):** substitute-lecture notifications. `NoticeJob` (the phone's JobScheduler, every 15
minutes, also after a restart) asks `/staff-app/notices/new/` with the app's sign-in cookie and shows each new notice
once; tapping it opens Today. No Firebase / Google account (the lead's choice). Android 13+ asks once to allow
notifications. versionCode 2 — sign with the same `tasems-staff.keystore` so phones update in place.

Also in 1.1 (R77, 15 Dec 2026): **Share picture (WhatsApp)** on a class test result. The page calls
`TASEMSApp.shareFile(...)` (`ShareBridge`); the file is fetched from TASEMS with the sign-in cookie into the app's
cache and handed to the share menu through the app's own read-only `SharedFiles` provider (one file at a time).
Version 1.0 still works: the link opens in the phone's browser with a signed link valid for 3 days.

**Version 1.2 (R80, 17 Dec 2026):** sharing a class test result or the day's attendance to WhatsApp. The page now
fetches the picture / PDF itself (same sign-in as the screen), checks it is really a JPEG or PDF, and passes its bytes
to `TASEMSApp.shareData`; the app checks the bytes again and shares it with the right type (picture or PDF). Before,
the app fetched the file again by itself and could get a web page, which WhatsApp sent as a document or refused
("The file you picked was not a document"). Signed with the permanent key (tasems-staff, made 17 Dec 2026).
