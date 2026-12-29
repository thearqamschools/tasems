# Changelog

## 0.98.0 — 2026-12-29 — Voucher for exactly the ticked months, tidier fee page, centred test marks (installer v82)
- **Make voucher for the ticked months** (Round 109): a voucher for exactly the months ticked (always the oldest; one
  month alone works too). It asks only those months, its print shows only them, paid months never; the earlier open
  voucher is replaced so nothing is asked twice (database change fees 0019). It shows above the table with Print and
  WhatsApp. **Receive** takes exactly the ticked months, in full, and makes their voucher first when needed.
- **Payments from a file**: a replaced voucher paid for more than is owed now is stopped.
- **Fee page**: newest month on top; computer code as big as the name, class under it, then Father, Father CNIC and
  Parent mobile; Thermal receipt next to Make voucher and ticked every time the page opens; steady buttons, less
  text, spacing checked on computer and phone.
- **Voucher ID per month** on the paid list and receipts (screen, slip, thermal): the month's own voucher.
- **Class test pictures**: long names whole (smaller letters for long names).
- **Staff app class test result** (Round 108): Marks, % and Grade centred in equal columns.

## 0.97.0 — 2026-12-29 — Full fee page per student, paid months locked, big class pictures, Saturday absent check (installer v81)
- **Fee page per student** (Round 106): Fee from the student search opens a full page (no pop-up): the student,
  brothers/sisters with what each owes and a Family fee voucher button; "Months to pay" in voucher columns with a tick
  per month (oldest first) and the pencil editing the month inside the row; total, Paid on, How paid, Make voucher and
  Receive on the same page; paid voucher history below, newest first, locked, with Reprint.
- **No part payment**: a voucher is received only for its whole amount (Receive, the fee page, the old payment page and
  payment files). A month part paid earlier shows "Part paid · X left" and is taken for what is left.
- **Paid months locked** (Round 105): no Edit on a paid month or paid voucher (Fee record, Vouchers list, family
  vouchers, and the server refuses it too). The Fee record shows one Voucher ID per month; a fee added with Edit goes
  on that month's voucher.
- **Big class pictures** (Round 104): attendance and class test pictures from the staff app never cut students off;
  from 36 students two columns side by side in one picture, names on one line. No new staff app needed.
- **Absent if no In on Saturday too** (Round 107): Saturday uses the Monday–Thursday first bell + the same minutes
  (30), only when Saturday is a working day for the branch's staff. Sunday never.

## 0.96.0 — 2026-12-28 — The whole fee on the Fee record, receipts straight to the thermal printer, late holidays (installer v80)
- **Fee record** (Round 103): a month table with a tick on each unpaid month (oldest first), the Voucher ID in its own
  column and "Paid · Cash · 28 Dec 2026" on paid months (with a Reprint button). "Add a month (advance fee)" adds the
  next months not billed yet. **Make voucher** for the ticked months, **Receive** opens Receive with them ticked, Print
  and WhatsApp at the top.
- **Edit one month** (pencil on the Fee record, Receive, Edit and family tables): every fee of that month in a box; the
  monthly fee is locked, 0 takes a fee off, a removed fine can be put back (Principal / Accountant only). Replaces
  "Add a fee". Vouchers' Payable follows.
- **Vouchers list** (Round 102): headings and Voucher ID, Computer code, Class, Due date, Payable centred; new
  "No. of Month(s)" column, "Month(s)" heading and a Fee record button.
- **Voucher bank lines**: "Bank Name:", "Account Title:", "Account #:".
- **WhatsApp picture** is made again after any Edit or payment (no more old voucher; F5 not needed).
- **Fee receipts print straight to the receipt printer** (Setup → Receipt printer, like event tickets): Receive,
  family payment and Reprint. Without a printer, or if it does not answer, the print window opens as before.
- **Holidays added late** (Round 101): adding or removing a holiday with "Staff off" works the past staff days out
  again, so Absent becomes Holiday (and back). Hand corrections and final payroll months stay. Holidays added before
  this version: remove and add them once again.

## 0.95.0 — 2026-12-23 — One Receive screen, simpler Generate vouchers (installer v79)
- **Receive** (Round 99): the voucher's own table — a row per unpaid month (monthly fee locked, other fees, late fine,
  month total), a Take tick per month (oldest first), × on a month's fine (Undo), + Add a fee and other fees changed
  right there; totals follow at once. One **Save payment** saves fine removals, fee changes and the payment together
  in one transaction, or nothing; if the amount changed meanwhile nothing is saved. Without the right to remove fines a
  lock shows instead of ×. A brother or sister who also owes is named, with "Take the family together".
- **Find** by Voucher ID, computer code, name, father's name or the parent's **mobile**; one match opens its table, several
  show what each owes with a Receive button.
- **Family fee**: the same table for each child, × on a fine, one Save for the family.
- **Edit pop-up** uses the same table.
- **Generate vouchers** (Round 100): opens on the next month not made yet (January made → February). Each extra fee has
  its amount beside it (filled from Setup; class-wise Setup amounts are used when left empty); the preview shows each
  fee's total before saving. Short names on vouchers and tables: SVW, AC, GE, Other (database change fees 0018).
- **Annual increment** is now a tick with the amount on Generate vouchers (preview, once a year, Undo and the history on
  the same page); the separate page and menu item are gone. If January is already made and the year is not decided,
  the tick raises the unpaid January fees too; "Apply only the increment" does it without making vouchers. If it was
  already applied in v78, it shows as done.

## 0.94.0 — 2026-12-23 — Annual increment, latest vouchers, Edit by month (installer v78)
- **Annual increment** (Round 98): Generate vouchers for January first asks how much to raise the monthly fee (or no
  increment), with a preview; once a year per branch. Fee 0 stays 0; siblings, discounts, agreed fees and new
  admissions go up too (a percentage discount is taken from the new fee). December arrears keep the old fee; unpaid
  January vouchers get the new fee, a January already paid stays as paid. Fees → Annual increment shows each year with
  Undo (until a January fee is paid). If January was made before this version, Vouchers says so and the increment is
  decided on that page. Database change fees 0017 (runs by itself).
- **Vouchers**: no month picker; each student's latest voucher, naming every month still owed. JazzCash list = all
  unpaid vouchers. Family vouchers open on the newest month.
- **Edit pop-up**: a block per unpaid month (fees, that month's fine with its own Remove fine, month total), total to
  pay; nothing saved until Save changes; the pop-up stays open and the list keeps its place. One Remove fine no longer
  takes off every fine. Receive and Defaulters say "Remove all fines".
- **Family vouchers**: father's CNIC on the list and the print; the Voucher ID stays the same when amounts change.
- **WhatsApp on a computer**: only the picture goes (no text); a big note says Ctrl+V then Enter; a failed copy shows
  in red. Phone text names every unpaid month and the amount payable now.
- Receive: the Royalty link is gone (Royalty opens from the Home page figure).

## 0.93.1 — 2026-12-23 — Fee fixes after v76 (installer v77)
- **Remove fine lowers the Payable**: a fine from an earlier month now comes off "Payable by Due Date" and "After Due
  Date" of the voucher and later vouchers; the fined voucher shows no surcharge; the family voucher follows. Fines
  already removed with v76 are put right by themselves (database change fees 0016, runs by itself).
- **Remove fine in one press**: no reason box; the audit log keeps who, when and how much.
- **Voucher header**: only the phones and the WhatsApp number; the plain mobile is left off, nothing under the barcode.
- **WhatsApp on a computer**: the parent's chat opens in WhatsApp Desktop and the picture is copied (Ctrl+V, Send);
  nothing is downloaded unless the browser will not copy. Attendance share also copies without saving.
- **Receive by months**: every unpaid month on its own line; tick how many to take now, always the oldest first.
- **Month calendar** goes to 2027 and later (the ‹ › buttons closed it before).

## 0.93.0 — 2026-12-23 — Rounds 95, 96 and 97: simpler school fee, filtered counts, staff app Today (installer v76)
- **Filtered counts** (R95): Students and Staff show "N students found" / "N staff found" just under the filter box, and
  the number follows every search and filter.
- **Receive** (R96): the fee home page is one Receive page (old Fees + Barcode). Scan or type the Voucher ID; the voucher
  shows on the same page with the months, the late fine and what to pay today; Cash or each bank is one button; Enter
  saves; "Print receipt on the thermal printer" prints an 80 mm slip. Generate vouchers, Discounts and Payments from a
  file are under "More".
- **Voucher lists** (R96): Vouchers, Family vouchers, Defaulters and Daily collection have their own columns (Computer
  code, Student name, Father name, Class …); search, Class, Section and Not paid / Paid filter as you type; Print,
  WhatsApp, Edit and Receive on each row; paid rows show how and when they were paid.
- **Edit and fines** (R96): Edit opens in a pop-up; the monthly fee cannot be changed; a late fine is never typed and can
  only be removed, with a reason, by the Accountant or the Principal (the Principal from Defaulters). Database change:
  fees 0015 (runs by itself).
- **Fee record** (R96): a student's fees month by month with how each month was paid, in a pop-up from the lists and
  from the new "Fee" button in Students.
- **Family vouchers** (R96): made by themselves with the monthly vouchers; no CNIC; every unpaid month by name.
- **WhatsApp** (R96): the voucher goes as a JPG picture (phone: share menu; computer: copied, saved, WhatsApp Web opens).
- **Printed voucher** (R96): one A4, no back side; address without the school name or "Pakistan"; phones on one line;
  one bank box without "Received by"; "Computer code" instead of "Adm. No.".
- **Staff app Today** (R97): the Class tests / Notes strip is gone from Today; it stays on the Classes tab.

## 0.92.0 — 2026-12-22 — Rounds 90 (more), 92, 93 and 94: dashboard, hiring simpler, staff attendance (installer v75)
- **Attendance and class test sharing** (R90-4 to R90-6): the "Share absent & leave" message has no Total / Present /
  Absent / Leave lines; "Send a link instead" is gone from attendance and class test results (only the picture or
  PDF is sent; the old app 1.0 is asked to get the new staff app).
- **Dashboard** (R92): "Students today" card (total, present, absent, on leave, not marked yet, registers) for the
  branch and the network; Present / Absent in the network table; "Classes today" as small tiles at the end.
- **Hiring simpler** (R93): mobile numbers open WhatsApp; a repeat online CV goes back to New; 5 hiring tabs + More;
  Add a CV and Import CVs in one tab; CV bank search row with Can teach and Level; a cleaner CV pop-up with one
  scroll; vacancy cards and steps; Matching CVs show Relevant first, "Level not filled" and Earlier interview; new
  subjects Pre-school and Helping teacher (migration hiring 0009); soft page transitions.
- **Staff attendance day page** (R94): colours by status, the figure boxes filter the table, a slim filter row,
  "Get attendance now" at the top right, an Hours column.

## 0.91.0 — 2026-12-22 — Rounds 89, 90 and 91: CV lists fit the screen; attendance sharing; Payroll in the staff app (installer v74)
- **CV bank and Matching CVs fit the screen** (R89-1 to R89-4): the "CV" button next to the name, mobile on one line,
  "Can teach · Level" in one column, long Qualification and Address cut to two lines (full text on hover); no
  sideways scrolling on a laptop.
- **Can teach and Level from the CV** (R89-5): on the CV's page and in the CV pop-up, "Add / Change Can teach /
  Level" — tick and Save; the message names the open vacancies the CV now matches, and it can be shortlisted there.
- **PDF CVs fit their box** (R89-6): no sideways scrollbar under the PDF.
- **Attendance picture** (R90-1): long names on one line (smaller type for long ones); "Total · Present · Absent ·
  Leave" at the top and the totals row at the end always shows.
- **Two share buttons after saving attendance** (R90-3): **Share absent & leave** (a WhatsApp message: class, date,
  totals and only the absent and leave students) and **Share attendance** (the picture). No PDF button there.
- **The picture, not a link** (R90-2): in a phone browser the phone's share menu gets the picture; on a computer the
  picture is copied and saved, and "Open WhatsApp" opens WhatsApp to paste it. Staff app 1.1 / 1.2 as before; the
  old app 1.0 says to download the new app.
- **Payroll in the staff app** (R91): Me → **Payroll** (monthly salary, each finalised month with net, absences and
  "Paid 16 Dec" / "Pay on 16 Jan"), a payslip page per month, and notices "salary final" on Finalise and "salary paid"
  when the payment is recorded, with a Details button on Today. Database change: hr 0023 (runs by itself).

## 0.90.0 — 2026-12-21 — Rounds 87 and 88: online application form short; CVs seen in a pop-up (installer v73)
- **No post or campus at the top** (R87-1): the form starts with Personal information; online CVs come in as
  **Teacher** (the office can change the post on the CV).
- **Personal information** (R87-2): Name, Father's name, CNIC, Date of birth, Gender, Phone 1, Phone 2, Email,
  Marital status, Current address. Spouse's name, father's / spouse's phone and children are no longer asked.
- **Qualification, Skills & Certifications** (R87-3): one box per qualification — Level (Matric, Intermediate,
  Bachelor / BS, Master / MS, M.Phil / PhD, Other), Institution, Subjects, CGPA / Grade / Marks, Completion year;
  "+ Add another qualification" adds more. The highest one becomes the candidate's qualification. Skills &
  Certifications is one open box below.
- **Professional experience** (R87-4): "+ Add experience" opens a box (Institution, Position, Years, Subjects taught),
  "+ Add more experience" adds more, each with Remove.
- **Teaching preference** (R87-5): same-size buttons in an even grid. **Other questions and the essay** are taken out
  (R87-6). **Attach your CV** is required (PDF or photos, up to 5 files, 8 MB each), saved with the CV (R87-7).
- Mobile friendly: one column on a phone, larger boxes and buttons. Answers already saved from the old form still show.
- **CV in a pop-up** (R88-1 to R88-4): Vacancy → Matching CVs and the CV bank have a "CV" button on each row; the CV
  opens on the same page with the main details and Relevant / Keep for later / Not relevant (and Shortlist for the
  vacancy) — one press saves and closes. The whole row of Matching CVs opens the CV's page.
- **A CV's own page** (R88-5): the CV on half the page, the details and one-press Relevant / Later / Not relevant on
  the other half. **Change details**: the Notes box full width and taller (R88-6).

## 0.89.0 — 2026-12-19 — Round 84: hiring simpler, CVs imported again safely (installer v72)
- **Import safe to repeat** (R84-2): a CV already in TASEMS (same person by mobile or CNIC, or the same name and date
  when neither is given; a CV of that date or later already there) is shown as "Already in TASEMS (CV No. …)" and is
  not added again. A file where every CV is already there says so. **Came By for the whole file** (R84-4).
- **Hiring home** (R84-5): new CVs not checked, open vacancies, today's interviews and demos, selected waiting to join.
- **CV bank** (R84-6/3/10): tabs New · Relevant · Keep for later · In process · Hired · All with counts; search on top,
  other filters under "More filters"; tick CVs and shortlist them for a vacancy; **Download CVs (ZIP)** of the list
  (files named "CV-0001 - Name - Post", plus the Excel); the Excel has a CNIC column.
- **Check new CVs one by one** (R84-7): the CV and its details on one screen; Relevant / Keep for later / Not relevant
  in one press (keys 1, 2, 3), then the next new CV opens; Skip.
- **Vacancy board** (R84-8/9): "Spoke" (with the interview time: call and step in one save) and "Did not pick up" on
  the card; **WhatsApp invite** with the date, time and what to bring, also on the candidate's step page.

## 0.88.0 — 2026-12-18 — Rounds 82 and 83 (installer v71)
- **Pictures readable on a phone** (R82-1/R82-3): the class test result and the day's attendance pictures (JPG) are a
  narrow phone page with larger rows and type, so they read on WhatsApp without zooming. The class test picture has no
  Grade column, no totals lines and no foot line; the attendance picture shows the class teacher under the class name,
  without the Present today / Students row or the colour key line. The PDFs keep the A4 page.
- **Buttons** (R82-2/R82-4): "Share picture" (no "(WhatsApp)"); "Share today's attendance" is a green button with the
  share icon. Staff page More menu: "Left" (R82-5).
- **Timetable → Clashes** (R83): figures on top (clashes, left to fix, fixed today), All / By teacher / By day; one card
  per clash with the same clash on several days in one card; choose which lecture stays and give the other to a
  teacher free then (teachers of that subject first), on the ticked days; two sections of the same class with the same
  subject can be made one combined lecture; the last fix can be undone. No new staff app (no app code changed).

## 0.87.0 — 2026-12-17 — Rounds 38, 49, 80, 81; staff app 1.2 (installer v70)
- **Staff app 1.2 — WhatsApp share fixed** (R80, lead's video 17 Dec 2026): "Share picture (WhatsApp)" went as a
  document and PDF gave "The file you picked was not a document". The app fetched the file again by itself and could
  be given a web page instead of the picture / PDF. Now the page fetches the file with the same sign-in, checks it is a
  real picture or PDF, and the app shares exactly those bytes with the right type. If the file cannot be made, a
  message says so and "Send a link instead" still works. Install 1.2 over 1.1 (same key).
- **Class tests and Notes** (R81): one slim strip on Today and My classes, half the height, one line each with a small
  blue / red icon and an arrow; "Student notes" is now "Notes".
- Rounds 38 and 49 (below, 0.86.0) and the signed staff app in the installer (below) are in this installer.

## Staff app in the installer (17 Dec 2026)
- **Staff app download link updates by itself** (lead, 17 Dec 2026): the installer now carries the signed staff app
  (android/staff-app/release/TASEMS-Staff-1.1.apk, new permanent signing key); the sign-in screen's
  **Download app (Android)** link gives the highest version. Phones with app 1.0 or a test app: uninstall once.

## 0.86.0 — 2026-12-17 — Rounds 38 and 49: staff attendance filters, Remove column, My salary (in installer v70)
- **Staff attendance filters** (R38-1/2): Staff → Staff attendance (the day) and Monthly sheet have filters for
  designation, staff type, campus (when there is more than one), the day's status (day page only, including "Nothing
  recorded") and a name / EMP.code search. Excel, PDF and Print give only the staff shown, with the filters written
  under the title (e.g. "Designation: Teacher"). The day's figures count only the staff shown.
- **Get attendance now** (R38-3) on Staff → Staff attendance for those who may use the machines: reads every machine
  in use and shows the new punches on the same page.
- **Exams → Edit: Remove column** (R38-4): the tick to remove a paper that has marks is now its own last column,
  "Remove", with "with its marks (N)" under it; rows without marks leave it empty.
- **Staff app: My salary** (R49): About me → "My salary: month by month" and the ⋮ menu. One line per finalised
  month, newest first: net salary, and what was received (amount, date, Cash / Bank transfer / Online) or "Not paid
  yet". Only the person's own months; cancelled months are not shown; no cuts line by line (lead, 8 Dec 2026).
- Round 39 closed (its work was done in Rounds 41–68).

## 0.85.0 — 2026-12-15 — Round 79: staff app My week, class tests and notes screens, attendance share, Share fix (installer v69)
- **Share fixed (staff app 1.1)**: "Share picture (WhatsApp)" and "PDF" on a class test result showed a file in
  WhatsApp but nothing was sent. The app fetched the sheet from /exams/…, which an app sign-in may not open, so it got
  the Today page instead of the picture. The sheet now comes from the app's own address (/staff-app/tests/<id>/sheet).
  The app also gives WhatsApp a lasting read permission for the shared file (new test APK). "Send a link instead"
  under the buttons opens WhatsApp with a link to the picture (works in any app version, 3 days, no sign-in).
- **My week** (R79-1/2/3) = the next 7 school days from today with dates on the day buttons; each day as on Today:
  lectures, **free time**, breaks, and **substitute lectures given in advance** (a dot on that day's button). Minutes
  in brackets under every time, e.g. "(40 min)". Holidays show as "Holiday: …".
- **Today**: assembly and breaks are one thin line ("☕ Break · 10:00–10:20 · 20 min"); free time shows just "Free time".
- **My classes** (R79-4): Class tests and Student notes as small boxes (icon + title); under each class two real
  buttons, "Add note" and "New test".
- **Add note** (R79-5): student list with the computer code in its own column first, then the name, and a small
  "N complaints · 30 days" / "good work" mark; Type as two cards, Level as one Normal / Serious bar.
- **Enter marks** (R79-5): rows code · name · marks · A (absent), lined up. Recent tests: one line each with a date box.
- **New class test** (R79-6): no long dropdown — tap the class card, then the subject; from "New test" on a class it
  is already chosen (only one class: chosen automatically). Quick total marks (10, 20, 25, 50) and Today / Yesterday.
- **Attendance share** (R79-7): after Save, a page with the day's counts, the absent / on leave list and **Share picture
  (WhatsApp)** / **PDF** of an A4 "ATTENDANCE" sheet in the test result's design. Also from the register once saved.
- Setup → Class subjects: the leftover-subject notice is now one short line (R78 follow-up).

## 0.84.3 — 2026-12-15 — Class test result: Share and PDF buttons fixed (installer v68)
- Staff app → class test result: on the older staff app (1.0, no share bridge) "Share picture (WhatsApp)" now opens
  WhatsApp with the result text and a link to the A4 result picture (works for 3 days without signing in), instead
  of quietly downloading the file in Chrome. The two buttons no longer run off the right edge of the screen.
- Staff app 1.1 (Android): the share bridge now fetches the picture with the app's own browser identity, so
  Cloudflare does not turn it away. Needs the new APK.

## 0.84.2 — 2026-12-15 — Round 78: a subject taken off a class goes from everywhere (installer v67)
- **Setup → Class subjects**: unticking a subject and saving now also takes it off that class's **subject teachers**
  (Academics → Timetable → Subject teachers, with its "lectures a week"), its **timetable lectures** and its **date
  sheet papers** in this session's exams. A message says what was removed.
- A paper that already has **marks** is kept (they are results); the message says so. Remove it with its marks from
  Exams & Results → Papers → "Remove with its marks". Last sessions' timetables and exams, and class tests, are not
  touched.
- Subjects unticked before this version (e.g. Reading and Speaking in Play Group, Nursery, Prep) show on the class's
  Setup page under **"Not in this class's list, but still used"** with a **Take off** button.

## 0.84.1 — 2026-12-15 — Class tests and student notes easier to find (installer v66)
- Staff app **Today** screen now has **Class tests** and **Student notes** buttons at the top (before, they were
  only on the My classes tab).
- **Network admin** and **Head office admin** can now see Academics → Class tests and Students → Student notes
  (view only), as the Regional Director already could. Before, these logins saw no menu item for them.

## 0.84.0 — 2026-12-15 — Rounds 76–77: class tests, student notes, Who is free, save with a clash, computer codes (installer v65)
- **Class tests (R77-1)**, separate from the four exams. Staff app → My classes → **Class tests**: choose class and
  subject (only your own; a Director / Principal / Vice Principal / Coordinator can choose any class), chapter / topic,
  total marks and the test date (today, or days later with the day the test was given). Marks in computer-code order;
  students absent or on leave in that day's attendance start as **Absent** (can be changed); marks above the total
  are refused; "Save, finish later" or **Make result**. Marks can be changed any time by the teacher or a manager.
  The result: students, appeared, average, highest, passed, each student's marks, % and grade (the school's grading
  bands; below the pass mark in red, highest ★). **Share picture (WhatsApp)** sends the **A4 portrait result sheet**
  (the date sheet's design: logo, TEST RESULT tab, class · subject · date, chapter, teacher, total marks, every
  student, totals at the bottom) as JPG; also PDF. Office: **Academics → Class tests** (filters by class, subject,
  teacher, dates; New class test; marks and result; PDF / JPG).
- **Student progress**: the student page has a **Progress** tab — exam results, **class tests by subject** (tests,
  last 6 as small bars, average, last test; open a subject for every test) and the **student notes** timeline. The
  printed progress report adds a "Class tests" table (one line per subject). Notes are not printed.
- **Student notes (R77-2)**. Staff app → My classes → **Student notes** (or "Add note" on a class): choose the
  student (search by name or code), **Complaint** or **Good work**, category (Homework not done, Discipline, Late,
  Uniform, Disrespect, Fight, Other), level (Normal / Serious), the note, "Tell the Principal now". It shows if the
  student already has complaints in the last 30 days. A serious complaint, or one marked "Tell the Principal now",
  reaches the Principal's staff app as a notice. Office: **Students → Student notes** for the Director, Principal,
  Vice Principal, Coordinator and Admin (counts, filters, new ones on top, **Write action**, "3 or more complaints in
  30 days", by category this month). A class teacher sees her own class's notes in the staff app.
- **Who is free? (R76-1)**: counts on top ("23 free · 58 busy"), free teachers as green name chips (each opens the
  teacher's timetable), busy teachers in cards by class (section · teacher · subject), and a search box.
- **Save with a clash (R76-2)**: when a teacher is already in another class at that time, the editor now offers
  **Save anyway (show as a clash)** — both lectures stay and the clash shows under Timetable → Clashes until it is
  fixed — next to "Save and empty those boxes in the other classes".
- **Computer code before student names (R76-3)** on Absent students, the office register (Take attendance),
  exam marks / ratings / remarks / section results, fee vouchers, receive, quick receive, collections, concessions,
  family vouchers, the Hifz record, notices (choosing students) and admissions (brothers and sisters).
- **Staff app 1.1** (not released yet) also hands the result picture straight to WhatsApp / the share menu. Version
  1.0 still works: the picture opens in the phone's browser by a signed link (valid 3 days) and can be shared there.

## 0.83.0 — 2026-12-15 — Rounds 74–75: free periods and substitutes; computer code on the register (installer v64, staff app 1.1)
- **Timetable → Substitutes** (Principal, Vice Principal / Coordinator and Director): for any school day (today by
  default, ‹ › for other days) the teachers **away** — approved leave, Absent in Staff attendance, or marked away here
  ("+ Mark a teacher away": Sick, Leave, Official duty, Other; the whole day or from–to) — with "2 of 5 lectures
  covered". For each of their lectures (a combined lecture once) the teachers **free at that time** (not away, no
  lecture and no other substitute then), best first with ★: teaches that class, then that subject, then the fewest
  lectures today and substitutes this week. **Assign** in one tap, **Assign all suggestions**, Change; "someone else"
  lists the other free teachers and the busy ones (with where they are); or a **note** (e.g. combined, self-study).
  Assigned lectures show "Not seen yet" / "Seen 7:52". **Print substitute sheet** (A4), **Send list on WhatsApp**,
  and **This month by teacher** (substitute lectures taken, own lectures given to others, not covered).
- **Absent if no In** (lead): staff on the attendance machine with no In by the school's first bell + **30 minutes**
  are marked Absent for the day (bell 8:30 → 9:00); an In that comes later turns it into Late. Teachers follow their
  own bell times, other staff the earliest bell of their campus; leave, holidays and off days are never marked; staff
  with no machine ID are not marked this way. The minutes are set on Setup → Staff duty times (empty = off). The
  Windows copy checks every 5 minutes; the Substitutes page also checks when opened.
- **Free periods**: a teacher's timetable shows each free period as a green "Free" box and "· 16 free periods" at the
  top, and lists this week's substitute lectures. (Printed timetables are unchanged.)
- **Staff app → Today**: "My lectures today" is now the whole day — lectures, Assembly / Break rows, **Free time** with
  its from–to and minutes, and the **substitute lecture highlighted in orange** ("for Ayesha Noor"); counts on top
  (lectures · substitute · free time). A banner "Substitute lecture today …" with **OK, seen** (the Principal's page
  then shows Seen). A teacher who is away sees her lecture greyed with "taken by …".
- **Staff app for Android 1.1**: checks every 15 minutes in the background (the phone's own scheduler; no Firebase or
  Google account) and shows a **phone notification** for a new substitute lecture, or one taken back, in English or
  Urdu as the person chose. Android 13+ asks once to allow notifications. Needs the new app installed once.
- **R75 — Staff app → Mark attendance**: each student's **computer code** before the name, with a heading row
  "Comp. code · Name · Attendance".

## 0.82.1 — 2026-12-14 — Round 73 fix: timetable print and PDF open on Windows (installer v63)
- **Cause:** the "Printed on …" date was written with a format ("%-d") that works on Linux but that Windows does not
  accept, so Print and Download PDF of a timetable showed "Something went wrong" on the school computer. The date
  is now written in a way that works on both. A test now checks that no date format of this kind is used anywhere.

## 0.82.0 — 2026-12-12 — Round 73: timetable redesign — printed page, Print & download, on-screen timetable (installer v62)
- **Printed class timetable** (as the lead's approved mockup): one class on one A4 landscape page, never a second
  page. Logo with THE ARQAM SCHOOLS and the campus line on its centre line; "Class Four-Rose" large on the right with
  "Class timetable · Session"; one info line (Class Teacher, Monday–Thursday and Friday times, lectures a day / a
  week). Days across, lectures down with each lecture's time and minutes once. Assembly, Break and Dispersal as cream
  strips, split where a day's time differs (Friday's Break in Friday's column); Friday's Dispersal right under its
  last lecture; Friday's own times in small red in its boxes; faint boxes after the last lecture. Minutes in
  brackets after every time. Only "Printed on …" at the foot. Rows grow to fill the page; type shrinks only for a
  long day. Printed in English (like the date sheet).
- **Teacher timetable and grand timetable** in the same look; teacher pages list the class-section and subject.
- **Print & download** is its own tab on Timetable: choose Class timetables / Teacher timetables / Grand timetable,
  then All / One class / Pick sections (chips) or All / Pick teachers (chips with a search box) or By section / By
  teacher; a line says how many A4 pages will come out; Print, Download PDF, Download Excel. Before, every click in
  the old panel opened a new tab by itself; that is fixed.
- **Tick in the lists**: on the Classes and Teachers tabs a tick box on each row; a bar "2 selected — Print · PDF ·
  Excel" appears at the bottom.
- **Class timetable on screen** uses the same layout as the paper (Change timetable and the phone view stay as they
  were). Excel follows the printed layout.

## 0.81.1 — 2026-12-12 — Round 72: Staff → Detail changes opens again (installer v61)
- **Cause found** from the school's errors.log: a detail change that the staff member **withdrew** has nobody in
  "decided by", and the Recent list on Staff → Detail changes crashed on it ("Failed lookup for key [username] in
  None"). It now shows "—" there.
- The same kind of name ("by whom") on 25 other pages (leaves, concessions, payroll, events, receipts, users,
  admissions, students …) now uses one safe display, so an empty name can no longer break a page.

## 0.81.0 — 2026-12-12 — Rounds 70–72: class-teacher warning, no teacher for now, combined lectures, timetable print / PDF / Excel, error log (installer v60)
- **Class-teacher warning** (R70-A): Setup → Sections counts only sections where nobody is chosen as class teacher,
  with a "Show them" link. Class teachers who have no TASEMS login yet get their own note, a filter, and a small
  "no login" mark in the table.
- **— No teacher for now —** (R70-B): a choice in each box of Change timetable. The lecture shows only the subject
  (grey "teacher later" in the editor); no clash, not counted in any load. Lectures with no subject teacher also show
  only the subject on the timetable, print and phone; the red mark stays only in Change timetable.
- **Combined lectures** (R70-C): "Combined with:" in a box's ⋯ menu ticks other sections of the same class. The same
  subject and teacher go in every ticked section at that time; changing or emptying it changes all of them (asked
  first). Not a clash, counted once in the teacher's load; shown as "Combined: Three-Daisy + Three-Rose".
- **Timetable print / PDF / Excel** (R71): Timetable → "Print / download" — whole school, one class, some sections,
  all teachers, one teacher, grand timetable by section, grand timetable by teacher. One section or teacher on each
  A4 landscape page (text gets smaller by itself so it never spills); Excel has one sheet per page, set to A4
  landscape. Class and teacher timetables have Print and PDF buttons.
- **Errors** (R72): server errors are written to TASEMS-data\logs\errors.log (kept 30 days), and a plain TASEMS
  error page replaces the bare "Server Error (500)". The cause on Staff → Detail changes still needs the error line.

## 0.80.0 — 2026-12-12 — Rounds 68–69: bell row types; Friday on its own (installer v59)
- **Bell times — Type instead of Name** (R68): each row is chosen from Assembly, Assembly Manual, Circle Time,
  Period, Break or Dispersal. Only Periods are numbered 1, 2, 3 …; the others show an icon (🏫 📖 ⭕ ☕ 🎒). The
  Lecture / Break switch is gone. "+ Add" puts a new period before Dispersal; a check warns if a row comes after it.
  Rows saved before keep their type by name; any other name moves into the Note. Excel: one "Type" column in place of
  "Name" and "Break" (old files still read). Timetables show the type's icon and name on each band.
- **Timetable — Friday on its own** (R69): on a class's timetable (not Change timetable) Friday has its own table
  beside Monday–Thursday, with its own times and bands and Dispersal right under its last lecture; no empty rows.
  Phone unchanged; print keeps both on one page.

## 0.79.1 — 2026-12-12 — Rounds 66–67: no filling by moving the mouse; minutes beside the times (installer v58)
- Timetable editor: a subject is put in a box only by a click, or by dragging with the mouse button held down. Before,
  after some clicks, just moving the mouse filled every box it passed (R66).
- Bell times: the minutes sit right after the end time on the same line (R67).
- Timetable (view, Change timetable, phone): minutes after every time, e.g. Assembly 8:30–8:40 (10 min) (R67).
- Timetable: "Period" heading bold like the day names; all one size, a point smaller (R67).

## 0.79.0 — 2026-12-11 — Rounds 61–65: timetable fixes, no Saturday, minutes, Save and empty (installer v57)
- **No Saturday** (R62): Saturday is off — no Saturday tab on Bell times, no Saturday column on class, teacher and
  parent timetables (phone too), no Saturday in the Excel format (a Saturday row is refused). Monday–Thursday bell
  times no longer ring on Saturday. Saturday rows entered before are kept but not shown or used.
- **Minutes on bell times** (R63): each row shows its length after the end time (e.g. Assembly 8:30–8:40 → 10 min),
  worked out while the times are typed, on every day tab and on the phone.
- **Save and empty** (R65): when a save is refused because a teacher is already in another class at that time, a
  button "Save and empty those boxes in the other classes" asks first, then saves here and empties only those boxes
  there (named in a message, recorded in the audit trail). A teacher twice in this same class is never emptied.
- **Merge duplicate subjects is easy to find** (R61): Advanced setup → Subjects says which subjects are entered twice
  with a link to the merge; a refused delete there points to the merge; a "Merge duplicate subjects" card on Setup
  while duplicates exist.
- Timetable editor: the row under the mouse no longer turns white; placed subjects keep their colour (R64).
- Timetable: day names centred and bold; the "Not saved" clash lines give the lecture number the grid shows (not
  counting Assembly); in Urdu the "⋯" button no longer covers the time (R65).

## 0.78.0 — 2026-12-11 — Round 60: bell times and timetables, easier (installer v56)
- **Bell times**: sets in class order (Play Group & Nursery, Prep, Class 1–2, Classes 3–5, Girls 6–10, Boys 6–10)
  with the classes each covers; one day at a time in tabs — **Every day · Monday–Thursday · Friday · Saturday**.
  Every-day rows show greyed on each day, so Assembly is written once. No **Days** or **No.** to type: numbers
  follow the start time. Lecture / Break switch, "+ Add next period" fills the start time, a coloured strip of the
  day, set details folded, copy a day into an empty day.
- **Saturday**: follows Monday–Thursday until it is given its own times (e.g. Class 10); the Saturday column then
  shows on that class's timetable.
- **Checks** beside the bells: overlaps, gaps, lectures per day, and rows written the same on every day with
  **Move to Every day** (lectures on timetables move with it).
- **Excel**: download all sets (one sheet each, "New set" and "How to fill"), fill, upload; a preview shows each
  change and each mistake by sheet and row; nothing is saved until **Save changes**. Timetables keep their subjects
  and teachers. **Load school bell times** is removed.
- **Timetable home** in three steps (Bell times → Subject teachers → Timetables) with progress and a Continue link;
  each class shows its bell set, class teacher, subject teachers, lectures filled and status; tabs **Classes ·
  Teachers · Clashes**.
- **Teachers** tab: classes and lectures a week per teacher (optional limit, set by the school), clashes, and
  **Who is free?** for a substitute (day + lecture time).
- **Subject teachers**: optional **Lectures a week** per subject, with placed / wanted.
- **Timetable editor**: a colour per subject — pick it, click or drag across boxes; Eraser; "⋯" gives one lecture
  another teacher; a teacher clash with another class shows before saving; Copy Monday to Tuesday–Thursday, Copy
  Thursday to Friday, Clear a day; Save at the top (nothing covers the grid).
- **Phones**: class timetables and My timetable one day at a time, today first.

## 0.77.0 — 2026-12-11 — Round 59: remind class teachers on WhatsApp (installer v55)
- **Attendance → Remind class teachers** (on Today's attendance while registers are missing, and on Absent students
  before any register): one line per class teacher with all their classes not taken; **WhatsApp** opens WhatsApp with
  the reminder already written (English or Urdu, as the office is using TASEMS) — press Send. TASEMS sends nothing
  itself; no paid service.
- Teachers with no mobile and classes with no class teacher are listed, with a link to set them.

## 0.76.0 — 2026-12-11 — Round 58: the office system, easier (installer v54)
- **Menu** by daily work: Today · Students · Admissions · Attendance · Academics · School Fee · Finance · Events ·
  Staff · Hiring · Settings; each part's pages as **tabs** under the title; rare actions under **More ▾**.
- New **Waiting for me** page (Today group, with a count): leave, detail changes, education / experience, documents,
  resignations and probation reviews in one place; leave and detail changes decided right there.
- **Filters** apply as you pick, with chips (× and Clear all); on a phone they fold under "Filters (n)".
- **Phone**: dashboard figures two in a row, quick actions as tiles, students as cards.
- **Wide tables** keep the header and name column in view; Monthly sheet shows code and designation under the name.
- **Profiles**: two main buttons, Print ▾ and More ▾; sections as real tabs (student and staff).
- **Diary**: one subject open at a time, "2 of 8 subjects written" next to Publish.
- **Forms**: file boxes as tiles, Save stays in view on long forms, a warning before leaving unsaved changes.
- Absent students says "Registers not taken yet" with Take registers; Notices and Holiday calendar show their next
  step when empty.
- One look: short branch name in the top bar, back bar, small buttons and status chips, WhatsApp links on parent
  and staff mobiles, success messages fade away.

## 0.75.0 — 2026-12-11 — Round 57: staff app, every screen easier (installer v53)
- New **Me** tab with a red number of what is still to do in the staff member's file.
- **Today**: greeting, In / Out / Status always shown, the class as one line with Mark attendance, a "Your file" card;
  the bonus card only when the bonus is given for the designation.
- **Attendance**: coloured totals and a month calendar — tap a day for In / Out.
- **Leave**: tiles for leave taken; request cards with weekday dates; Apply with type buttons and a live working-day
  count.
- **Classes**: day buttons for the week (today open); **register** with short P / A / Lv / Lt buttons and live counts.
- **Uploads**: "Take a photo" / "Choose a file" everywhere; My documents in one card; education level as buttons and
  extra fields under "More details".
- **About me**: details grouped with Missing / Change / Add per line (one detail at a time); photo camera button;
  terms with section chips and a reading bar.
- **Sign-in**: English | اردو switch, Show password, WhatsApp help.
- Fixed: the upload sheet now opens on the About me page.

## 0.74.1 — 2026-12-10 — Round 48 and Urdu fixes (installer v52)
- Staff app in Urdu: lecture times read **09:00–09:35** (not reversed) on Today and My classes.
- Change password in Urdu: "پرانا پاس ورڈ", "نیا پاس ورڈ", "نیا پاس ورڈ دوبارہ".
- About me in Urdu: the Open button on "Accept the terms" says "کھولیں".
- Urdu titles of the Education / Certificates / Experience pages kept.

## 0.74.0 — 2026-12-10 — Rounds 47, 54, 55, 56 (installer v51)
**Office**
- **Setup → Class subjects → Merge duplicate subjects** (Round 47, head office): subjects entered twice with the same
  name become one. The copy with the school's number code is chosen; classes, subject teachers, timetable, exam papers
  with marks, ratings and diary entries move onto it. If both copies of a paper have marks (or a student has two
  different ratings), TASEMS says so and does not merge that subject.
- New installs no longer add the starter subjects again when subjects already exist; a subject added on Class subjects
  with a name that exists is reused, and a new one gets the next number code.
- **Academics → Timetable** (Round 54): the class teacher is shown as **(Emp. code) Name**.

**Staff app**
- Terms and conditions: the developer's note above "Duties and appointment" no longer shows (also on the print).
- My documents: CNIC front and back, and **Other documents** with a name the staff member writes (e.g. Domicile).
  Father's / spouse's CNIC removed from the app.
- **Items with me** hidden from the app (stays in the office).
- **About me redesigned** (Round 56): "Your file is X of Y complete", a **Still to do** list with an Upload button on
  each line, **Waiting for the office**, and **My file**. Education / Certificates / Experience show each entry as a
  card with its document or "+ Add …" under it. Upload: take a photo or choose a file, in one sheet.
- Urdu: titles of the Education / Certificates / Experience pages now in Urdu.

## 0.73.1 — 2026-12-08 — fix (installer v50)
- Staff app: asking to **remove** an education / certificate / experience entry, and the office's **Staff detail
  changes** page, could give an error after the office had opened a staff member's edit form. Fixed.

## 0.73.0 — 2026-12-08 — Round 50: employee code made by TASEMS (installer v49)
- **Setup → Branches → Staff code letters** (e.g. SMB), set by head office.
- **Add staff member** (and staff from a hired CV) comes with the **next employee code** filled in: one running
  number for the whole network with the branch's letters in front (SMB-1001, then GLB-1002 in another branch). It can
  be changed to keep an old code; left empty, TASEMS gives the next one.
- A code is now refused if **any branch** already uses it (before: only the same branch).
- **Staff Excel import:** Employee Code may be left empty — TASEMS gives the next codes; a code used in any branch is
  shown as a problem.
- Existing staff keep their codes.

## 0.72.0 — 2026-12-08 — Rounds 51–53: hiring and joining; staff app records by request; Item Issuance Form (installer v48)
**Office (Round 53)**
- Staff page → Items issued → **Item Issuance Form** (PDF, 1 page): teacher's details, class / section, items already
  given (with the staff app confirmation date), the usual items not given yet, blank rows, class decoration, notes,
  acknowledgement and signatures.
- Paper set: the **Demo and Interview Evaluation is now page 4 of the Teacher Application Form** (one document).

**Staff app (Round 52)**
- **Education, Certificates and Experience change only by request.** Add, change or remove is sent to the office; the
  record changes only when the **principal, admin or HR** approves. Approved entries show **Approved (locked)**; changing one
  sends a new request, and the entry stays as approved until the office decides. Entries saved before this update
  count as approved.
- **A document with every entry** (degree, certificate, experience letter) — photo or PDF, up to 8 MB.
- **My documents:** CNIC front and back, father's / spouse's CNIC front and back. The office marks each **Verified**
  or **Upload again** (with the reason the staff member sees). All documents are private (the staff member and their
  branch's principal, admin, HR).

**Staff app (Round 51)**
- **Terms and conditions**: the 24 terms of the Appointment and Employment Agreement; the tick **"I accept"** saves
  an automatic **Ref. No. (AGR-2026-00001)** with the date and time.
- **Items with me**: items the school gave; the teacher taps **I received it**.
- **Resignation** from the app (last working day, reason; one month's notice shown). Withdraw possible.
- "Confirmed on …" shown once the service is confirmed.

**Office (TASEMS)**
- Staff page → new **Joining** card: agreement status and **Print agreement** (PDF, 2 pages, name, details, Ref. No.
  and date filled in; salary only for those who may see pay); documents status; **probation** — Confirm service /
  Extend 3 months; **items issued** with Give item / Returned. **Clearance form** PDF lists the items still with the
  person.
- **Staff detail changes** page now also holds: resignations (Accept → the leaving form opens filled in), documents
  to check (with preview), education / certificate / experience requests (old and new values, document).
- Home "waiting" list and the menu count include these; **probation review due** reminder (3 months after joining;
  staff whose review date passed more than 6 months ago are not listed).
- Staff record: **Father's / spouse's phone** and **Father's / spouse's CNIC** (also on the agreement).
- **Demo and interview evaluation** (replaces the mark sheet): 10 criteria × 5 = 50, live total; rule 35–50
  Recommended, 28–34 Conditional (training must be written), below 28 or criterion 1 / 9 Poor → Not recommended.
  Old sheets still show their marks.
- **Online application form** (Hiring → Online form): a link and **QR code** per branch (copy, WhatsApp, download
  QR). Candidates fill the same questions as the paper form; each comes into the CV bank as "came by: Online" with
  education, experience and all answers (references, essay in English and Urdu …) on the candidate page. Same mobile
  or CNIC → the existing person gets a new CV. Protected by a hidden field, a minimum fill time and 30 forms per
  branch per hour.
- A hired candidate's **experience** (and level of each degree) now comes onto the staff record too; date of birth,
  spouse and phones from the online form fill the new staff form.

## 0.71.0 — 2026-12-05 — Round 43: approved winter bell times in TASEMS (installer v47)
- **Load school bell times** now gives the times the lead approved (same as the hand-fill timetable forms):
  - **Classes 3–5, Monday–Thursday:** P4 10:45–11:15, **Break 11:15–11:30**, P5 from 11:30.
  - **Play Group & Nursery:** plain P1–P7 (no activity names); Friday P5 11:15–11:35.
  - **Friday** (breaks in the same order as Monday–Thursday): PG–Class 2 P1–P3 30 min, Break 10:30–10:45 (Prep and
    Class 1–2 P4 10:45–11:20, P5 11:20–11:50); Girls 6–10 Break 10:45–10:55; Classes 3–5 P4 10:30–10:55, Break
    10:55–11:10, P5 11:10–11:50; Boys 6–10 Break 11:10–11:20. Assembly 8:30 and Dispersal 11:50–12:00 as before.
- A set that timetables already use is **updated in place**: each lecture keeps its subject and teacher and only its
  time changes (before, such sets were skipped). Branches that loaded the bells in v42–v46: press **Load school bell
  times** once on the Bell times page.

## 0.70.0 — 2026-12-05 — Round 45: Users and roles — staff app logins, Kind filter, Reset password in the list, WhatsApp (installer v46)
- **Staff app logins** now appear in Setup → Users and roles for the branch's own staff, with a grey **"Staff app
  only · branch"** badge and the mobile number taken from the staff record (was "—").
- New **Kind** filter: All / Office logins (TASEMS) / Staff app logins. Search also finds a mobile number.
- Username and Mobile columns left-aligned and kept on one line; long role badges wrap so the buttons stay in view.
- A main admin with no role (e.g. TAS-master) shows **"Main admin · All of TASEMS"** instead of an empty cell.
- **Reset password** button on each row (for those allowed to change logins: Head Office admin / main admin). The new
  temporary password is shown **once**, with a **Send on WhatsApp** button that opens WhatsApp with the message
  ready (staff app: sign in with mobile). Passwords are still never shown or stored readable.
- Not in this update: forcing the person to choose their own password at the next sign-in.

## 0.69.0 — 2026-12-05 — Round 46: staff app — education, courses and experience redesigned; back bar (installer v45)
- **About me:** Education, Certificates and courses and Experience are three cards in the same style as Personal
  information (level / year on the left; degree or name with institute, year and notes on the right). No buttons on
  the rows: one pencil at the top of each card.
- The pencil opens **My education / My certificates and courses / My experience**: tap a line to change or remove
  it, and one wide **+ Add** button. Saving or removing returns to that page.
- **Back bar** on every inner page of the staff app (arrow + page name, full-width tap area): add/change pages,
  Change my details, Apply for leave, Password, Class register.

## 0.68.0 — 2026-12-05 — Round 44: staff app About me — Emp. Code, Biometric ID, salary, notes (installer v44)
- Under the name: **"Emp. Code: 7"** (was "Emp. C").
- **At school** now shows Emp. Code, **Biometric ID**, Designation, Staff type, Joining date and the staff member's
  own **Monthly salary** (from Payroll; "Not set" when the office has not entered it).
- **Notes** on every education, certificate / course and experience entry (staff app and the office's staff form and
  page); experience also shows the reason for leaving.
- Rows smaller and calmer: label and value the same size (0.82rem), value in medium weight.

## 0.67.0 — 2026-12-04 — Round 42: staff app About me — Emp. C, Education, Courses, Experience (installer v43)
- The code shows as **"Emp. C: 7"** under the name (and "Emp. C" under At school).
- Values in Personal information (and the other lists) are the same size as their label, in a lighter bold (Noto
  Sans Medium, added to `static/fonts`).
- After Personal information: **Education** (levels as in the system: Matric, O Level, Intermediate, A Level,
  Diploma, Bachelor's, Master's, MPhil, PhD), **Certificates and courses**, then **Experience**. Staff add, change and
  remove these themselves with **+ Add** and the pencil; saved at once and recorded in the audit trail (personal
  details still go to the office for approval). The office sees the same entries on the staff record.
- **At school** carries "(These are set by the office.)" in small text next to the heading.

## 0.66.0 — 2026-12-04 — Round 41: school bell times and the class timetable with subject + teacher (installer v42)
- **Timetable → Bell times → "Load school bell times"** (or `manage.py load_bell_times <branch code>`) loads the final
  winter bell times in six sets: Play Group & Nursery, Prep, Class 1–2, Classes 3–5, Girls 6–10, Boys 6–10, each with
  Monday–Thursday and Friday times (assembly, circle time / assembly manual, periods, break, dispersal; nursery
  activities as notes, e.g. "Board Reading + Activity"). Sets a timetable already uses are not overwritten.
- Bell sets can be for **Boys** or **Girls sections** only; each bell row has **Days** (Every day / Monday–Thursday /
  Friday) and a **Note**.
- **Section timetable** looks like the paper form: periods down, Monday–Friday across, Friday with its own times;
  assembly, break and dispersal as bands. **Change timetable:** a Subject and a Teacher dropdown in every box (blank
  teacher = the section's subject teacher, marked ✓), **Copy Monday to Tuesday–Thursday**, and the clash rule checks
  the chosen teacher against other sections at the same clock time. The teacher's own timetable follows the lecture
  teacher.
- Not yet: PDF print in the paper-form design, and Excel import of the filled hand forms.

## Staff app for Android 1.0 — 2026-12-03 (TASEMS-Staff-1.0.apk; no new TASEMS installer)
- `android/staff-app/`: the staff app as an Android app (opens the staff pages of TASEMS full screen; stays signed
  in; photo picking for About me; other links, phone numbers and PDFs open in the phone's apps; an English / Urdu
  page when TASEMS cannot be reached). Signed with the school's own key, kept by the lead (not in the repository).

## 0.65.0 — 2026-12-03 — Rounds 35–36: remove a paper with its marks; move students with history (installer v41)
- **Exam → Edit:** a paper that has marks shows **"Remove with its marks (N)"**; ticked (and confirmed) the paper and
  its marks go (audited). **Marks page:** a cell emptied and saved removes that saved mark (before, empty meant "not
  entered yet" and the old mark stayed).
- **Students → a student → Move to another section / class** — new class and section, from date, reason, roll no.;
  **Students → Move students** moves many at once. The move is kept in the student's **Section history**. Attendance
  and marks stay with the student; **unpaid vouchers show the new section**, paid ones keep their printed one.
  Changing the section on the student's form is recorded the same way.
- **Deleting a section** with no students left: vouchers still labelled with it are relabelled to each student's
  current section, so it can be removed.
- **Award-list import:** the exact subject name wins ("E.V.S + I.S" and "E.V.S" in the same class).
- **"Spouse name"** instead of "Husband name" for staff; "Father / spouse name" in staff and hiring lists.

## 0.64.1 — 2026-12-02 — Fix: the staff app kept the old look (installer v40)
- The lead's video showed v38's staff app with the old stylesheet (a full-screen photo, no blue header, the ⋮ menu as
  plain text): the phone (and Cloudflare) kept the stylesheet of an earlier version, which had the same address. The
  stylesheet and script links now carry a version of the files (`tasems.css?v=…`), so every new version is fetched.
  The photo stays small and the page never scrolls sideways even without the stylesheet.
- **Import award lists: the Comp. Code decides** (lead: "computer code se tally karna hai; naam change ho sakta
  hai"): a code found in TASEMS is used whatever the name on the list and wherever the student is enrolled this
  session (a note says so); the name is used only when there is no code or the code is not in TASEMS.

## 0.64.0 — 2026-12-02 — Import award lists of many sections; quarter marks (installer v39)
- **Results → Import award lists (Excel)** (lead, 2 Dec 2026: Pre-School Periodic Assessment – II, "direct upload"):
  one Excel with a row per student per subject — Class, Section, Comp. Code, Name, Subject, Marks (A = absent, empty
  = left as it is). TASEMS matches the section, the student (Comp. Code checked against the name; the name alone when
  the code is missing or belongs to someone else) and the exam's paper (subject name or short name, e.g. Math /
  Mathematics, GK / General Knowledge), shows what is ready and what is left out, and saves only when Save is pressed
  (audited, as on the marks page). For the principal / coordinator.
- **Quarter marks** (.25 / .75) are accepted everywhere marks are entered (the schools' award lists use them).

## 0.63.0 — 2026-12-02 — Round 33: staff app UI / UX (installer v38)
- **⋮ menu** at the top right (R33-1): my name and photo, About me, **Change password**, Language (English / اردو —
  moved here from the top bar), Install app (when the phone offers it), **Sign out**. The tab bar keeps four tabs
  (Today, Attendance, Leave, Classes), so nothing falls to a second row on small phones.
- **Change password** (R33-2): the office gives the first password; the staff member sets their own (stays signed in
  on that phone; "Show passwords").
- **About me** (R33-3): a small round photo at the side with name, designation and EMP.code; each detail on one line
  (label, value beside it); "Full name (Urdu)" removed (R33-4).
- **Today:** small round photo with the date and name (opens About me); the lecture going on is marked **Now**, the
  next one **Next**. **Leave:** "Casual leave — 0 days taken", "2 days waiting".
- **No internet / TASEMS off:** a short page in English and Urdu with "Try again" instead of the browser's error.
  Buttons show they are working after one press, so nothing is sent twice.

## 0.62.0 — 2026-12-02 — Rounds 30–32: About me in the staff app, waiting counts, install button (installer v37)
- **About tab in the staff app** (R31): my photo, personal information (name, father's / husband's name, CNIC, date of
  birth, mobile, other phone, e-mail, addresses, last qualification), what the office sets (EMP.code, designation,
  joining date, staff type — shown, not changeable) and my education / experience. **Change or add my details** —
  and a **photo** from the camera or gallery — goes to the office as a request; nothing changes until approved.
- **Staff → Detail changes** (R31): each request shows Now → Asked for, the new photo and "anything else";
  **Approve** (the record and photo change, audited) or **Reject**, with an optional note. The photo shows on the
  staff member's page; photos are private like CVs.
- **What is waiting** (R32): a red count on **Staff → Leave** (leave requests) and **Detail changes** — and on the
  Staff heading while it is closed — only for people who may decide; a line at the top of the dashboard ("1 leave
  request is waiting for approval  Open ›"). Approve / Reject on Staff → Leave now takes an optional note.
- **Install / download on the sign-in screen** (R30): "Install the app on this phone" (from Chrome); when the
  Android file is placed in TASEMS (`media/staff-app/*.apk`) the button becomes **Download app (Android)**.

## 0.61.0 — 2026-12-01 — Rounds 28–29: leave from the staff app; one month picker everywhere (installer v36)
- **Apply for leave in the staff app** (R28): Leave tab → **Apply for leave** — type of leave, from, to and a box for
  the reason / details. It goes to TASEMS as *Waiting for approval*; the principal, the director or an admin with the
  right approves or rejects it under Staff → Leave. The staff member sees the answer under "My leave requests" and
  can withdraw a request still waiting.
- **Month picker** (R29), on every page with a month (staff member's attendance, Edit attendance, Monthly sheet, My
  attendance, Payroll, Fees, Income & expenses, Reports, Hifz): **one click anywhere on the box** opens a calendar of
  the twelve months with the year (‹ ›); **choosing a month updates the page at once** — no Show button where the month
  is the only choice (pages with more filters keep Show for those, but the month still updates at once).

## 0.60.0 — 2026-12-01 — Rounds 26–27, staff app sign-in fix (installer v35)
- **One staff member's whole month** (R26): Staff → the person → **Edit attendance** (also ✎ beside each name on the
  Monthly sheet) opens that person's month on one page — every day's status, In and Out — saved at once with one
  reason. Only the days changed become hand corrections (the machine does not overwrite them; audited). For the
  master login and anyone with the "correct staff attendance" right.
- **Class teachers' sheet** (R27): Setup → Classes and sections → Excel / PDF / Print — Class, Section, Boys / Girls,
  Campus, Class teacher, Strength, Capacity; an empty space where a section has no class teacher, to write by hand.
  The class teacher shows as **"(EMP.code) Name"** on the page and the sheet.
- **Staff app sign-in fixed** (lead's phone, 1 Dec 2026: "No app sign-in for this mobile number" although the app
  password was set): before sign-in the database's branch lock hid every staff record, so the mobile number was never
  found. The look-up now runs without the lock (only that look-up); a test signs in with the lock on.

## 0.59.0 — 2026-12-01 — Round 25: staff mobile app pages (installer v34)
- **Staff app** at `/staff-app/` (phone first, English / Urdu, installable from the phone's browser; the Android
  .apk comes next): sign in with the **mobile number** on the staff record and a password — no two-step code, stays
  signed in until signed out (lead, 1 Dec 2026). Four tabs:
  - **Today:** my in / out time today, "Class teacher: Four · Rose" with **Mark today's attendance**, my lectures
    today from the timetable (time, subject, class), the attendance bonus.
  - **Attendance:** month by month — present / late / absent / half day / leave counts and each day's in and out time
    (early leaving marked); the attendance bonus (eligible this month or not, and the last payslip's bonus).
  - **Leave:** leave taken and left by type this session; my leave requests and their status.
  - **Classes:** class teacher of; subjects I teach in which sections; my week from the timetable.
- **Class register from the phone:** the class teacher marks Present / Absent / Leave / Late for her own class, today,
  on a school day.
- The app sign-in opens **only** the app's pages, even for a person whose office login could open more.
- **Staff → a person → Mobile app sign-in:** for staff with no TASEMS login (e.g. support staff), the office sets an
  app password; it makes a login with no role, for the app only. Staff with a login use its password.

## 0.58.1 — 2026-11-28 — Fix: "3E+1" in result reports (installer v33)
- **Results PDF / print** (lead, 28 Nov 2026, two screenshots): whole marks ending in 0 (30, 100 …) showed as "3E+1",
  "1E+2" in the student list ("3E+1 / 250"), the subjects' highest marks and a student's progress. They now show as
  30, 100. (The screen pages were right; only the PDF / printed report had it.)

## 0.58.0 — 2026-11-28 — Rounds 23–24: full subject names on result cards; online through a Cloudflare Tunnel (installer v32)
- **Result cards** (R23-1): the subject's full name on every exam's card (e.g. Mathematics, Islamiyat). The sheet to
  fill by hand and the date sheet keep the short names (R23-2, R23-3).
- **Online from the school's computer** (R24, docs/CLOUDFLARE_TUNNEL.md): with `PUBLIC_URL` in the Windows copy's
  config.env, the visitor's real address is read from Cloudflare (so one person's wrong sign-ins cannot lock everyone
  out, and the audit log shows the right address); cookies are https-only when opened through https, the office
  network still works.
- **Starts with Windows** (R24-3): the installer adds TASEMS to the Windows Startup folder (minimised, no browser).
- **Daily backup** (R24-4): once a day while TASEMS runs, in Documents\TASEMS backups and, if set
  (`BACKUP_COPY_TO`), in a second folder such as Google Drive or a USB disk; the last 30 kept.

## 0.57.0 — 2026-11-28 — Round 22: result card in the earlier layout, exam boxes, date sheet page (installer v31)
- **Result card** (R22-1): back to the earlier black-and-white layout the school printed (subjects table with Total
  marks and Percentage rows, the rating boxes, Remarks on two lines) with the v30 header — round logo, THE ARQAM
  SCHOOLS and the campus line centred under it, no Urdu; logo and name close together, their middles on one line, the
  pair centred on the card. The room to sign stays; every card one page (tried up to 16 subjects).
- **Exams & Results** (R22-2, R22-5): the four exam boxes all the same size with the same room on every side; the
  exam's name on one line with its number beside it; Edit, Date sheet and Results (words only) fill the box's width,
  so no empty space on the right. Four in a row on a wide screen (1920 px), two and two on a laptop or when zoomed
  (never three and one).
- **Date sheet page** (R22-3): no logo on the page and no "Change logo (header picture)"; the PDF is always in the
  school's design.
- **Date sheet PDF** (R22-4): DATE SHEET in the exact middle of its tab, left–right and top–bottom.

## 0.56.0 — 2026-11-28 — Round 21: result card and date sheet finishing (installer v30)
- **Result card** (R21-1 – R21-4): THE ARQAM SCHOOLS a little smaller with the campus line close under it, spread to
  the same width; more space before the STUDENT RESULT CARD badge; a clear room to sign between Remarks and
  Teacher / Head / Principal, which now sit just above the frame's bottom line — on every card, however many subjects
  (the rows close up from 7 subjects on; tried 5 to 16 subjects, all one page); Total marks, Obtained and Percentage
  are alike, with Obtained a little bolder on a light grey box.
- **Date sheet PDF** (R21-5 – R21-7): the DATE SHEET tab as in the school's design (a large curve top-left, the other
  corners hardly rounded, taller, the words centred); the header lower on the page and less space between the
  header, the dates bar and the table; the dates, the exam and the session in the middle of their bar; the rows use
  the page's height.

## 0.55.0 — 2026-11-27 — Round 20: result card in the school's design (installer v29)
- **Result card** (R20-4): rebuilt to the school's own design (MASTER template / Pre-Nine Jasmine) — rounded frame,
  grey round logo with THE ARQAM SCHOOLS and the campus line, "Student Result Card" badge, the exam on a black pill,
  Name / Code / Class / Section panel, numbered subjects table with a faint logo behind, Personal qualities beside
  Total marks / Obtained / Percentage, Remarks, signatures, the address under the frame.
- **Sheet to fill by hand** (R20-1, R20-3): the heading on three lines — Class: Seven (Rose) · Class teacher · Total
  marks; a wider **Percentage** column.
- **Exams & Results** (R20-2): the buttons keep their words (Edit, Date sheet, Results) on one line; a box is never
  narrower than they need — four in a row only on very wide screens.
- **Date sheet PDF** (R20-5): rebuilt to the school's colour design (Date Sheet – Colour A4 landscape) — logo with
  THE ARQAM SCHOOLS in blue and the campus line, a blue DATE SHEET tab, a light bar with the dates, the exam and the
  session, a blue heading row, the date and weekday (in red) down the left, zebra rows, "NO PAPER" across a day with
  no paper, "– No paper on this day for the class" at the foot. Still one A4 landscape page.

## 0.54.0 — 2026-11-27 — Round 19: subject order and short names, Comp. Code order, hand sheet totals (installer v28)
- **Class subjects in order** (R19-6): Setup → Classes and sections → Class subjects shows a class's subjects as a
  numbered list — drag a subject, or use ↑ ↓, to set the order; untick to take one off; tick below to add. That order
  is used on result cards, the marks table, the sheet to fill by hand, the marks Excel, the Edit page and reports.
- **Short names** (R19-5): a "Short" box beside each subject (e.g. Math, Bio, COMP, I.S, TQ; Summer Vacation Work →
  SVW), the same for every class; used on result cards, the marks table and Excel headings, the sheet to fill by
  hand, report tables, and the date sheet PDF when it has more than eight classes. No short name = the full name.
- **Comp. Code order by default** (R19-3): Marks & Results, the sheet to fill by hand, the marks Excel and the
  result cards list students by Comp. Code, smallest first (numbers in number order); Name order is a click away.
- **Sheet to fill by hand** (R19-2, R19-4): the class teacher's name and the exam's total marks at the top;
  **Obtained (total)** and **%** columns (filled when all marks are in, else blank to write).
- **All sheets to fill by hand at once** (R19-7): on an exam's Results page, "Sheets to fill by hand (all sections)"
  gives every section's sheet in one PDF, one section per page (or one class's sections, with the class filter).
- **Exams & Results** (R19-1): Edit, Date sheet and Results always on one row in each exam box — checked at 100%,
  125% and 150% zoom; in a very narrow box the words give way to the icons.

## 0.53.0 — 2026-11-27 — Round 18: bell-time sets, WhatsApp tick, Comp. Code (installer v27)
- **Setup → Classes and sections → Class subjects** (R18-1): the subjects of each class open from a button beside
  "Add a section" (head office); the separate Setup card is gone.
- **Setup → Branch details** (R18-2): Phone 1, Phone 2; Mobile 1 and Mobile 2 each with an **On WhatsApp** tick.
  Papers that show the branch's numbers (vouchers, family vouchers, payslips, salary acknowledgement, event report,
  Parent Tree slip) show each with its mark: phone, mobile, or WhatsApp.
- **Academics → Timetable → Bell times — several sets** (R18-3): each set has a name, from class … to class and a
  campus (or every campus) with its own periods and breaks; a section uses the set that fits it most closely (its
  campus first, then the narrowest range). Bell times entered before became the branch's "General" set. A teacher in
  two classes at the same time is caught by clock time, across sets; the teacher's own timetable lists their periods
  by time.
- **Comp. Code** (R18-4) is the short form everywhere (was COMP.code).
- **Marks & Results** (R18-5): the students in Comp. Code or Name order (click the heading; again for the other way).

## 0.52.0 — 2026-11-24 — Round 17: teachers without logins, header picture, one-page date sheet (installer v26)
- **Teachers from the staff records** (R17-8, R17-9): Class teacher (Setup → Classes and sections, and the Subject
  teachers page) and each subject's teacher are chosen from the branch's teachers and Qaris in Staff — with or
  without a TASEMS login ("no login yet" shows beside them). When a teacher later gets a login, their class and
  subjects follow them by themselves. Teachers already chosen by their login were moved over.
- **Academics → Timetable** (R17-9): Class and Section in separate columns; Timetable and Subject teachers as
  buttons; the **Class teacher is chosen on the Subject teachers page** too, saved with the subject teachers.
- **Change logo (header picture)** on the Date sheet page (R17-2): choose a picture and Save; it is used at the top
  of date sheets and result cards; "Back to the school's logo" returns to the banner. Head office / network exam
  setup only.
- **Date sheet PDF** (R17-1): the logo higher; equal space above and below the DATE SHEET band; the exam's name 2 pt
  larger; the heading row (Date, Play Group, Nursery …) bold; **always one page** — with many days the rows, padding
  and type get smaller and the day goes beside the date.
- **Result card** (R17-3 to R17-6): the box evenly placed on the page with the address just under it; one even gap
  between the blocks (logo, title, names, marks table, ratings, remarks); EXCELLENT / GOOD / FAIR centred over their
  boxes; the signatures always at the foot of the box below the remarks; with many subjects the rows and gaps
  tighten so the card stays on one page.
- **Exams & Results** (R17-7): even padding in the exam boxes, the buttons never past the box edge; the sections
  table fits at smaller widths.

## 0.51.0 — 2026-11-24 — Round 16: logos on every computer, Computer code, Marks & Results (installer v25)
- **Logos and fonts in PDFs found on Windows too** (R16-2, R16-6): every PDF now writes picture and font addresses
  properly (`Path.as_uri()`, e.g. `file:///C:/Program%20Files/…`) instead of `file://` + the folder, which Windows
  could not read; the logo banner of the date sheet and result card is placed inside the PDF itself.
- **Date sheet** (R16-1, R16-4): subject names never break inside a word ("Mathematics" on one line); type sized to the
  number of classes; the screen page has the logo banner, equal boxes with room for three lines, everything centred
  both ways, and the day under the date.
- **Exam → Edit** (R16-3): "Exams start on / end on" once at the top under the exam's name, with its own Save dates.
- **Results** (R16-5): the whole school's result at the foot of the class table (also in print, PDF and Excel).
- **Result card** (R16-7, R16-8): title bold and larger; Name, COMP.code, Class, Section bold with short lines right
  under the values, Class and Section further right; table headings bold and larger; Total marks and Percentage
  bold (subject names not); the four ratings bold; Remarks bold, its line to the right edge, two equal lines with more
  space; Teacher and Head/ Principal centred under equal lines; at the foot only the branch's address.
- **"Admission number" is now "Computer code" (COMP.code)** everywhere (R16-9) — lists, records, forms, Excel,
  exams, slips, ID cards, certificates, receipts; the student import still reads sheets headed "Admission No". The
  bank's fee file keeps its agreed "Admission No" column.
- **Marks & Results** (R16-10, R16-11, R16-14, R16-15): renamed from "Marks & cards"; subject totals in brackets, e.g.
  "(20)"; a "Result card" column with the print icon; more space under the Excel box; on Exams & Results a section's
  button turns **green** when every student's marks are in, and shows e.g. "12 / 30" while partly done.
- **Exams & Results** (R16-12, R16-13): Edit, Date sheet and Results on one line in each exam box (two boxes a row);
  "All classes & sections" with even space above and below its heading.

## 0.50.0 — 2026-11-24 — Round 15: exams made simpler, colour logo, result reports (installer v24)
- **Exams & Results** (R15-2, R15-7, R15-11): each exam on its own card (1 to 4) with **Edit**, **Date sheet** and
  **Results** buttons; the sections table has **Class** and **Section** columns and a class filter.
- **Edit = one page** (R15-4): the classes across the top; for the class, only its subjects with **total marks, the
  paper's day and the question paper** on one row; the exam's first and last day at the top; Date sheet and
  Generate date sheet (PDF) at the top; "Copy papers from another exam" kept below.
- **Setup → Classes & subjects** (R15-3): tick each class's subjects (all its sections share them), or add a new
  subject; only these show for the class in the exams. Summer Vacation Work stays part of every Mid-Term by itself.
- **Setup → Branch details** (R15-6): branch name, full address, phones, mobile / WhatsApp numbers and website.
- **Date sheet PDF** (R15-1, R15-5): the school's colour logo banner; DATE SHEET; the exam in the centre with its dates
  on the left and the session on the right; even, centred boxes in the logo's colours; the branch's address only at
  the foot. Poppins throughout.
- **Result card** (R15-1, R15-9): the colour logo banner; Name, ADM.NO., Class and Section with the line beside each;
  Poppins throughout.
- **Marks & cards** (R15-8): ADM.NO. in place of the roll number; neater table; a clear Card button. The marks Excel
  and the sheet to fill by hand use ADM.NO. too.
- **Results** (R15-10): per exam — every class at a glance, or a class / section: pass at **33%**, positions **1st,
  2nd, 3rd** (equal percentages share), pass rate, average, highest, lowest, subject averages, sections side by side;
  print, PDF and Excel. **Progress report** of a student (this session or all years): every exam subject by subject,
  total, percentage, pass / fail and the change from the exam before.
- Fonts: Poppins (OFL) and Helvetica Inserat (sent by the lead) in `static/fonts/`; the lead's logo banner in
  `static/img/arqam-banner.png`.

## 0.49.0 — 2026-11-24 — Round 14: Friday duty times, Pay employees, the year's four exams (installer v23)
- **Setup → Staff Duty Times — a different time on a day of the week** (R14-1): under each staff type, Monday to
  Saturday with their own In time, Out time and half day after; a blank day keeps the normal times. Late, half day and
  early left on that day are worked out from that day's times.
- **Payroll → Pay employees** (R14-2): before Acknowledgement sheet; a list of the staff not yet paid for the
  finalised month — tick (or tick all), one date, and all are marked as paid their full net pay by their own method
  (cash / bank); the total of the ticked rows shows before saving.
- **Exams — four exams a year** (R14-3, R14-4): Periodic Assessment – I, Mid-Term, Periodic Assessment – II, Final;
  "Add this session's exams" makes all four at once. Each stands alone; no exam's marks are added into another.
  Former class tests are now Periodic Assessment – I.
- **Papers & question papers** (R14-6, R14-8, R14-10): per exam, class by class, the subjects with their total
  marks (typed for every exam), copied from an earlier exam with one click; **Summer Vacation Work** is a subject of
  the Mid-Term only. Each paper's **question paper** (PDF / photo / Word) is kept on record — private (exam setup and
  principals only) until the exam day.
- **Date sheet** (R14-5): first and last day, then a day for each paper (no times); **Generate date sheet (PDF)** —
  logo, The Arqam Schools, DATE SHEET, the exam, its dates and the session; a row per date, a column per class, "+"
  for two papers on a day, "–" for none.
- **Marks & cards — a whole section on one table** (R14-7, R14-10): students down the side, subjects across; Enter
  goes to the next student, A = absent, marks above the total turn red and are not saved, total and percentage fill
  in while typing; Attentive / Punctual / Neatness / Participation start as Good — only Excellent or Fair need a
  click. **Marks sheet (Excel)** out and back in (shown to check before saving); **Sheet to fill by hand** to print;
  a **marks reader skill** for Claude reads a photo of a hand-filled sheet into the Excel (TASEMS sends nothing out).
- **Result cards** (R14-9): one per student for every exam, black and white like the school's card — Name, Class,
  Code (admission code), Section, subjects with total and obtained marks, total, percentage, the four ratings
  ticked, Remarks left for hand-writing, Teacher and Head / Principal; one student or the whole section as PDF.
- **Exam results by year** on the student's page (R14-10): every exam's marks and percentage.

## 0.48.0 — 2026-11-19 — Round 13: side menu, monthly sheet key and downloads, day report (installer v22)
- **Side menu** (R13-1, R13-6, R13-8): only **one group open at a time** — opening a group closes the others (the
  group of the page you are on opens by itself). Every word in the menu starts with a capital (Needs Attention,
  Staff Attendance, Admission Inquiries …), small joining words stay small (Import from Excel, Add a CV). New group
  **School Fee** above Finance: Barcode, Fees, Generate Vouchers, Vouchers, Family Vouchers, Defaulters, Daily
  Collection, Discounts; Finance keeps Expenses, Cash & Bank Book, Profit & Loss, Shop & Stock, Sell, Royalty.
- **Staff → Monthly Sheet** (R13-2 to R13-5): the key at the top, across the full width, well spaced —
  P = Present · L = Late · H = Half Day · A = Absent · LV = Leave · HD = Holiday · – = Off Day · e = Early Left, with
  the ! and Unpaid notes below; the **Excel, PDF and Print** buttons under the key; every cell of the rows centred.
  The **PDF** (A4 landscape, the whole month and the totals on one page width) and **Print** use the same report.
- **Staff → Staff Attendance — day report** (R13-7): **Excel, PDF and Print** on the right of "From the attendance
  machine". The report has the day's summary (In, Present, Late, Half Day, Absent, On Leave, Nothing Recorded) and
  every staff member with status, In, Out and note — staff with no record yet show "Nothing recorded" (absent is not
  marked during the day; unchanged).
- Books ordering (R13-9) is not in TASEMS: it goes on the school website; the prompt for it is
  `docs/BOOKS_WEBSITE_PROMPT.md`.

## 0.47.0 — 2026-11-18 — Round 12: machine safeguards, read-by-itself setting, monthly sheet print (installer v21)
- **One connection to a machine at a time** (R12-1): "Get attendance now" waits (up to 90 seconds) for a reading in
  progress instead of opening a second connection; if still busy it says "the machine is busy… try again in a minute".
- **Read by itself** setting per machine (R12-2, Setup → Attendance machine → Change): Never (only when "Get
  attendance now" is pressed), every 15 minutes, every 30 minutes, every hour. Starting value **Never**; the old
  every-5-minutes reading is gone.
- **Pause after no answer** (R12-3): after a machine does not answer, it is not read by itself for 30 minutes; the page
  says so and suggests switching the machine off for 30 seconds and on. Test connection and Get attendance now still
  work at any time.
- **Monthly sheet print** (R12-4, R12-7): A4 landscape, starts at the margin, every day of the month and the totals fit
  the page width with the browser's default margins; the back link stays off the paper. Headings centred; EMP.code and
  MAC.ID narrow, Name and Designation wider.
- **Setup → Attendance machine layout** (R12-5, R12-6): machine users table with even column widths (Save, MAC.ID and
  Punches narrow and centred); the users box is a plain box without the side line; even spacing between the box, the
  buttons, Change and the bottom note; Get attendance now / Test connection come before the users list.

## 0.46.0 — 2026-11-16 — Round 11: live net pay, search while typing, staff leaving (installer v20)
- **Payroll → Enter manually** (R11-1, R11-2): columns Use, EMP.code, Name, **Monthly salary**, Working days, Half
  days, Bonus days, Net pay now. **Net pay now changes while typing** working, half or bonus days (same rules as the
  payroll: a day = salary ÷ days in month, absence and half days cut, bonus added, GP Fund / EOBI / other amounts,
  advance and security as set); a changed row is ticked by itself; "Save and work out the pay" saves.
- **Search while typing** (R11-3) on the Staff list, the Payroll page and the Students list: a moment after typing
  stops, the list shows the matches from the whole list (all pages), no Enter or Show needed; changing a filter
  drop-down also updates at once. Staff search finds part of an EMP.code.
- **"‹ Staff" back link** (R11-4) on Today's staff attendance, Import machine file, Monthly sheet and Leave.
- **Staff member is leaving** (R11-5): a button on the staff member's page (beside Record leave): last working day,
  reason (Resigned, Services ended, Retired, Other reason), note. From the next day no attendance (machine or by
  hand) and no salary; the record stays. The page shows "Left on <date> — <reason>" with a link to the Final
  settlement; the Staff list has a "Left (all reasons)" filter; the Director can take a leaving back.
- **Salaries and bank details** (R11-6): EMP.code column first.
- **Setup → Attendance machine** (R11-7): the list of machine users not given to anyone uses the full width.
- Migration hr 0013 (leaving note, "Left (other reason)"). Tests: tests/test_round11.py.

## 0.45.0 — 2026-11-14 — Round 10: CV number, payroll days and Enter manually (installer v19)
- **CV No.** (R10-1): every CV gets a number 1, 2, 3 … per branch when it is saved (typed in or imported); a second
  CV of the same person gets its own number. Shown first in the CV bank (sortable, in the Excel download), on the
  candidate's page and each of their CVs, on the vacancy board and matching CVs; the message after saving says
  "Write the number on the CV"; typing the number in the search finds it. CVs already saved were numbered in the
  order received.
- **Payroll page** (R10-2, R10-3): EMP.code and all numbers centred; the figures at the top fit in their boxes.
  Days columns: **Days in month, Absent, Half days, Working days** (working days = days on staff − absent − half
  days × ½, e.g. 31 − 2 − 0.5 = 28.5), then Bonus days. A person who joined or left in the month shows their days
  on staff under the days in month.
- **Enter manually** (R10-4): columns Use, EMP.code, Name, Working days (halves allowed), Half days, Bonus days;
  working days and bonus days filled in from the attendance; absent worked out; bonus days can be changed (e.g. 0);
  a search box narrows the list while typing (no Enter); "Save and work out the pay" updates the payroll page.
  Payslips and the acknowledgement sheet show half days of absence correctly (e.g. 2.5).
- Migrations: hiring 0005 (CV numbers), payroll 0008 (working / absent days with halves, bonus days by hand).

## 0.44.0 — 2026-11-13 — Hiring: step page, call record, import CVs made with Claude (installer v18)
- **Call / move** (lead, 13 Nov 2026): each candidate in a vacancy opens a clear page instead of the cramped panel
  on the board. The board card has a full-width "Call / move ›" button.
  - **Calls**: one press records what happened — Picked up, Did not pick up, Phone off, Busy / call back, Wrong
    number, Not interested — with date, time, who called and a note. Picked up moves a shortlisted person to
    Called; Not interested takes them off the vacancy. "Did not pick up N times" shows on the board, in matching
    CVs and on the candidate's page.
  - **Move to a step** shows only the details that step needs: interview / demo date and time, demo class and topic,
    and **salary offered and joining date only for Selected**.
- **Import CVs** (Hiring → Import CVs): upload the filled CV template (.xlsx) or a ZIP with it and the CV files.
  TASEMS shows every row (new candidate, CV added to someone already in the CV bank by mobile / CNIC, rows left out
  with the reason, notes such as subjects not in the list) and saves only on Import; CV files are attached by the
  "CV File" column. Downloads: the **CV template** (drop-downs and a Lists sheet) and a **Claude skill**
  (`tasems-cv-reader`: SKILL.md + template) to add once in Claude; or copy the ready instructions into a Claude chat.
  TASEMS itself sends nothing anywhere: the office gives the CVs to Claude with its own account (lead's choice).
- Tests: tests/test_hiring.py (calls, move page, ZIP import, downloads).

## 0.43.0 — 2026-11-11 — Round 8: Hiring (CV bank, vacancies, interviews) (installer v17)
- New side-menu group **Hiring** (after Staff): CV bank, Add a CV, Vacancies, Interviews, Hiring report, Bin.
- **Add a CV**: date received, how it came (in hand, WhatsApp, email, after an advertisement, online, referred),
  post applied for, campus, photos of each page or a PDF (private files); name, father / husband name, mobile,
  CNIC, address as written, highest qualification, years of experience, salary asked; subjects and levels as taps
  (Early Years, Primary, Middle, Matric, Hifz-e-Quran); education and experience rows; relevant / keep for later /
  not relevant with a reason. Entered by hand (no AI, no paid service, R8-10). "Save and add next".
- **One record per person**: a CV with a mobile number or CNIC already in the CV bank asks whether to add it to
  that person (files chosen are kept) or save a different person. A new CV brings a person back from the Bin.
- **CV bank**: search (name, mobile, CNIC, degree, institute, address), filters (post, subject, level, campus,
  relevant, status, received since), latest CV first, sortable headings, Excel and print.
- **Vacancies**: post, subject, level, campus, people needed, needed by. Matching CVs listed (same post, subject and
  level; not "not relevant"; not hired), shortlist by ticks, a board Shortlisted → Called → Interview → Demo lesson
  → Selected → Joined, every move recorded. **Interview mark sheet** (50 marks: subject knowledge 10, teaching /
  demo 10, communication 10, personality and Islamic values 10, experience and qualification 5, impression 5;
  interviewers, remarks, decision). **Create staff record** fills Add staff from the candidate; on saving, the
  candidate is hired, the vacancy filled, the CV file and education copied to the staff record.
- **Bin**: CVs of people not hired and not in a vacancy go to the Bin two years after their latest CV, and are
  deleted with their files 30 days later (command `hiring_cleanup`, run by the Windows copy at start and every 6
  hours). Can be moved to / taken out of the Bin by hand.
- **Setup → Hiring posts**: staff designations plus Teacher, Designer, Content Creator, Graphic Designer, Typist;
  more can be added. Roles: Director and Principal everything; Admin adds CVs and sees the CV bank (no interview
  marks); head office sees all branches; teachers no access.
- New app `apps/hiring` (row-level security on every table). Tests: tests/test_hiring.py.

## 0.42.0 — 2026-11-06 — Round 7: staff attendance rules, duty times per staff type, machine names (installer v16)
- **EMP.code and Machine ID**: the staff list shows EMP.code, Machine ID, Name, Designation, Type, Mobile, Joining
  date (codes centred); the same two columns before the name on Staff attendance and the Monthly sheet (which also
  gets Designation). Click a heading to sort (again for the other way; arrow shows the order) on the staff list,
  Staff attendance and Monthly sheet. Excel export follows.
- **No Biometric ID = never marked by the machine** (R7-4): a machine reading works out only the staff whose punches
  came in; staff without a machine ID are never made absent; staff on the machine are marked absent only from the
  day their ID was typed in or their first punch (new field `machine_id_since`, R7-5).
- **Staff attendance in two parts** (R7-8): "From the attendance machine" and "Entered by hand — no Biometric ID",
  where each person's status and In / Out time is entered in one form. Both can be corrected; hand entries are kept
  when days are worked out again.
- **Staff duty times** (Setup → Staff duty times, R7-11): In time, Out time, grace minutes and half-day time for
  each staff type, from a date (summer / winter times); earlier days keep their own times. The branch's one duty
  time (07:45–13:45) is the first set. Saving times from a past date works out those days again (up to 2 months).
- **Late, Early left, In no Out, Out no In** (R7-12 to R7-14), shown on Staff attendance, the staff member's page
  and the Monthly sheet (`e` and `!` marks, EL and ! totals).
- **Machine user names** (R7-7): names are read from the machine with the punches; Setup → Attendance machine lists
  the machine users not given to anyone with their name and punch count, suggests the staff member with the same
  name, and saves only the rows ticked. Same names are never paired ("same name, choose by hand").
- **Staff member page** (R7-15, R7-16): Edit, Record leave, then Delete on the far right; details all left-aligned;
  "Biometric ID not set" shown when empty.
- Migrations hr 0010–0012 (new table `hr_dutytime` with row-level security). Tests: tests/test_round7.py.

## 0.41.3 — 2026-11-06 — Fix: empty copy of the head-office campus after a restart (installer v15)
- Reported: after installing v14 the Students and Staff lists were empty while the dashboard showed 1,215 active
  students. Cause: at every start the seed looked for the Samanabad campus by its first code `fsd-samanabad`.
  Its code had been changed in Setup → Branches, so the seed made a **second, empty campus with the same name**,
  and the top bar showed that one. No record was lost.
- The seed now finds the campus by its code, else as Faisalabad's head-office campus, else by name, and only makes
  one on a new install. It no longer resets the campus name or settings at each start.
- On start, an empty copy made by the old seed (code `fsd-samanabad`, same name as an older campus, no students,
  staff, sections or vouchers) is **taken out of use**: marked not in use and renamed "… unused copy N". It is not
  deleted; a copy holding any record is left alone. The dashboard's branch table counts only branches in use.
- Tests: tests/test_seed_branch.py.

## 0.41.2 — 2026-11-06 — Attendance machine: frames the machine accepts (installer v14)
- With v13 the head-office machine (192.168.1.222, same network, answers ping) still gave no answer. Cause: TASEMS
  worked out each frame's checksum with the reply id it sent; ZKTeco machines (and pyzk / node-zklib, which talk to
  them) use the previous reply id, and a machine drops a frame with any other checksum without answering. Fixed, and
  the first frame was checked byte for byte against pyzk.
- The fake machine in the tests now drops wrong-checksum frames like a real one (the v13 code fails that test).
- "No answer" messages now say which step failed: no connection, connected but no reply, or no ping reply.

## 0.41.1 — 2026-11-06 — Attendance machine: UDP and clear "no answer" reasons (installer v13)
- The real machine at the head office (192.168.1.222:4370) gave "timed out". TASEMS now tries TCP and then UDP
  (many ZKTeco machines answer only UDP on port 4370); the result line says which one worked.
- When neither answers, the message says why in plain words: this computer is on another network (e.g. 192.168.0.x
  while the machine is 192.168.1.x), the port is closed, or no answer at all (power, cable, IP, firewall).
- The Attendance machine page warns before any button is pressed when a machine is not on this computer's network,
  and shows the network this computer is on.
- Tests: a fake UDP-only machine and the "other network" message.

## 0.41.0 — 2026-10-31 — Round 6: Payroll bonus, advances, security, settlement; attendance machine (installer v12)

Payroll
- Columns: **Code, Name, Designation, Monthly salary**, days, **Absent** (unpaid leave counts as absent; no
  separate column), Half days, **Bonus days, Bonus, GP Fund, EOBI, Advance, Security, Other ±**, Absence cut,
  Net pay, Paid.
- **Attendance bonus** (Setup → Payroll rules): no absence and no half day in a full month = one extra day's
  salary, only for **Aapa, Guard, Office boy (peon), Qari, Janitorial staff (sweeper)**; on/off, days and the
  designations can be changed.
- **GP Fund and EOBI** columns, 0 unless typed in by hand (person's page, this month); **Other deduction /
  addition** with a reason.
- **Advances** (Payroll → Advances): from one month's salary, or in **monthly instalments**; date, cash/bank,
  approved by, reason, **application upload**. Cut on the payroll by itself; a month's instalment can be
  **skipped or made smaller** on the person's page. Each person's advances with cut so far and still due.
- **Salary security**: tick on Add / Edit staff (Director / Accountant only) with **1, 2 or 3 months**; one month's
  salary is collected from the first pays, what a short month cannot cover is cut next month.
- **Final settlement** (person's page, when the person has left): unpaid salary, security held, advance still due
  (cut from the last salary, then the security), **return or keep the security** (Director / Accountant; a reason
  when kept), amount to pay, amount still to recover — paid back or written off by management. Printable with
  signature lines.
- Payslips and the acknowledgement sheet show every new column.

Staff attendance machine
- **Setup → Attendance machine** (Staff → attendance): ZKTeco machine on the office network — IP, port 4370, comm
  key; **Test connection**, **Get attendance now**, and read **by itself every 5 minutes** while TASEMS runs on the
  Windows computer. Staff matched by Biometric machine ID; machine users without a staff record are listed. Nothing
  on the machine is changed.

Events & Tickets — Sell tickets
- The search box is empty again after a search or a sale; **no second ticket** for the same student (no "Sell
  again"); one line per student, Reference only for bank / JazzCash.
- Campus shown short (**Girls / Boys**) in lists, on one line.

## 0.40.0 — 2026-10-31 — Round 5: search, Events report, side menu, staff qualifications, Payroll (installer v11)

Students
- Search also by **any mobile** (father, mother, guardian; with or without dashes) and by **father CNIC or B-Form**;
  every student with that number is shown. New **Campus** filter (after Class and Section).

Events & Tickets
- The whole row of an event (and of a receipt) opens it.
- Sell tickets: the Students search plus **Class, Section, Campus** filters list a whole class; sell row by row —
  the list stays, students with a ticket are marked. **Bank** sales choose the bank. Your last receipts show
  admission no., class and section.
- **Report** (print, A4): tickets sold, refunded (apart, at the end), expenses, money received by each person and
  by cash / each bank; then a summary page with tickets by class and **profit or loss**. The receipts list shows paid
  receipts first, refunded ones at the end.

Side menu
- Each heading opens and closes its items; the group of the page you are on is open; the choice is remembered on
  that computer.

Staff
- The whole row opens a staff member; the staff page has a link back to Staff.
- Add / Edit staff: **CV first**; "Qualification" is now **Last qualification**; new parts **Qualifications**
  (Matric, O/A Level, Intermediate, Diploma, Bachelor's, Master's, MPhil, PhD…), **Certificates and courses** and
  **Experience** (organisation, post, from, to, reason for leaving, classes / subjects taught), any number of rows;
  shown on the staff page.

Payroll
- **Enter manually**: days in month, working days, days on staff, absent, unpaid leave, half days for everyone
  (machine out of order); these replace the machine figures and are marked "Manual". The day rate stays salary ÷ days
  in the month (working days are shown only).
- **Search** by name and **filter by designation** (Payroll and Salaries).
- Totals: salaries, deductions, net pay to pay, **paid** and **still to pay**.
- Each person's page: the month's figures, **Pay salary** (date, cash / bank transfer / online, reference) once
  the month is finalised — then locked; Payroll shows Paid / Not paid, how and when. A month with paid salaries
  cannot be reopened.
- **Salary history** of every finalised month, and **increments** (new salary from a month, reason, approved by);
  earlier months keep their salary.
- **Acknowledgement sheet** (PDF, A4 landscape): a page per group — Administration, Teachers, Helping staff — with
  net pay, Cash / Bank / Online boxes, payment received and **signature** columns, and signature lines.
- Salaries page: how each person takes the salary (cash, bank transfer, online); bank details only for bank.

## 0.39.0 — 2026-10-30 — Events & Tickets (Windows installer v10)

Added
- **Events & Tickets** (menu: Events): trips, Eid Milan party, Summer Gala, farewell, sports day, annual function.
  - An event has a name, type, date, place, the classes that take part with a ticket price for each, and an
    optional price for extra tickets (parents or guests coming with the student).
  - **Sell tickets** at the office without a voucher: find the student (admission no. or name), add extra tickets,
    cash (bank or JazzCash/Easypaisa also possible). The receipt prints at once on the branch's receipt printer and
    shows who received the money. Numbers run per event (EV1-0001…).
  - **Refund** with a reason (Director, Accountant); the receipt stays, marked refunded.
  - **Expenses** of the event (transport, food, entry tickets…); a mistake is cancelled with a reason.
  - The event's own account: students with tickets, extra tickets, collected, expenses, **profit or loss**; per
    class: students, paid, not yet (with the list of names); cash received by each person. Excel of receipts.
  - **Not linked** to school fees, the cash & bank book or profit & loss.
  - Who: Director and Principal make events and record expenses; Director, Accountant and Admin take ticket money;
    Director and Accountant refund; head office and regional directors see.
- **Parent Tree** slip now shows **Printed by** (the name of the login that printed it).

## 0.38.1 — 2026-10-28 — Parent Tree header (Windows installer v9)

Changed
- Parent Tree slip: a smaller logo with **THE ARQAM SCHOOLS** beside it on one line (project lead, after the first
  real prints on the SPEEDX printer). The rest of the slip is unchanged.

## 0.38.0 — 2026-10-28 — Find the receipt printer (Windows installer v8)

Added
- **Setup → Receipt printer**: "Find printers" searches the office network this computer is on (about 2 seconds)
  for printers that take print jobs on port 9100 and lists their addresses. **Test print** sends a short
  "TASEMS Test print" slip to one, so the office can see which printer it is; **Use this printer** saves it for
  the branch. No driver and no typing of the IP needed.
- For the Director, Principal and coordinators of the branch (those who manage its sections) and head office.
- If nothing answers, the page says what to check (printer on, cable in, same network; a printer with a fixed
  address from another network needs the seller to set it).

## 0.37.0 — 2026-10-28 — Parent Tree prints straight on the network receipt printer (Windows installer v7)

Changed
- Parent Tree no longer opens a print window or a new window (it did not print on the office computer). A click
  sends the slip straight to the branch's **receipt printer on the office network** (LAN, port 9100, ESC/POS) and a
  short note says "Parent Tree printed: 2 students." — or what is wrong (no printer set, printer off).
- Setup → Branches: new box **Receipt printer (network address)**, e.g. 192.168.1.100.
- The slip on paper: logo, THE ARQAM SCHOOLS, address and phones, Parent Name, date and time, then Campus | Code |
  Student Name | Class | Section (long names continue on the next line), "Thank you", paper cut.
- Works when TASEMS runs on a computer in the same office network as the printer (the offline Windows copy). A
  server on the internet cannot reach an office printer; that is for later, when TASEMS goes online.

## 0.36.0 — 2026-10-28 — Round 3: sections, campuses, Parent Tree slip (Windows installer v6)

Changed
- Setup → Classes and sections: separate columns **Class | Section | Boys / Girls | Campus**.
- **Campus is required** for every section. Sections made before are placed automatically only when their branch
  has one campus that fits; the others show "Choose a campus". A boys and girls section may be in the girls
  (or boys) campus, as Play Group to Class 5 are; a boys section cannot be in a girls campus and the other way round.
- "Boys and girls" is written **"Boys and Girls"**.
- Class names in words without "Class": **One, Two … Eight, Pre-Nine, Nine, Ten** (Play Group, Nursery, Prep and
  Hifz-e-Quran unchanged). Renamed for every branch on the next start; import still accepts "Class 1", "Pre-9", "1".
- Campus lists show only the campus name, **Girls Campus first, then Boys Campus**.
- Add / Edit student: the **Father email** field is removed (the student's Email stays; saved father emails are
  kept).
- Students list: **Parent mobile** shows the father's and the mother's mobile (Excel too).
- Setup → Branches: **Phone 1, Phone 2, Mobile 1, Mobile 2** (with Address). Vouchers, family vouchers,
  payslips, parent messages and the Parent Tree slip show the ones filled in. Samanabad: 041-2660265,
  041-2406479, 0339-2406479.

Added
- **Parent Tree** slip for the 80 mm receipt printer (SPEEDX 400UL), like the old software's: logo, school,
  address and phones, father's name, date and time, then Campus | Comp. Code | Student Name | Class | Section for the
  child and every brother and sister still at school (same father CNIC). From the printer icon on each row of the
  Students list, the icon by the student's name, or the **Parent Tree** button after Edit student. Only for
  current students. One click opens the print window without leaving the page.
- Demo: Girls Campus and Boys Campus in the demo branches.

## 0.35.1 — 2026-10-28 — Windows installer version numbers

Changed
- The Windows installer now carries a version number, starting at **5**: TASEMS-Setup-v5.exe, then v6, v7…
  for every new exe. The number shows in the file name, the installer, the TASEMS window and Windows
  "Installed apps". It is kept in `windows/VERSION`.

## 0.35.0 — 2026-10-28 — Import: numbers taken as written

Changed
- Student and staff import no longer stops on a phone number that is not a Pakistani mobile: the number is
  saved exactly as written (students: parent's phone; staff: other phone) and listed as a note.
- Other small problems are also notes, not errors: a wrong or future date of birth and a wrong CNIC are left
  empty, a wrong admission date becomes the session start, an unknown relationship becomes Guardian, a wrong
  monthly fee is left empty. They can be corrected later on each record's page.
- Only rows that cannot be saved still stop the import (missing name or admission no, duplicate admission no,
  unknown class or section, gender). For those, a second button imports all the other rows and lists the rows
  left out.
- Several numbers in one cell ("0300-1234567 / 0321-7654321") use the first mobile number.

## 0.34.1 — 2026-10-23 — Windows: master login on first start

Changed
- With an empty school (choice 2), the TASEMS window now asks for the master login the first time, so no Start
  menu shortcut is needed. A "TASEMS master login" shortcut is also put on the desktop.

## 0.34.0 — 2026-10-23 — Delete records made by mistake

Added
- A **Delete** button on: branches, regions, academic sessions, campuses, sections, fee rates, banks, discount
  types (Setup), logins, students, staff, admission inquiries, shop items and notices.
- Who: the **master login** (superuser) everywhere; **head office / network administrators** in the branches they
  look after; the **Director** in the branch. Branches, regions, sessions, logins and network lists also need the
  matching Setup right, so a Director cannot delete the branch itself or a session. Nobody deletes their own login.
- The page first shows what will be deleted with it (e.g. a student's class place, an inquiry's follow-ups) and
  asks for a reason; the deletion is recorded in the history with that reason.
- Records with history are kept: if fees, payments, attendance, marks, stock moves and so on depend on it, the
  page lists them instead of deleting (use Leave school / not in use for those).

## 0.33.1 — 2026-10-23 — Windows installer fix

Fixed
- First start on Windows stopped with "invalid value for parameter TimeZone: UTC": the Windows PostgreSQL build
  had no time zone files. They are now added from the same PostgreSQL version (16.2).
- The installer stops a running TASEMS database before replacing the program, and a failed start no longer
  leaves the database running.

## 0.33.0 — 2026-10-23 — Windows installer (TASEMS-Setup.exe)

Added
- **TASEMS-Setup.exe** (docs/WINDOWS_INSTALL.md): installs TASEMS on one Windows computer like ordinary software —
  no Rancher Desktop or Docker, no internet. Desktop and Start-menu shortcuts: TASEMS, Make master login, Backup
  data, Stop database, Uninstall. First start asks: demo data or an empty school. Data is kept when updating or
  uninstalling.
- `windows/launcher.py` (starts PostgreSQL on this computer only, prepares the database with the same ordinary app
  role as the real server, runs TASEMS with waitress and opens the browser) and `windows/build_installer.sh`
  (builds the installer on Linux from official Python, PyPI, PostgreSQL and GTK packages).

## 0.32.0 — 2026-10-23 — Offline test copy on an office computer

Added
- **Offline test copy** (docs/OFFLINE_INSTALL.md): TASEMS with its own database on one Windows computer, using
  the free Rancher Desktop; open it on that computer or from other office computers at http://IP:8000. Double-click
  files in `offline\`: start (with demo data, or empty with two-step sign-in), stop, make a master login, back up,
  reset. Keys are made on that computer the first time. Internet is needed only once, to install.
- Setting `LOCAL_NETWORK` for that copy only: plain http on the office network (cookies without https).
- `.dockerignore` (keeps local files, media and secrets out of the image) and `.gitattributes` (Windows line
  endings for .bat files, Linux line endings for .sh files).

Checked: the start script on a fresh PostgreSQL 16 container with the production database role (row-level
security on), demo data loaded, and signing in as demo-network from another address (http://IP:8000).
The image build itself could not run in the development environment (no access to Debian's package servers);
it is the same Dockerfile the demo server builds.

## 0.31.0 — 2026-10-23 — Certificates on Letter paper; TAS reference numbers

Changed
- Leaving and character certificates print on **Letter** size (was A4); the letterhead space stays 50 mm at the
  top and 30 mm at the bottom.
- **Reference numbers** are made automatically as **TAS-<HO or branch initials>-<city code>-0001**: TAS = The Arqam
  Schools; HO for a head office campus, otherwise the initials of the branch's name; FSD for Faisalabad, LHR for
  Lahore. The Samanabad head office campus now gives TAS-HO-FSD-0001 (no city name in it). Two branches with the
  same initials in one city get TAS-GC-FSD and TAS-GC2-FSD. Certificates already issued keep their number.
- Setup → Branches: new "City code" (filled in for Faisalabad and Lahore; head office enters it for other cities)
  and "Head office campus".

## 0.30.2 — 2026-10-23

Fixed
- School leaving certificate: when no leaving date is given, the sentence no longer ends with "to .".

Added
- docs/WHATSAPP_COST_ESTIMATE.md: what one-click WhatsApp sending (vouchers, birthdays, notices) needs and costs.
  Not built; waiting for approval.

## 0.30.1 — 2026-10-23 — Two-step sign-in for the Admin

Changed
- The **Admin** (admissions officer) login now needs two-step sign-in (a code from an authenticator app), like the
  Director and the Accountant, because it receives fees. On the real server each Admin sets it up at the next
  sign-in; the demo server stays without it.

## 0.30.0 — 2026-10-23 — Logins by designation (project lead's table)

Changed
- **Director** (branch owner) can now do everything in the branch, not only see it — including receiving fees,
  approving discounts, fee rates, expenses, payroll and shop.
- **Principal** no longer receives fees or sees fee figures, expenses, accounting or the shop; sees payroll (read
  only) and the **fee defaulters list** only. Staff, Hifz, notices and needs attention stay.
- **Vice Principal / Coordinator** now see the fee defaulters list (nothing else about fees).
- **Accountant** now has payroll in full (salaries, finalise, payslips), the shop in full (items, cancelling
  sales) and cancels expenses and other income.
- **Admin** (admissions officer) can now receive fees.
- Only the Director, the Accountant and the Admin receive fees. Menus, reports and dashboards follow these rights.
- docs/DESIGNATION_PERMISSIONS.md updated to the approved table.

## 0.29.1 — 2026-10-23 — Project lead's answers

Changed
- **Payroll**: a half day now cuts half a day's pay (salary ÷ days in the month ÷ 2); late arrivals are still not
  cut. The per-day rate stays salary ÷ days in that month. Payslips, the payroll page and its Excel show half days.
- **Needs attention**: the starting limits (3 days, 75 percentage, 10 points, 2 months, 3 times) are confirmed.

## 0.29.0 — 2026-10-23 — M13 (free part): students needing attention

Added
- **Needs attention** (Overview menu, and in Reports under Students): students to check on, worked out by plain
  rules from records TASEMS already keeps — no AI, no outside service, no cost:
  - absent several school days in a row (leave does not count);
  - low attendance over the last 30 days (after at least 5 register days);
  - latest exam below the pass mark set in exam setup;
  - marks fell since the previous exam;
  - monthly fee unpaid for several months (only for people who can see fees);
  - Hifz sabaq not ready several times in 14 days (only for people who can see Hifz).
- The limits are on the page and can be changed; the starting values (3 days, 75 percentage, 10 points,
  2 months, 3 times) are suggestions until head office confirms them.
- Each student shows the reasons and the parent's mobile; counts per signal, filter by class and signal,
  Excel and Print. Principals and coordinators see the whole branch; class teachers see their own classes.

The paid AI part of M13 (Claude API) is not started: it needs the project lead's approval and a spending limit
(see AI_COST_ESTIMATE.md).

## 0.28.1 — 2026-10-23 — Hifz: project lead's answers

Changed
- **Para tests** are taken by the Qari or a senior Qari (Hifz teacher login), for any Hifz student of the branch;
  principals and coordinators can still record them, and only they can cancel one.
- **Grades** (Excellent, Good, Average, Weak) stay in English in both languages.
- Hifz completion certificate: not made (skipped by the project lead).

## 0.28.0 — 2026-10-23 — M12: Hifz-e-Quran

Added
- **Hifz** (Academics → Hifz): for each Hifz section, the day's sheet — for every student the Sabaq (para, surah
  and ayaat, lines, mistakes), Sabqi and Manzil (paras revised, mistakes), a grade and remarks; status Heard /
  Not ready / Absent. The para continues from the last lesson; students absent or on leave in the attendance
  register start as absent. Hifz students in regular classes (marked Hifz on their record) are included.
- **Para tests**: principals and coordinators record a para heard in full (passed / to repeat, mistakes); paras
  memorised before joining can be entered once. Passed paras fill a 30-para grid; all 30 = Hifz complete.
- **Hifz record** of each student (also linked from the student's page): paras memorised, current para, days heard,
  not ready, average mistakes, para tests and the month's lessons, with Excel.
- **Hifz progress report** by section and month (Excel and Print), and a Hifz section in Reports.
- **Parents**: a Hifz tab for Hifz children — paras memorised, current para and the last 14 lessons.
- Who: Hifz teachers (Qari) record their own section for the day; principals and coordinators record or correct
  any school day and record para tests; branch owners, regional directors and head office view. Saturday counts
  as a Hifz day, as for attendance. Corrections are recorded in the history.
- Demo: a fictional Hifz section with a Qari login (demo-qari), six boys and three weeks of lessons.

Not deployed (the demo updates automatically when pushed).

## 0.27.0 — 2026-10-22 — M11: shop & stock

Added
- **Shop & stock** (Finance → Shop & stock): each branch's books, uniforms and stationery with category, class,
  barcode, sale price and a reorder level. Stock is a ledger: stock received (with purchase price and note), items
  issued free, count corrections, sales and returns are each one recorded line; stock can never go below zero.
- **Sell** (Finance → Sell): scan a barcode or type the name, set the quantity, then complete the sale as
  **Cash**, **Bank** (which bank) or **Add to the student's fee account** (by admission no.). Cash and bank sales
  are recorded as other income (books and stationery sale / uniform sale), so they appear in the cash & bank book
  and profit & loss; fee-account sales appear on the student's next voucher under Others. Printable receipt.
- **Cancel a sale** (principals, with a reason): the items return to stock and the income or fee charge is
  cancelled; the sale is kept, marked cancelled.
- **Reports**: stock in hand with value, low and out of stock; sales for any dates with cash / bank / fee-account
  totals and totals by item; each item's stock card. All with Excel and Print. A Shop & stock section in Reports.
- Who: principals keep the item list and cancel sales; accountants sell and record stock in / out; branch owners,
  regional directors and head office see stock and sales. A few fictional items added to the demo campus.

Not deployed (the demo updates automatically when pushed).

## 0.26.0 — 2026-10-22 — M10: payroll

Added
- **Payroll** (Staff → Payroll), on the project lead's rules of 22 Oct 2026: every staff member has a fixed monthly
  salary; each day of absence or unpaid leave is cut at salary ÷ days in that month (half days and late arrivals
  are not cut). Someone who joins or leaves during the month is paid for the days on the staff.
- **Salaries and bank details** page (principals); salaries are kept apart from the staff record so only people
  with payroll rights see them; every change is in the history.
- **Finalise the month** (once it is over): payslips keep the figures even if attendance changes later; a month
  can be reopened with a reason. **Payslips** as PDF (two per A4, official logo) and a **bank sheet** in Excel.
- Who: principals set salaries and finalise; accountants, branch owners, regional directors and head office see
  payroll. Fictional salaries added to the demo staff.
- docs/AI_COST_ESTIMATE.md: the paid service the AI features need and an estimate of its cost.

Not deployed (the demo updates automatically when pushed).

## 0.25.0 — 2026-10-22 — M9: accounting

Added
- **Other income** (Expenses → Other income): money received other than fees, with a starter list of income heads
  (forms, books and stationery, uniform, canteen, events, rent, donations, bank profit, sale of old items, other);
  cash or which bank; cancelling keeps the record with a reason.
- **Cash & bank book**: for cash in hand, each of the branch's banks, and online payments not tied to a bank —
  opening balance, each day's fees (one line per day), other income and expenses, running and closing balance,
  for any dates. Principals enter the real opening balance on a day; the book counts forward from it.
- **Profit & loss** for any dates: fees received (cash / bank and online) and other income by head, less expenses
  by head, giving the surplus or deficit. A franchise's royalty on those fees is shown for information.
- **Income and expenses by branch** for head office and regional roles: every branch they look after, with totals.
- All with Excel and Print; also listed in Reports.

Not deployed (the demo updates automatically when pushed).

## 0.24.0 — 2026-10-22 — M8: notices and parent communication

Added
- **Notices** (Overview → Notices): circulars for parents, staff or both; for one branch, every branch of a head
  office, or the whole network (by those who look after it); optionally only for some classes; show-from and
  show-until dates; PDF/photo attachment kept private. Parents see them at the top of the parent portal with a
  "New" mark; staff see staff notices on their dashboard. The sender sees how many people opened each notice; a
  notice can be withdrawn.
- **Messages to parents** without a paid SMS service: choose a message template and who it is for (fee defaulters,
  students absent today, one class, all parents). Each message is filled in from TASEMS (student, class, fees owed,
  months unpaid, branch phone …). Send one by one with a WhatsApp button (the chat opens with the text ready) or
  download an Excel list for the branch's own SMS tool. Nothing is sent automatically; downloads are recorded.
- Four starter templates (fee reminder in Urdu and English, absence in Urdu, general message); head office edits
  them. Numbers and phone numbers stay left-to-right inside Urdu messages.
- **Parent portal as an app**: parents can add it to the phone's home screen; a "no internet" page is shown when
  offline. Children's details are never stored on the phone.

Roles: principals post notices and prepare messages for their branch; head office and network administrators also
post for every branch they look after; network administrators keep the message templates.

Not deployed (the demo updates automatically when pushed).

## 0.23.0 — 2026-10-22 — M7: academic management

Added
- **Subject teachers**: for each section, who teaches each subject (Academics → Timetable → Subject teachers).
- **Timetable**: the branch's bell times (periods and breaks), each class's week (Monday–Friday, and Saturday for
  classes that come on Saturday), each teacher's week and "My timetable" for teachers. A timetable that would put a
  teacher in two classes at the same time is not saved; clashes caused later are listed on the Timetable page.
  Printable.
- **Holiday calendar**: holidays of the session for this branch, or for every branch (head office). Each holiday is
  for students, staff or both. On a students' holiday no attendance register or diary is due; on a staff holiday
  staff are not counted absent. Existing holidays count for both.
- **Date sheet** for each exam (date and time of every paper), printable by class. Dates of a network-wide exam are
  set only by network exam setup, since they print for every branch.
- **Exam slips** (admit cards) with the student's photo, class, roll number and the class's date sheet, four per A4.
- **Award list** for each paper and section (roll no., name, marks entered or blank, signatures), with Excel.

Not deployed (the demo updates automatically when pushed).

## 0.22.0 — 2026-10-22 — M6: reports centre, family vouchers, background printing

Added
- **Reports** (Overview → Reports): for each module the person may open — Students, Attendance, Fees,
  Admissions, Exams, Staff, Expenses — four of today's figures and the list of printable reports.
- New reports: **Class strength** (boys, girls, Hifz per class and section, with totals), **New admissions**
  between two dates, **Monthly attendance by class** (register days, attendance %, absences, leave, late).
  All with Excel and Print.
- **Family vouchers** (Finance → Family vouchers): all children of one father (same CNIC) on one voucher with
  one Voucher ID from the same counter as other vouchers (never repeated). Three copies with barcode, each
  child's own voucher ID and amount, and the family total. Receiving it (family page, Barcode page, search, or
  a JazzCash file) pays each child's own voucher in full; a JazzCash amount that does not match the family total
  is refused rather than split by guesswork. A family whose children's vouchers change gets a new family voucher;
  the old one is marked replaced.
- **Background printing**: printing more than 100 vouchers or family vouchers at once makes the PDF in the
  background; a page shows progress and the download link ("My print jobs"). Only the person who asked can
  download it; files are removed after 7 days. Replaces the old "600 at most" limit.

Not deployed (the demo updates automatically when pushed).

## 0.21.0 — 2026-10-22 — M5: module restyle (lists, print, parent portal)

Added
- **Excel and Print on every list**: Students, Absent students, Vouchers, Defaulters (each student and by family), Fee collection, Royalty (statement and branch), Staff, Expenses, Admission inquiries, Monthly staff sheet. The Excel file holds every row that matches the filters (not only the page on screen), with the school, branch and date on top. Print on a list with several pages prints the whole list.
- Printouts show only the list: menus, filters and buttons are hidden; a line with the branch and the date is printed on top; the DEMO marker stays on demo printouts.

Changed
- Filters look the same everywhere (a filter card, or a compact row for a single date or month).
- Empty lists show the same "nothing here" panel with an icon.
- Fees home: the row of nine buttons is now a grid of quick links with icons ("Generate vouchers", "Barcode" added).
- Parent portal on phones: the top bar fits on one line, fee vouchers are shown as cards (month, Voucher ID, due date, amount, Paid or PDF), no sideways scrolling; the school's phone numbers are shown when no child is linked.

Not deployed (the demo updates automatically when pushed).

## 0.20.0 — 2026-10-22 — Project lead's follow-ups to round 2

Changed
- Fee head "Generator charges" removed (switched off instead if it was already used); AC charges stay. "Gen. Exp." is now named "Generator expenses", as on the school's voucher.
- Leaving and character certificates are printed on the school's letterhead: no logo, school name, border or footer, only the certificate title, with room at the top and bottom of the page.
- Certificate reference numbers: each branch has its own start (Setup → Branches, "reference number start"), e.g. HO-FAISALABAD-FSD-0001 for the head office campus. One series per branch for both certificates, never repeated. Older certificates keep their number with L/C added.

Added
- Expense heads: the usual school list (salaries, rent, utilities, books, exams, labs, IT, furniture, repairs, building, security, advertising, events, sports, refreshments, medical, staff welfare, training, postage, bank charges, taxes, royalty, other). Branch-own heads are not offered for now.
- docs/DESIGNATION_PERMISSIONS.md: the current designation → login role table, for the project lead to mark changes.

Not deployed (the demo updates automatically when pushed).

## 0.19.0 — 2026-10-22 — Project lead's changes, round 2: vouchers

Added
- Vouchers → "Generate vouchers": month, class (All, each class, Hifz Boys, Hifz Girls), section, and tick boxes for the other fees to add.
- Fee heads "Generator charges" and "AC charges" (amounts per branch in Fee rates).
- Receive fee: "Change other fees on this voucher" — change, remove or add other fees; the monthly fee and late fine cannot be changed; the Voucher ID stays the same; changes are recorded in the history.

Changed
- Vouchers no longer have an Arrears column: unpaid months show month by month with their fines.
- Menu "Make vouchers" is now "Generate vouchers".

Not deployed (the demo updates automatically when pushed).

## 0.18.0 — 2026-10-22 — M4: student lifecycle

Added
- Student photo (resized, private) on the profile; profile sections (details, family, brothers and sisters, classes, certificates, history); brothers and sisters by father's CNIC.
- Leave school: withdrawn / left, transferred out or graduated, with fees owed shown first; school leaving certificate and character certificate as numbered A4 PDFs with the official logo.
- Promotion to the next session: copy this year's sections, then class by class promote, keep in the same class, graduate (Class 10) or leave out; nothing changes in the current year.
- Student ID cards (credit-card size, 10 per A4 sheet) for one student or a class/section, with photo and admission-number barcode.
- Defaulters by family (one row per father, children and total owed).

Changed
- The demo server starts even when demo data cannot be loaded (e.g. other students were entered).

Not deployed.

## 0.17.0 — 2026-10-19 — Project lead's changes, batch 4: royalty and expenses

Added
- Royalty: paid, pending and total due for every branch on the royalty statement; each branch's royalty month by month with unpaid royalty carried forward; head office records "Royalty received" with a slip photo; branches see their own royalty.
- Expenses (Finance → Expenses): record an expense with head, amount, what for, paid to, cash or bank, bill photo; month totals by head and cash/bank; net cash today (cash fees received minus cash spent); cancelling keeps the record with a reason.
- Demo: royalty payments for some franchises and a few expenses.

Not deployed (demo updates automatically).

## 0.16.0 — 2026-10-19 — Project lead's changes, batches 1–3: students, attendance, staff, fees

Changed
- Students list: separate Class and Section columns, Father name column, order Admission no → Name → Father name → Class → Section → Parent mobile → Status; Class then Section filters; search also by father name; "Add a student" and "Import from Excel" at the top; status "Withdrawn / Left".
- Admission numbers: numbers only, next number filled in automatically.
- Add/Edit student: student email, current and permanent address; Class → Section (only that class's sections) → Subject group (Biology/Computer, Pre-9th to 10th); roll number optional; Family details for father (name, mobile, email, occupation, organisation), mother and guardian (with relationship); Reference and Notes; father CNIC required.
- No Urdu entry boxes in any form (students, Setup, users); the Excel template no longer has Urdu columns.
- Setup offers the usual section names (Rose, Jasmine, Daisy, Pansy, Tulip); the demo uses them, and older demos are updated on their next start.

- Admission inquiries: menu renamed, "Add inquiry" at the top, notes labelled "Description".
- Attendance: Class, Section, Present, Absent, Leave, Register order; absent students by class and section, with father's and mother's mobiles.
- Staff: "Add staff member" and "Import staff from Excel" at the top; father name required, separate husband name, present and permanent address, designation from a fixed list (Director … Lawyer), CV upload (JPG/PDF, private).
- Fees: Cash or Bank with each branch's own banks (Setup); who received each payment shown everywhere; today's total with cash per person and each bank on the Fees page, Daily collection and the dashboard; Daily collection columns Date → Voucher ID → Student → Father → Method → Received by; Finance → Barcode quick receive by Voucher ID; optional receipt photo on a payment (private).
- Discounts: head office's list of discounts, chosen on the admission form; 100% discounts wait for approval.

Fixed
- The Father CNIC box cut off a CNIC typed with dashes at 13 characters.

Not deployed (demo updates automatically). 201 automated tests.

## 0.15.0 — 2026-10-19 — Settings and branch management (Phase 4, M3)

Added
- Setup area (/setup/), shown to people who may change setup: classes and sections (class teacher, boys/girls group, campus, capacity), campuses, fee rates per class from a chosen month, voucher and bank settings, branches and regions, academic sessions with "Make current".
- Users and roles: search staff logins, add a login with its first role, give and end roles, reset a password, switch a login off and on. New and reset passwords are random, shown once and never stored in the history.
- My password: every staff member can change their own password from the top bar.
- Access rule (D-066): roles can be given only inside your own area; roles that manage logins, structure or the audit log only by someone who holds those powers there; nobody changes their own access; superusers are protected.
- Urdu for all new text and clear labels on every setup form. 17 setup tests (194 in total).

Changed
- Settings menu: "Setup" opens the new screens; the admin site is now "Advanced setup" (staff accounts only).

Not deployed.

## 0.14.0 — 2026-10-19 — Role dashboards (Phase 4, M2)

Added
- The home page is now a dashboard built from what each person may see: quick actions; class teachers see today's register and diary for each of their classes (with one-press links) and students absent three or more days in a row; principals see today's attendance with a class-wise table and a 14-day chart, this month's fees (billed, received, % collected, owed, received today) with a daily chart and payment methods, admissions and student records; head office and anyone with several branches see network totals, a 14-day attendance chart, a branch table with attendance and fee-collection meters, filters by head office and region, five orderings and the royalty due this month; staff with a login see their own attendance this month.
- "Hide amounts" switch on money figures, remembered on each browser.
- Charts drawn on the server (no chart library): one series in the brand colour, value on hover and keyboard focus, and a table view under each chart.
- Urdu for all dashboard text. 12 dashboard tests (177 in total).

Changed
- Teacher's home: the register link reads "Change register" once today's register is taken.

Not deployed.

## 0.13.0 — 2026-10-17 — Design system (Phase 1: UI/UX foundation)

Added
- One organised stylesheet with design tokens (logo colours, spacing, type scale, shapes) and shared components: page header, buttons (primary, secondary, quiet, danger, small, busy, disabled), cards, KPI figures, tables with totals, filter bars, form fields (required mark, error state), badges, messages, callouts, empty states, tabs, pagination. Every existing screen picks them up without changes to its address or behaviour.
- Confirmation dialog before cancelling a voucher or charge, reversing a payment, cancelling approved leave or withdrawing a leave request (the same button and values are sent after "Yes, continue"; works without JavaScript as before).
- Every form that saves shows "busy" after the first press and ignores further presses, so a payment cannot be saved twice.
- Student search in the top bar (opens the student list with the same search); running academic session at the foot of the sidebar.
- Living style guide at /design-system/ (staff accounts) and docs/DESIGN_SYSTEM.md.
- Urdu for all new text. 4 more automated tests (165 in total).

Fixed
- In Urdu, the attendance register's script stopped because a translation contains quotation marks: live counts and the draft kept on the phone did not work. Strings in scripts are now escaped (with a test).
- Branch name in the top bar is cut from the correct end in Urdu.

Not deployed.

## 0.12.0 — 2026-10-17 — New staff screen frame and official colours (Phase 4, M1)

Added
- Collapsible left sidebar with grouped menu (Overview, Students, Academics, Finance, Staff, Settings) and icons; it remembers being collapsed, slides in on phones, and mirrors for Urdu. Shows only pages the person may open, including pages that were reachable only from inside a module (absent students, admissions report, vouchers, defaulters, daily collection, discounts, staff attendance, monthly sheet, leave).
- Top bar with a searchable branch picker grouped by head office (type to filter; built for 350+ branches; works without JavaScript), language switch, signed-in user and sign out.
- Official colours taken from the logo: blue #3E4095 and red #ED3237 (D-061); status colours kept separate; all text colours pass WCAG AA contrast.
- Local Lucide icon sprite (ISC licence, 36 icons, ~11 KB); no outside services.
- 12 automated tests (161 in total): every menu item opens for every demo role, the branch picker, and the hidden actions below.

Fixed
- Buttons that led to a "Forbidden" page are no longer shown: "Remarks for result cards" and "Enter teacher ratings" for sections the person may not change, "Receive" on fee vouchers for people who do not take payments, and "Take register" on the home screen on days the class does not attend.

Not deployed.

## 0.11.0 — 2026-10-17 — Demo server

Added
- `manage.py seed_demo`: fictional demo data (classes, students, parents, staff, attendance, diary, Mid-Term marks, fees, staff punches, inquiries) and demo logins for every role; refuses a database with real students.
- DEMO_MODE: no two-step sign-in, "DEMO" bar on every page; `check_security` fails while it is on.
- render.yaml for a one-click demo on Render.com; docs/DEMO.md with logins and what to try.
- Docker image: listens on $PORT, media folder writable by the app user.
- 149 automated tests.

Not deployed.

## 0.10.2 — 2026-10-17 — Import from the previous software

Added
- Student import accepts the previous software's "Student Data" PDF report as it is, besides the Excel template.
- New import columns: Other Mobile, Father Occupation, Monthly Fee; Admission Date optional (session start used, shown before import).
- "Agreed fee" special discount type: the student pays exactly this monthly fee; carried over from the old software on import.
- 147 automated tests.

Not deployed.

## 0.10.1 — 2026-10-17 — Official logo

Added
- The official The Arqam Schools logo on fee vouchers (all three copies and the back), result cards, daily diaries, staff and parent sign-in pages, the top bar and the browser tab icon. Used exactly as provided.

Not deployed.

## 0.10.0 — 2026-10-16 — Milestone 3c: Admissions

Added
- Inquiry form (only the essentials required), from any source; follow-up person and next follow-up date.
- Pipeline: due today, open, all; filters by class, source, status, "only mine"; campus visits today.
- Inquiry page: call and WhatsApp buttons (ready message, opens the parent's chat), siblings at school and earlier inquiries by mobile number, follow-up with status change, full history.
- Admit: student record made from the inquiry, then straight to the admission fee voucher.
- Report by source, class, status and reasons for not joining; Excel download.
- Row-level security on admissions tables; Urdu; 146 automated tests.

Not deployed.

## 0.9.0 — 2026-10-16 — Parent portal

Added
- Parent sign-in with mobile number and password; lockout after repeated failures.
- First-time set-up and password reset with a one-time code printed by the school (one family or a whole class).
- Each child: daily diary (image and PDF), monthly attendance, fee balance, vouchers (PDF) and payments, published result cards (PDF).
- Parents see only their own children, in any branch; staff screens refuse them.
- English and Urdu, phone-sized; 140 automated tests.

Not deployed.

## 0.8.1 — 2026-10-16 — Staff: confirmed timings and unpaid leave

Changed
- Samanabad staff duty time 07:45–13:45, Monday to Saturday (seeded; editable in Setup).
- Leave has no fixed allowance and is unpaid; the monthly sheet and its Excel show "unpaid days" (absent + unpaid leave) for salary deduction.

Not deployed.

## 0.8.0 — 2026-10-16 — Milestone 3a: Staff (HR) and staff attendance

Added
- Staff register: add, edit, search; staff list import from Excel with row-by-row checks.
- Attendance machine file import (Excel, CSV, or the machine's .dat/.txt log), matched by machine ID; the same file imported twice adds nothing.
- Daily status per person: present, late, half day, absent, on leave, holiday, off day — from per-branch duty time, grace minutes and half-day time.
- Principal corrections with a reason, kept and audited; daily and monthly views; monthly Excel for payroll.
- Leave requests (by the person or the principal), approval by someone else, balances per session; "My attendance" for staff with a login.
- Row-level security on staff tables; Urdu translations; 133 automated tests.

Fixed
- Father's CNIC typed with dashes (33100-1234567-1) was refused on the student form.

Not deployed.

## 0.7.1 — 2026-10-16 — Fees: confirmed rules and JazzCash files

Changed
- Royalty is 8% of all fees received in the month (confirmed).
- Re-admission column removed from the voucher (there is no re-admission fee).

Added
- Voucher list for JazzCash: unpaid vouchers of a month as an Excel file.
- Payments from a file: JazzCash's (or a bank's) paid list imported by Voucher ID; every row checked first (unknown or cancelled vouchers, repeats, already recorded), then recorded with the normal rules.
- 121 automated tests.

Not deployed.

## 0.7.0 — 2026-10-16 — Milestone 2b: Fees

Added
- Fee heads matching the school's voucher; per-branch fee rates by class with start dates; Samanabad fees seeded as confirmed.
- Father's name and CNIC on the student record and Excel import; brothers and sisters recognised by CNIC for the sibling fee.
- Monthly vouchers for the whole branch or chosen classes, with a check before anything is made; annual charges in April, summer vacation work in July; students already billed are skipped.
- Single-student vouchers: admission, registration, annual or other charges, several months together.
- Unpaid balance carried to the next voucher with the Rs 200 late fine once per late voucher; due date the 10th or the day made.
- Printed voucher: A4 with School, Bank and Student copies, barcode, bank details from Setup, and the Fee Payment Options back page (English and Urdu).
- Receive payment by scanning or typing the Voucher ID: cash, bank deposit, transfer, JazzCash, Alfa app; transaction ID required for non-cash; receipt; reversal with reason.
- Student fee account, special discounts with approval by someone else, defaulters list, daily collection, royalty statement for head office.
- Row-level security on fee tables; 119 automated tests.

Not deployed.

## 0.6.0 — 2026-10-16 — Milestone 2a: Examinations and results

Added
- Approved result pattern stored as data: Final 50, Mid-Term 25, Attendance 5 (automatic), Discipline 5, Neatness 5, Summer vacation work 5, Class work & homework 5.
- Exams (network-wide or per branch) with papers per class and subject, each with its own total.
- Marks entry per paper and section: half marks, absent / absent with leave, checks against the paper total, nothing saved until all values are valid; corrections audited.
- Teacher ratings screen for discipline (once per student) and neatness, summer work, class work (per subject).
- Results per section: percentage, grade, pass, positions (1st–3rd), and exactly what is still missing per student.
- Mid-Term progress report and annual result card: one A4 page per student, PDF for a student or the whole section; class teacher and principal remarks.
- Row-level security on marks, ratings and remarks.
- 92 automated tests.

Not deployed.

## 0.5.0 — 2026-10-16 — Milestone 1f: Pilot hardening and head office view

Added
- PostgreSQL row-level security on every branch-owned table; each signed-in request is limited to the user's branches inside the database too.
- `manage.py check_security` for go-live (database role, row-level security, DEBUG, keys, HTTPS settings).
- Fonts served from TASEMS itself as small WOFF2 files; no outside font service.
- Head office home: today's registers taken and diaries published, per branch, with unfinished branches first.
- `/healthz` for uptime monitoring.
- Production setup: Docker Compose with Caddy (automatic HTTPS), ordinary `tasems_app` database role, WhiteNoise static files, only logo files publicly served.
- Encrypted nightly backup script and restore-drill script; deployment guide.
- Uploaded Excel files older than a day are removed automatically.
- 79 automated tests.

Not deployed.

## 0.4.0 — 2026-10-16 — Milestone 1d: Daily Diary

Added
- Daily Learning Overview per section and school day, matching the school's current diary layout.
- In Class Learning and Home Learning Tasks per subject, with deadline defaulting to the next school day of that class.
- Subjects with nothing in a part of the diary are left out of that part; Urdu text detected and set right-to-left in Nastaliq.
- Draft and publish; class teacher writes own sections (today and up to 7 days ahead); principal and coordinator any day.
- Theme of the week, week number and quote: network-wide from head office, or per branch.
- One-page A4 PDF and a 1080-px-wide image for WhatsApp; fonts bundled with the system.
- Subjects of the Class 4 diary seeded; other classes' subjects entered by head office.
- 73 automated tests.

Not deployed.

## 0.3.0 — 2026-10-16 — Milestone 1c: Student attendance

Added
- Daily register per section (once a day): present by default; absent, leave and late with an optional note.
- Who can mark: class teacher for own sections, today only; principal and academic coordinator for any section and any past day of the session. Corrections are written to the audit log student by student.
- Draft kept on the phone if the connection drops; restored when the page is opened again.
- Absent students page with parent mobile (tap to call) and students absent 3 or more days in a row; printable.
- Today page: registers taken, attendance %, absent and leave counts, my classes; head office branch summary.
- 60 automated tests.

Not deployed.

## 0.2.0 — 2026-10-16 — Milestone 1b: Staff access and student register

Added
- Sign-in page (username or mobile number), lockout after 5 failed attempts in 15 minutes.
- Two-step sign-in for privileged roles: authenticator app (QR set-up), encrypted keys, codes cannot be reused, 8 one-time backup codes. Admin site uses the same sign-in.
- English and Urdu interface (Urdu right-to-left, Nastaliq font); language follows each user's preference.
- Branch switcher for head office and regional staff.
- Home screen: active students, Hifz students, missing parent contacts, unplaced students, students by stage, my classes, branch table for head office.
- Student register: search by name, admission number or parent mobile; filters by class, section, status; add and edit with class and primary contact; siblings share a parent contact; record history.
- Excel import: template download, row-by-row problem report, all-or-nothing save, sections created automatically (boys/girls from Class 6).
- 49 automated tests.

Not deployed.

## 0.1.0 — 2026-10-16 — Milestone 1a: Foundation

Added
- Django 5.2 project with PostgreSQL, environment-based settings, English/Urdu language setup, Pakistan time zone.
- Organisation: head offices, regions, branches (ownership and royalty %), academic sessions.
- Accounts: custom user, roles, scoped role assignments, role-based permission backend.
- Branch isolation helpers (`for_user`, `has_branch_perm`, scoped admin).
- Academics: class levels, subjects, curriculum mapping, sections.
- People: students, guardians, student–guardian links, enrolments.
- Append-only audit log.
- `seed_tasems` command (confirmed facts only): 15 class levels incl. Prep and Pre-9.
- Boys/girls separation from Class 6: section gender group and enrolment check.
- Campus (building) under Branch for separate boys/girls buildings; sections can be placed in a campus.
- 27 automated tests; GitHub Actions CI (lint, checks, migrations, tests); Dockerfile and docker-compose.

Not deployed.
