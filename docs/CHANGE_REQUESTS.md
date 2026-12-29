# Change requests from the project lead (19 Oct 2026)

Collected one by one; the lead said "implement" on 19 Oct 2026. Worked in four batches (see the end).

Defaults used where a question was still open (the lead can change any of them):
Father CNIC required · father occupation optional · roll number optional, first in the class block ·
heading "Family details" · no second father mobile · item 5 order used for both list and filters ·
"Received by" as its own column · JazzCash is an entry in the Bank list · special discounts apply at once,
100% discounts need approval · Coordinator kept after Vice Principal · "Lawyer" added as heard.

## Students list (branch portal, e.g. Demo Branch FSD-1)
1. Class and Section are separate fields/columns: Class first, then Section (section = sub-group of a class). Never written together like "Class 4-A".
2. Standard section names per class: Rose, Jasmine, Daisy, Pansy, Tulip (e.g. Play Group has these 5).
3. Status filter: rename "Withdrawn" to "Withdrawn / Left". Active, Transferred out, Graduated are fine.
4. Admission number: plain number only (no letters, no dashes), generated automatically in sequence. Old system uses 4-digit numbers, e.g. 4256, 3661.
5. Order of columns/filters: Admission no → Name → Father name → Class → Section → Parent mobile → Status.
   (Message ended at "Parent mobile" — may continue.)

## Students → Add student
6. "Add student" button at the top of the Students page, above the search, prominent. ("Show students" button below is fine.)
7. Remove ALL Urdu data entry everywhere: no Urdu name fields at all (e.g. "Full name (Urdu)", "Parent/guardian name (Urdu)"). No data typed in Urdu.
8. Fields OK as they are: Admission no, First name, Last name, Gender, Date of birth, Admission date, B-Form number.
9. Father CNIC is required.
10. Class and Section as two separate fields (sections Rose, Jasmine, Daisy, Pansy, Tulip).
11. Roll number: keep for now; decide later.
12. Contacts section with three groups:
    - Father name, Father mobile / WhatsApp
    - Mother name, Mother mobile / WhatsApp
    - Guardian name, Guardian mobile / WhatsApp, Relationship (free text, e.g. uncle, aunt — not a fixed list)
    Required: only father name and father mobile.
    (Unclear: "इसके आगे ऑप्शन दें 2 … फादर मोबाइल" — maybe a second number for father? To confirm.)

## Add student — more (message 3)
13. Student information: add Current address and Permanent address.
14. Class section of the form: Class → Section → Subject group (only for Pre-9th, 9th, 10th: Biology or Computer).
15. Roll number: optional; "bring it first" (position to confirm: top of class part or top of form).
16. Rename "Primary contact" heading to "Contact details" or "Family details".
17. Family details layout (each person on its own row):
    - Father: Name, Mobile/WhatsApp, Occupation, Organisation (occupation "zaroori" — required? to confirm)
    - Mother: Name, Mobile/WhatsApp, Occupation, Organisation
    - Guardian: Name, Mobile/WhatsApp, Relationship (free text), Occupation (organisation can be left out for guardian)

## Add student — more (message 4)
18. Email: father's email, and also an email in student information.
19. At the end of the form (above Save): two free-text fields "Reference" and "Notes".
20. Fee information inside Add student: what this child's fee will be — full fee, sibling discount, or a special discount, and the resulting fee amount. Set here, at admission.

## Admissions (inquiries)
21. Menu item "Admissions" is really inquiries → rename to "Admission Inquiries" (wording to confirm).
22. Must have an "Add inquiry" option there. Inquiry fields: Class, Person name, Contact number, Description, Source (where they came from: social media, where they got the number, etc.).
    (Note for processing: an "Add inquiry" form with source already exists for principal/admissions officer; the demo-network login cannot add, so the button is hidden there.)
23. Admissions report (inquiries from a date, how many admitted, how many not converted): review later.

## Attendance
24. Attendance page table order: Class → Section → Present → Absent → Leave → Register (class and section as separate columns; class teacher column currently also there).
25. Absent students: filter/group by class and by section.
26. Absent students list: instead of one "Parent mobile", show Father mobile and Mother mobile (both), then Note.
(Lead asked how attendance works — explained: teacher marks on mobile, shows here at once, absent list built from it. They said that is fine.)

## Finance — Barcode / quick receive
27. Finance menu: first item "Barcode" (quick receive). One bar at the top: type or scan Voucher ID (e.g. 800001) → choose date (today by default; calendar for yesterday/any past date) → choose where the money came: Cash, Askari Bank, Bank Alfalah, JazzCash, other banks/options → "Pay" → voucher marked paid. All on one screen, fast.
    (Note for processing: the Fees page already has a "scan or type voucher number" box that opens a receive screen with date and method; methods today are generic — Cash at school, Deposited at bank, Bank transfer, JazzCash, Alfa app, Other — no named banks like Askari. Request = own menu item + one-screen flow + named bank accounts list.)

## Finance — who received the fee
28. VERY IMPORTANT: every payment shows who received it (name of the login: admin or accountant). Shown wherever payments are listed/received.
29. Fees page summary figures (Billed for month, Received in month, Vouchers paid, Owed by students) are fine. Add a DAILY block above/with them: defaults to today (date selectable): total received today, and a breakdown per person who received (e.g. A: Rs X, B: Rs Y). Per-person breakdown needed for daily only, not monthly.
    (Note: TASEMS stores received_by on every payment; the separate "Daily collection" page already has a "By person receiving" table, but the payments list there has no "Received by" column and the Fees page has no daily block.)

## Finance — Daily collection page
30. Payments table columns, in this order: Date → Voucher ID → Student name → Father name → Method → Received by (in brackets after the method, a separate column, or in Reference — wording to confirm). Remove "Receipt number" column (Voucher ID is the key).
31. Payment methods grouped:
    - Cash at school (+ who received it)
    - Online: Askari Bank, Bank Alfalah, JazzCash (three options)

## Finance — Discounts
32. Sibling discount automatic: first child full fee (e.g. 4,300); a brother/sister with the same father CNIC automatically gets the sibling fee (e.g. 4,000).
    (Note: sibling rate by father CNIC already exists in fee rates — check it is applied automatically and visible at admission.)
33. Discount types that head office defines itself (a list in Setup), chosen on the admission form:
    - 10%, 20%, 30%, 50%, 60% off
    - Scholarship: 100% waived
    - Staff child: 50% off
    - Staff child: 100% off
    - (more can be added later)
    At admission: if sibling → applied automatically; otherwise choose a discount type from the list.

## Staff
34. Staff page: "Add staff member" and "Import staff from Excel" buttons at the top (e.g. top right, wherever the design fits best).
35. Add staff form:
    - Attach CV (JPG or PDF)
    - Employee code, Full name; REMOVE "Full name (Urdu)"
    - Father name (required, always) — not "Father/Husband name"; separate optional "Husband name"
    - CNIC, Date of birth, Mobile, Other phone, Email
    - Two addresses: Permanent address and Present address
    - Designation: very important — fixed list, and logins/permissions follow the designation.
36. Designations (in this order; each gets its own access level):
    Director (full access to the branch) → Principal → Vice Principal → Coordinator (more access than teachers) → Accountant → Admin →
    Senior Teacher → Junior Teacher → Qari → Guard → Aapa → Janitorial staff → Office boy → Helping staff / Other (open-ended) → Lawyer(?)
    (Coordinator was in the first listing but not the second; "Lawyer" heard as लॉयर — to confirm.)
37. Staff form rest is fine: Staff type (Teacher, Qari, Administration, Office, Board/support staff), Campus, Qualification, Joining date, Notes.
38. Staff attendance: review later, once machine attendance is running. Monthly sheet → payroll is built from the monthly sheet.

## Finance — Expenses (new)
39. Branch expenses with a full accounting cycle: record each expense, who made/approved it, where the money came from (cash in hand, bank account, etc.).
    (Note: this is roadmap M9 Accounting — expenses, other income, cash/bank book, branch P&L, head-office consolidation — already approved; may be moved earlier.)

## Finance — Royalty (payments and balance)
40. Royalty ledger per branch, per month: royalty due (calculated as now) → royalty paid to head office → pending. Pending carries forward and adds up month to month, with a running "Total due".
    Example: month 1 due 100,000, paid 50,000 → pending 50,000; month 2 due 20,000, paid 10,000 → pending 10,000; total due 60,000.
41. Shown in both places: the branch sees its own royalty (due, paid, pending, total due); head office sees all branches.
42. Head office has a "Royalty received" section to enter payments from a branch (amount, date) with an attachment (image of the deposit slip / proof).
43. Fee payment attachment: when receiving a fee (especially bank / JazzCash / online), optional attachment (image of the receipt/screenshot) can be added to that payment.

## Campus dashboard (Overview)
44. Existing figures fine (Active students, Registers taken today, Attendance, Diary, Fee received this month, Fee collection %). ADD: total fee received TODAY.
    Clicking it opens today's breakdown: cash (and which person received how much), JazzCash, Bank Alfalah, Askari Bank, other banks.
45. Fee collection methods defined in Settings per branch: Cash, and the branch's own online channels/banks (JazzCash, Alfalah, Askari, UBL, HBL, ...). Branch can add its own bank. (Answers the earlier question: list is per branch, editable.)
46. Simplify fee collection methods to TWO: Cash or Bank.
    - Cash → shows the receiving login's designation and name.
    - Bank → which bank (from the branch's own list in Settings: Askari, Alfalah, UBL, HBL, ... ; JazzCash presumably an entry in this list — to confirm).
    (Supersedes the method lists in items 27, 31, 45.)

## Progress
| Batch | Items | Status |
| --- | --- | --- |
| 1 — Students | 1–19 (fee at admission → batch 3) | Done 19 Oct 2026 |
| 2 — Inquiries, attendance, staff | 21–26, 34–38 | Done 19 Oct 2026 (designation → login permissions: table to approve) |
| 3 — Fees | 20, 27–33, 43–46 | Done 19 Oct 2026 |
| 4 — Royalty, expenses | 39–42 | Done 19 Oct 2026 (expenses = first part of M9 Accounting; cash/bank book and P&L follow) |

# Round 2 (from 22 Oct 2026) — approved for processing ("ہاں فائنل ہے، اب سب بنا دیں") and built 22 Oct 2026

## Vouchers — Generate vouchers
R2-1. "Generate vouchers" option inside Vouchers. Screen: Month (e.g. October) → Class (All classes, each class, then Hifz Boys and Hifz Girls) → Section (All sections or one section).
R2-2. Below that, the voucher contents (fee heads) are listed with tick boxes, to choose what to add this time: e.g. summer vacation fee, AC charges, annual charges, and every other fee head.
R2-3. Generating gives each voucher a unique Voucher ID that never repeats. Admission numbers are also unique and cannot be created twice.
   (Note for processing: "Make vouchers" exists under Finance (needs voucher permission; not shown to demo-network) with month range, due date and a multi-select of sections; voucher numbers are already unique across the network and admission numbers unique per branch. Request = inside Vouchers, Class → Section dropdowns with Hifz Boys/Girls, and fee-head tick boxes.)

## Vouchers — heads, arrears month by month, editing at receipt (22 Oct 2026)
R2-4. New fee head "AC charges", placed next to "Generator charges".
   (Note: TASEMS has no "Generator charges" head yet — heads today: Admission, Registration, Monthly fee, Annual, Summer vacation work, General expenses, Other charges, Late fine. Add both.)
R2-5. Remove the "Arrears" column from vouchers. Unpaid amounts show under their own month: e.g. if October is unpaid, the October row shows October's amounts.
R2-6. When a new month's voucher is made, all earlier unpaid months come on it month by month (Oct + Nov, or 3–5 months), with their fines — one combined voucher.
R2-7. Edit a voucher when receiving payment (from Pay / Vouchers): the person receiving can change Other charges, AC charges, Summer vacation, Annual charges etc. (add or reduce), and the amount paid — but NOT the monthly (tuition) fee. The Voucher ID stays the same after editing.
   (Note for processing: today unpaid vouchers are "carried to a newer voucher" (superseded) and earlier dues appear as one Arrears figure; partial payments are allowed per branch setting. Editing must be recorded in the history with who changed what.)

## Round 2 — how it was built (22 Oct 2026)
| Item | Where | Notes |
|---|---|---|
| R2-1 | Vouchers → "Generate vouchers" (also in the Finance menu) | Month (and optional "until month"), due date, Class (All classes, each class, Hifz Boys, Hifz Girls), Section (All or one). Hifz Boys/Girls also filter by the student's gender, because Hifz sections are often mixed. |
| R2-2 | Same screen, "Add these fees as well" | Tick boxes for every fee head except the monthly fee (always added), the late fine (automatic) and admission/registration (one student's voucher). Annual is pre-ticked in April and Summer vacation in its months, but only ticked fees are added. A ticked fee with no amount set for the branch is warned about on the check step. |
| R2-3 | — | Voucher IDs come from one network-wide counter (never repeated, tested); admission numbers stay unique per branch. |
| R2-4 | Fee heads | "Generator charges" and "AC charges" added (after Summer vacation work). **Default:** their amounts are set per branch in Setup → Fee rates and vouchers, and they are added only when ticked. |
| R2-5 / R2-6 | Voucher print | No Arrears column. Each unpaid month has its own row (fines in that month's row); with more than 3 months the oldest share one row so all three copies fit on the page. An advance shows as "Advance paid". |
| R2-7 | Receive fee page → "Change other fees on this voucher" | Change, remove (0) or add other fees (Other, AC, Generator, Summer vacation, Annual…) on the student's newest voucher. The monthly fee and the late fine are shown as fixed and refused by the server. The Voucher ID stays the same; the amount on the voucher is recalculated; every change is in the history (who, which fee, from → to). The amount received was already editable when the branch allows part payments. |

## Round 2 follow-ups (22 Oct 2026) — built the same day
- R2-8. Remove "Generator charges"; keep "AC charges". The generator is already billed as "Gen. Exp." (now named "Generator expenses").
- R2-9. Current designation → login permissions table, for the lead to mark changes: `docs/DESIGNATION_PERMISSIONS.md`.
- R2-10. Add the usual school expense heads; no branch-own heads for now.
- R2-11. Certificates print on the letterhead: remove the logo and school heading, keep only the title.
- R2-12. Certificate reference number = branch start + unique number, e.g. HO-FAISALABAD-FSD-0001. Each branch's start is different and is set in Setup → Branches. Only the head office campus was given by the lead; other branches use their branch code until head office fills it in.
- Asked: the cost of a private test server (answered in chat; nothing bought).

## Round 3 (28 Oct 2026) — built on 28 Oct 2026 (Windows installer v6)
The lead listed the changes one by one and said "haan ji, ab kar do" the same day; all built together
(CHANGELOG 0.36.0, D-090). R3-11 was withdrawn.

### Setup → Classes and sections
- R3-1. The sections table shows the class and section together in one "Section" column. Split it into separate
  columns: **Class** | **Section** | **Boys / Girls** | **Campus** (then class teacher, students, capacity as now).
- R3-2. **Campus is required** for every section (marked with *).
  How campuses work in the branches (for information): Play Group to Class 5, boys and girls both study in the
  girls' campus; from then on boys move to the boys' campus and girls stay in the girls' campus.
- R3-3. In the Boys / Girls column, write **"Boys and Girls"** with a capital G (now "Boys and girls"), as the
  branches already use it.

### Students → Add / Edit student
- R3-4. Remove the **"Father email"** field from the Contacts part of the Add student and Edit student forms.
  The **"Email"** field higher up on the form stays and is the one email for the student.

### Campus lists everywhere
- R3-5. Wherever a campus is chosen from a list (Setup → Classes and sections → Edit, and every other place that
  asks for a campus), the list shows **only the campus name**, not the school and branch in front of it
  (now e.g. "The Arqam Schools — Samanabad Campus (Head Office) — Boys Campus").
  Order: **Girls Campus first, then Boys Campus**.

### Students list — parent mobiles
- R3-6. The **Parent mobile** column shows **both** the father's and the mother's mobile.

### Parent Tree slip (from the old software) — photos in `docs/reference/parent-tree/`
Used to call children out of class: when a father comes to take his children early, the office prints a slip
with the child and all brothers and sisters, and the children are called with it.
- R3-7. **Where:**
  - Students list: a new **Parent Tree** column after Status, with a small printer icon on every row.
  - Student page: a small Parent Tree icon next to the student's name, and a **Parent Tree** button after
    "Edit student" (with Delete, Fees, ID card…).
  - One click prints straight away (the old software asked "Are you really want to print Parent Child Tree?"
    with Confirm / Cancel; the lead asked for a simple click).
- R3-8. **The slip** (copy of the old one):
  - Logo, **THE ARQAM SCHOOLS**, Sanora Colony Samanabad Faisalabad, (041-2660265, 041-2406479).
  - Title **Parent Tree**; **Parent Name** (father) and the **date and time** of printing.
  - Table: **Campus** (Girls / Boys) | **Comp. Code** (admission no) | **Student Name** | **Class** | **Section**,
    one row for the child and each brother / sister.
  - Footer "Thank you" (the old slip says "Thanks you").
- R3-9. **Printer:** SPEEDX SPEED-X 400UL thermal receipt printer, **80 mm** paper, USB + LAN, ESC/POS.
  The slip is laid out for 80 mm roll paper.
- Decided by the lead (28 Oct 2026):
  - Brothers and sisters are **always** found by the **father's CNIC**; every current brother and sister is on
    the slip.
  - Only **current (present) students** are on the slip; those who left school are not.
  - A Parent Tree can be printed **only for a current student**; for a student who has left, the option is not
    shown.
  - The address and phones on the slip come from the branch's own details (R3-10).

### Setup → branch contact details and banks (used on slips, vouchers and wherever needed)
- R3-10. Each branch has its own **Address**, **Phone 1**, **Phone 2**, **Mobile 1**, **Mobile 2**, entered in
  Setup. These print wherever the school's contact is shown (Parent Tree slip, vouchers, …) instead of fixed text.
- R3-11. ~~Several banks on the voucher~~ — **withdrawn by the lead (28 Oct 2026):** the voucher keeps showing
  **one bank**, as now (Setup → Fee settings). Nothing to change.

### Class names (added while building, 28 Oct 2026)
- R3-12. Class names in words, without the word "Class": Play Group, Nursery, Prep (unchanged), then **One, Two,
  Three, Four, Five, Six, Seven, Eight, Pre-Nine, Nine, Ten** (capital first letter). Hifz-e-Quran unchanged.
  Everywhere a class is shown. Excel import still accepts the old names (Class 1 … Class 10, Pre-9) and numbers.
- R3-13 (28 Oct 2026). The printer is on **LAN** (not USB). Parent Tree must print **straight away — no new window,
  no print window**. Built: TASEMS sends the slip to the printer's network address (Setup → Branches).
- R3-14 (28 Oct 2026). The printer's IP could not be found (self-test did not work, no official SPEEDX driver
  online). Built: Setup → Receipt printer finds it on the network, prints a test slip and saves it (v8).

## Round 4 (30 Oct 2026) — built 30 Oct 2026 (Windows installer v10)
- R4-1. **Events & Tickets** (name to confirm): school events such as Eid Milan party, Summer Gala, trips, farewell.
  - Set up an event: name, type, date, which classes (from–to), ticket price per class.
  - Sell tickets at the office **without a voucher**; cash at first (other payment ways kept possible).
    "Received by" = the login that took the money, by name.
  - Receipt printed on the same receipt printer as Parent Tree, given to the parent.
  - Event expenses; tickets sold and money collected per class; profit or loss of the event.
  - Its **own account**, not linked to school fees or the school's accounts.
- R4-2. Parent Tree slip shows the **name of the person (login) who printed it**.
- Decided by the lead: name **Events & Tickets**; student ticket **plus extra tickets** for parents/guests; Director
  and Principal make events, Director/Accountant/Admin take the money; **refunds allowed** with a reason.

## Round 5 (31 Oct 2026) — built 31 Oct 2026 (Windows installer v11, CHANGELOG 0.40.0, D-093)

### Students → search and filters
- R5-1. Student search also finds by **mobile number** — the father's, mother's or guardian's, any of them — and
  by **CNIC** (father CNIC, and the student's B-Form). Every student with that mobile number is shown.
  (Today: admission no., name, father name; mobile only partly.)
- R5-2. Filters: Class, Section, then a new **Campus** filter (Boys Campus / Girls Campus — choose one), then
  Status.

### Events & Tickets
- R5-3. Events list: the **whole row** of an event opens it (click anywhere on the row), not only its name.
- R5-4. Sell tickets: the same search as Students (R5-1) — student name, father name, admission no., **any mobile
  number** (father, mother, guardian), **CNIC / B-Form** — plus filters **Class, Section, Campus**, so a whole class
  (or section, or campus) can be listed at once. From that list the office sells tickets one student after another
  (each sale prints its receipt and the list stays, showing who already has a ticket).
- R5-5. Sell tickets → "Your last receipts": show the student's **admission no., name, class and section** (today
  only the name).
- R5-6. Event page → Receipts → **Print**: today it prints the whole page. It must print **only the receipts list**
  (the tickets sold), as a report: first the paid receipts, then the **refunded ones in a separate part at the
  end**, so it is clear which tickets are sold. (The on-screen list follows the same order.)

### Side menu
- R5-7. Left side menu: each heading (Overview, Students, Academics, Finance, Events, Staff, Settings) becomes a
  **drop-down** — click the heading to open or close its items, so one can go straight to e.g. Events without
  scrolling past all of Finance. (To decide when building: the group of the page you are on stays open; the
  open/closed choice is remembered on that computer.)

### Events & Tickets — event report
- R5-8. A **Report** button on the event page opens one printable report (A4) of the event:
  - **Detail part**: first all receipts sold (paid), then the **refunded** receipts (if any) in their own part,
    then the **expenses**.
  - **Summary on a separate page**: tickets sold and amount (refunds not shown here, only what was sold and kept),
    expenses, totals, and **profit or loss**.
  (R5-6 — printing only the receipts list — is covered by this report.)
- R5-9. The event report (R5-8) also shows **who received how much**: cash received by each person (name, receipts,
  amount), and money that came **in each bank** (and JazzCash / Easypaisa) — so the cash and bank amounts can be
  checked. (Ticket sales by bank then choose the bank, like fee receiving.)

### Staff
- R5-10. Staff list: the **whole row** of a staff member opens them (not only the name).
- R5-11. Staff member's page: a **Back** link to the staff list (today there is no way back).
- R5-12. Add / Edit staff member:
  - The present "Qualification" box becomes **Last qualification**.
  - Below, in this order, three parts where any number of rows can be added:
    1. **Qualifications** — level (Matric, Intermediate, Bachelor's, Master's, PhD; usual extras to confirm:
       O/A-Level, Diploma, MPhil), degree / title, subjects or major, board / university, year passed, marks %
       or CGPA, grade / division.
    2. **Certificates** (courses, trainings) — name, institute, year, duration.
    3. **Experience** — organisation, designation / post, from, to (or "still working"), reason for leaving,
       (classes / subjects taught — to confirm).
  - Then Save.
- R5-13. ~~Monthly salary on the staff form~~ — **withdrawn by the lead (31 Oct 2026)**: salaries and bank /
  cash details stay in **Payroll → Salaries and bank details** only. (Original note: a **Monthly salary (Rs)** box after Date of joining and Biometric (machine) ID.
  Shown and saved only for logins with payroll rights (Director, Accountant; Principal sees, cannot change); others
  do not see the box. It is the same salary as Staff → Payroll → Salaries (one record, with history).
  Asked: where is the salary module today → **Staff → Payroll** (side menu), button **Salaries**.
- R5-14. Add / Edit staff member: **CV upload moves to the top** (first line of the form), not at the end. Notes and
  Biometric machine ID stay as they are.

### Payroll (found by the lead under Staff → Payroll, 31 Oct 2026) — make it complete and professional
- R5-15. Linked to staff attendance as today, plus:
  1. **Enter manually** (button on the Payroll page, for the month shown): all staff listed; for each person type
     days in the month, working days, days on staff, absent, unpaid leave, half days → TASEMS works out deduction
     and net pay. For when the machine was out of order or the sheet is wrong. Manual figures are marked as manual
     and replace the machine figures for that person and month.
  2. **Search** by staff name and **filter by designation** (teachers, vice principal, admin staff, sweeper…) on
     Payroll and on Salaries and bank details.
  3. **Totals at the top** of the month: total salaries, deductions, net pay to pay, **paid so far**, **still to pay**.
  4. **Pay salary** (tab / button): the month's staff list; open a person → that month's detail (salary, days on
     staff, absent, unpaid leave, half days, deduction, net pay) → **pay**: date, **cash or bank transfer**
     (bank from their bank details), then it is **locked**. People are paid on different days. The Payroll table
     shows for each person: Paid / Not paid, how, and the date.
  5. **History** of each person: every month from the start — salary, net pay, date paid, how — so increases or cuts
     can be seen (a table; a graph is not needed).
  6. Kept from before: **increments** (new salary from a month, amount, reason, approved by), **salary sheet** (A4)
     with a **signature column** for cash payments, **bank transfer sheet**.
  7. **Salary acknowledgement sheet** (print, A4), after the month's figures are ready (from the machine or entered
     manually): title "Payroll — <Month Year> — Acknowledgement", **one page (or set of pages) per designation group**
     — administration, teachers, helping staff… — each with a list: name, designation, monthly salary, days absent,
     unpaid leave, half days, deduction, net pay, **payment received by: Cash / Bank / Online** (tick; no bank
     details), **"Payment received"** and a **signature** column, with signature lines at the bottom (prepared by,
     checked by, principal / director). Kept on paper as the school's record; can be printed again at any time.
     (Replaces the plain salary sheet of item 6.) Groups to confirm when building, from the designations list.
  - To confirm when building: "working days" in manual entry — today a day's pay = salary ÷ days in the month
    (decided 23 Oct 2026). Working days would be shown but not change the rate, unless the lead says otherwise.

## Round 6 (31 Oct 2026) — built 31 Oct 2026 (Windows installer v12, CHANGELOG 0.41.0, D-094)

### Payroll
- R6-1. Column order: **Employee code first**, then Name, Designation, Monthly salary, then the rest (code is
  now written after the name).
- R6-2. **Absent only**: remove the separate "Unpaid leave" column — there is no paid/unpaid idea, every absence is
  unpaid. Days columns: Absent, Half days (unpaid leave days count as absent). Working days stay automatic.
- R6-3. After Half days, before Deduction: **GP Fund** and **EOBI** — deduction columns, **shown always**, empty
  (0) unless an amount is **typed in by hand** for a person and month (e.g. on Enter manually); no automatic rule.
- R6-4. **Bonus** (attendance bonus): a staff member with **no absence** in the month gets **one extra day's
  salary**. Columns after Half days: **Bonus days** and **Bonus amount**; net pay includes it.
  - **Decided by the lead (31 Oct 2026)**: a **half day also stops the bonus**. The bonus applies **only** to these
    designations: **Aapa, Guard, Peon (Office boy), Qari, Sweeper (Janitorial staff)**. Not to anyone else
    (Director, Principal, Vice Principal, Coordinator, Admin, Accountant, teachers, Lawyer, Helping staff / Other).
  - The **rules are set in Setup** (to choose the best place): bonus on or off, how many days, and which
    designations get it (the list above to start with). Column order is ours to arrange.

### Payroll — salary security
- R6-5. **Security**: for some staff, the school keeps **one salary as security** (usually the **first** month's
  salary, e.g. Rs 15,000). It is given back when the person leaves **with proper notice**.
  - Payroll shows a **Security** column (the cut each month) and each person's page the security collected so
    far, still to collect, and held.
  - When a staff member **leaves** (Staff → leaving date / status), TASEMS asks: **return the security or not**.
    Left with proper notice → returned (date, how: cash / bank, by whom). Left **without notice** → **not
    returned** (forfeited), with the reason.
  - A list of securities held, returned and kept (forfeited), per branch.
  - **Decided by the lead (31 Oct 2026)**:
    - Security = **one month's salary** (the monthly salary, e.g. 15,000). It is chosen **when the staff member is
      added**: Add / Edit staff → tick **"Keep salary security"**; no tick, no security.
    - Also chosen there: collected in **1, 2 or 3 months** (e.g. 15,000 in 3 months = 5,000 a month), cut from
      the net pay of the first months and kept aside.
    - If a month's net pay is less than the cut (e.g. absent days in the first month: net 12,000 instead of
      15,000), the rest is **cut from the next month's pay**, until the full security is collected.
    - **Director and Accountant** (both) decide whether it is returned when the person leaves.

### Payroll — advances
- R6-6. **Salary advance**, two kinds:
  1. **Advance from this month's salary**: e.g. salary Rs 15,000, paid on the 10th; the person takes Rs 5,000
     earlier (on an application). It is **cut from that month's salary** (net pay 10,000).
  2. **Large advance in instalments (loan)**: e.g. salary 15,000, advance Rs 50,000, cut **Rs 5,000 every month**
     until it is paid back — the person gets 10,000 for those months, automatically.
  - Recorded with: date given, amount, cash / bank, approved by, application / reason, and for instalments the
    monthly cut and the month the cuts start. Payroll shows an **Advance** column (deduction); each person's
    page shows the advance, what is cut so far and **what is still due**; a list of all advances with balances.
  - **Decided by the lead (31 Oct 2026)**:
    - A month's instalment **can be skipped or made smaller** (the rest stays due and the cuts carry on after).
    - When a person **leaves with an advance still due**, it is cut from their **last salary and then their
      security**. If something is **still due after that**, it stays as an amount to recover from the person —
      **management decides** (shown as "still due after leaving"; recorded when paid back or written off, with
      who decided).

### Payroll — extras accepted by the lead (31 Oct 2026)
- R6-7. **Final settlement** page / print when a staff member leaves: last month's pay, bonus, advance still due
  cut, security returned or kept, and at the end **amount to pay or to recover**; signature lines for Director
  and Accountant.
- R6-8. **Other deduction** and **Other addition** for a person and month, amount and reason typed by hand (fine,
  damage, arrears…).
- R6-9. **Advance application** (photo / scan) can be uploaded with the advance.
- R6-10. **Payslip and acknowledgement sheet** show all the new columns: Bonus, Advance, Security, GP Fund, EOBI,
  Other deduction / addition.
- (Late-arrival rule — "3 lates = 1 half day" — **not wanted**.)

### Events & Tickets — Sell tickets
- R6-11. After a search shows the student (e.g. 1385, 1398), the **search box is empty again**, so the next
  admission no. can be typed at once — also after a sale (today the old number stays and must be deleted first).
- R6-12. **Remove "Sell again"**: once a student has a ticket, no second sale button (shows "Has a ticket" only).
- R6-13. **One line per student**: Paid by and the **Receive and print** button **beside** the other fields, small,
  not on a second line. **Reference** only when Bank or JazzCash / Easypaisa is chosen (hidden for Cash).
- R6-14. **Campus in short and on one line** wherever it is shown in lists: "Girls" / "Boys" instead of
  "Girls Campus" / "Boys Campus"; in general, avoid table cells breaking into two lines where possible.

### Staff attendance machine — photos in `docs/reference/attendance-machine/`
- R6-15. Settings to connect the staff **attendance machine** to TASEMS. The machine: **ZKTeco** face + fingerprint
  terminal with keypad (SN QWC5245000036), **LAN (Ethernet) connected**, 12 V; shows "Check-In".
  Today TASEMS only imports the machine's file (Excel / CSV / .dat). To add:
  - Setup → **Attendance machine**: machine name, **IP address**, port (ZKTeco default **4370**), comm key
    (password, often 0), which branch / campus; **Test connection** (shows the machine's time, number of users and
    records).
  - **Get attendance now** button, and **automatic every few minutes** while TASEMS is running: punches come in
    by themselves and the daily staff attendance (present, late, half day, absent) is worked out as today from the
    duty times.
  - Staff are matched by the **Biometric machine ID** already on each staff record; a list of machine users not
    matched to any staff member.
  - Optional later: **set the machine's clock** from TASEMS; more than one machine per branch.
  - When TASEMS goes online, the machine can instead **send** punches to the server itself (ZKTeco "Cloud server /
    ADMS" setting) — to choose then.
  - **Given by the lead (31 Oct 2026)**: IP **192.168.1.222**, mask 255.255.255.0, gateway 192.168.1.1, TCP port
    **4370**, DHCP off; platform **ZMM220_TFT**, ZKFinger VX10.0, ZKFace VX7.0, MAC 00:17:61:10:da:4c. **No other
    software** uses the machine.

## Round 7 (6 Nov 2026) — built 6 Nov 2026 (Windows installer v16, CHANGELOG 0.42.0, D-095); **confirmed working by the lead on 11 Nov 2026** (duty times per staff type; machine users matched by name with ticks)

Context: installer v14 connected to the head-office machine (192.168.1.222, TCP): 93 users, 39,979 records,
0 staff matched (no staff record has a Biometric machine ID yet). After **Get attendance now** the lead reported
that "all 93 enrolled staff disappeared". Checked: TASEMS sends the machine only read commands (connect, clock,
counts, read attendance log, free buffer, disconnect — codes checked against pyzk's list); none adds, changes or
deletes users. In TASEMS, a read with 0 matched staff saves nothing and changes no staff record. **Waiting for the
lead to say where the staff are missing** (on the machine's User Mgt, or in TASEMS → Staff) — see R7-6.

### Staff menu
- R7-1. ~~**Staff** page (first item of the Staff menu) is for staff information only: Add staff, Import staff,
  the staff list. Remove **Today's staff attendance** and **Import machine file** buttons from it.~~
  **Withdrawn by the lead (6 Nov 2026)**: the buttons at the top of the Staff page (Today's staff attendance,
  Import machine file, Monthly sheet, Leave) **stay as they are**; do not change them.
- R7-2. ~~The side menu **Staff** group keeps only staff items. **Monthly sheet** and **Leave** move to the
  **Staff attendance** side (with Today's attendance, Import machine file, Attendance machine): everything about
  attendance lives under Staff attendance.~~
  **Withdrawn by the lead (6 Nov 2026)**: the side menu stays as it is; do not change it.

### Computer code and Biometric ID
- R7-3. Every staff member has two separate numbers: **Computer code** (our own, for records and documents) and
  **Biometric ID** (the user number on the machine, used only to match punches). (Both fields exist today:
  "Code" and "Biometric machine ID"; to label them clearly.)
- R7-4. **No Biometric ID = never touched by the machine.** Punches are not taken for them and **no attendance is
  marked for them from the machine** (today a read that matches anyone works out the days of *every* staff member
  in that date range, so staff without an ID would get "absent" — to stop). They are never removed or hidden. The
  page shows "Biometric ID not set" for them.
- R7-5. New staff are often put on the machine weeks or a month after joining. Until the ID is typed into TASEMS
  nothing is taken for them; once it is typed, punches are taken **from then on** (the lead's wording: "phir wo
  uthana shuru kar de"). **Answered by the lead (6 Nov 2026)**: there are no earlier punches to bring — a person
  gets their machine ID only when enrolled on the machine, and punches start from then.
- R7-6. Investigation: where the 93 staff went missing (machine or TASEMS), and how to get them back.

- R7-10. **Staff list columns** (Staff page), in this order: **EMP.code** (heading renamed from "Code"),
  **Machine ID** (moved from the last column to right after the code), **Name**, **Designation**, **Type**,
  **Mobile**. EMP.code and Machine ID values **centred** under their headings (today they sit to one side).
  - Heading names: **EMP.code** (employee code) and **Machine ID**; where the full heading does not fit, short form
    **MAC.ID** (the lead, 6 Nov 2026).
  - The same two columns, **before the name**, also on **Staff attendance** (today's page) and the **Monthly
    sheet**.
  - **Joining date** added as the last column of the staff list (after Mobile): EMP.code, Machine ID, Name,
    Designation, Type, Mobile, **Joining date** (the lead, 6 Nov 2026).
  - **Monthly sheet** starts with: EMP.code, Machine ID, Name, **Designation** (designation added), then the days.
- R7-17. **Sort by clicking a column heading** (the lead, 6 Nov 2026): on the **Staff list** — EMP.code, Machine ID,
  Name (A–Z), Designation, Type, Mobile, Joining date — one click ascending, a second click descending, with an
  arrow showing the order. The same on **Staff attendance** (today's page) for its headings.
### Staff member page (6 Nov 2026)
- R7-15. Buttons at the top of a staff member's page: today **Edit, Delete, Record leave** — Delete sits in the
  middle and can be pressed by mistake. New order: **Edit**, **Record leave**, then empty space, and **Delete on
  the far right** of the box.
- R7-16. Details on the staff member's page: all values **left-aligned** alike (today Father name is on the left
  but CNIC and Biometric machine ID sit on the right).

### In / Out times and late / early left (6 Nov 2026)
Today (checked): the branch has one duty time for everyone, **07:45 to 13:45**, Monday to Saturday, with "grace
minutes" and "half day after" settings, and **late** is worked out from the In time. But these can only be changed
in the technical admin screen (no page in Setup), there is **no early-left**, and a day with one punch is not
flagged.
- R7-11. **Payroll rules** (Setup) get the **In time** and **Out time** (with grace minutes and half-day-after),
  editable by the office.
  - **Decided by the lead (6 Nov 2026)**: times are set **per staff type**, the four types on the staff form:
    **Teacher**, **Hifz teacher (Qari)**, **Administration / office**, **Support staff** — each with its own In
    and Out time, in Setup (Payroll rules / settings).
  - **Summer and winter** times differ: the office can change the times during the year. Each change has a
    **"from" date**, so earlier days keep the times that applied then (late / early left of last month does not
    change when the winter times are entered). E.g. "Winter times from 1 Nov", "Summer times from 1 Apr".
- R7-12. In after the In time (+ grace) = **Late**. Out before the Out time = **Early left** (new; shown on the day,
  the monthly sheet and the staff member's page).
- R7-13. **In but no Out**: the day closes at midnight; the attendance counts (present / late), and the day shows
  "**In, no Out**". The next day is worked out on its own.
- R7-14. **Out but no In** (only a punch near or after the Out time): the attendance counts, and the day shows
  "**Out, no In**" (today such a punch would be read as a late In).
- R7-8. Staff attendance has **two parts**: (1) staff **with a Biometric ID** — attendance comes from the
  machine; (2) staff **without** one — attendance is **entered by hand**. Attendance of **both** parts can be
  **edited** by hand.

### Accepted from Claude's suggestion (6 Nov 2026), with confirmation
- R7-7. Read machine user **names** with the numbers; show "13 – name (112)" in the not-matched list.
  **Match by name only with confirmation**: TASEMS shows the suggested pairs (machine number + machine name ↔
  staff member); nothing is filled until a person ticks / OKs each pair. Two people with the same name (e.g. two
  "Ahmad") are never matched by themselves — they are shown as "same name, choose by hand". The ID can always be
  typed by hand instead. Read-only on the machine.

### Problem reported 6 Nov 2026 (after installing v14) — to investigate first
- R7-9. Dashboard shows **1,215 active students**, but **Students** list and search show nothing; **Staff** list is
  empty too (it showed before). The dashboard counts straight from the database, so the records are there; the
  lists are not showing them. **Found and fixed 6 Nov 2026 (v15, CHANGELOG 0.41.3)**: a second, empty campus with
  the same name made by the seed after the campus code was changed; the top bar showed the empty one.

## Round 8 (11 Nov 2026) — Hiring (CV bank, vacancies) — built 11 Nov 2026 (Windows installer v17, CHANGELOG 0.43.0, D-096)

The lead's request (11 Nov 2026):
- R8-1. A **Hiring** tab in the side menu, after Staff, with its own sub-items.
- R8-2. CVs arrive from many places: in hand at school, online, after an advertisement, by email, by WhatsApp. Each CV
  is **uploaded** (photo or PDF) and its **date received** saved, so a record of all CVs builds up.
- R8-3. Data is **taken out of the CV automatically** where possible, and every field stays **editable**; what could
  not be read is typed in. Fields: name, father name, phone, address; education (degree, institute, year);
  experience; the CV file attached.
- R8-4. Each CV is marked **Relevant / Not relevant**, e.g. lives 8–10 km from the campus, or applies for a
  Faisalabad post from Islamabad.
- R8-5. Category (post: teacher or other), **subjects** the person can teach (Science, Biology, Physics, Chemistry,
  English, Urdu …) and **level** (Primary, Middle, High) of their experience.
- R8-6. Filling a CV must be **quick**: most things filled by themselves, the rest fast to choose.
- R8-7. **Search**: "an English teacher for this level" lists the matching CVs, **latest received first**.
- R8-8. A CV can be marked **Hired**.
- R8-9. The lead asked for a professional flow including steps not mentioned, shown before building.

Proposal (to confirm with the lead): see the Hiring flow page sent 11 Nov 2026 — CV bank, quick review screen,
relevance rules by city / area / distance, duplicate check by mobile / CNIC, vacancies with matching CVs, interview
→ demo lesson → selected → joined, and "Create staff record" from the hired candidate. Automatic reading of CV photos
needs an online service (Claude API: internet, a paid API key and the lead's approval; CVs are sent to Anthropic) —
not to be bought or switched on without approval.

### Round 8 — decided by the lead (11 Nov 2026)
- R8-10. **No paid service and no AI** now: CVs are entered with the quick form (option A). Option C (AI reading) only
  later, after a separate decision. Option B (free OCR) not chosen.
- R8-11. **Levels**: Early Years, Primary, Middle, Matric, Hifz-e-Quran.
- R8-12. **Distance**: each campus, a radius of at most **4 km**. TASEMS shows how far the candidate lives from the
  campus (e.g. "x km from Samanabad"); a person decides relevant / not relevant, because addresses on CVs are often
  incomplete or wrong.
- R8-13. **Keeping CVs**: CVs of people not hired stay **2 years**, then move to a **Bin** by themselves; after
  **30 days** in the Bin they are deleted by themselves. A person can also remove a CV before that.
- R8-14. **Interview mark sheet**: the school has none; TASEMS is to provide one (headings to agree).
- Open: other posts than teacher (staff designations list?), subjects list, how the distance is worked out without a
  paid map service, whether the 2 years count from the last CV received, mark sheet headings.
- R8-15 (11 Nov 2026). **No distance**: TASEMS does not work out or show any distance (no paid map service). The
  address is written as on the CV and the office judges relevant / not relevant itself. (Replaces R8-12.)
- R8-16. The **2 years** count from the date the latest CV of that person was entered in TASEMS. People in an open
  interview step or hired do not go to the Bin (Claude's proposal, not objected to).
- R8-17. **Posts**: the staff designations list, plus **Designer, Content creator, Graphic designer, Typist**. More
  posts will be given by the lead; the list is kept in Setup so the office can add posts.
- Subjects list and the 50-mark interview sheet as proposed by Claude on 11 Nov 2026, unless the lead changes them.

## Round 9 (13 Nov 2026) — Hiring: calls, move screen, CV import — built 13 Nov 2026 (installer v18, CHANGELOG 0.44.0, D-097)
- R9-1. Vacancy board: the panel under "Move" was cramped (columns spilling out); make it clean, and make Move a
  clear, full-width button.
- R9-2. Joining date belongs to Selected only.
- R9-3. Calls: record each call — picked up or not — with the date; several calls; so the office sees a candidate
  who does not pick up and does not shortlist them again.
- R9-4. No AI integration in TASEMS. Instead: CV bank import from Excel; a template the office gives to Claude
  together with the scanned CVs (100–200 at present), or an "agent" in Claude, which returns a file with the data
  filled in; that file (with the CVs) is uploaded to TASEMS, so CV + data come in without typing.

## Round 10 (13–14 Nov 2026) — built 14 Nov 2026 (installer v19, CHANGELOG 0.45.0, D-098)
- R10-1. **CV number**: like the EMP.code and the admission no., every CV in the CV bank gets a number of its own,
  running 1, 2, 3 … per branch, given by TASEMS when the CV is saved (typed in, or imported from Excel / ZIP).
  - The office writes it on the paper CV, and names the WhatsApp CV with it (e.g. "CV No. 41").
  - **CV bank list**: a "CV No." column first, before the latest CV date. Also shown on the candidate's page, in
    search (typing 41 finds CV No. 41), on the vacancy board, and in the Excel download.
  - Proposed by Claude, to confirm: a person who sends a second CV gets a new number for that CV (each paper has its
    own number); the list shows the person's latest CV number. Existing CVs are numbered in the order they were
    received.

### Payroll (14 Nov 2026)
- R10-2. **Payroll page look**: EMP.code and every number (salary, days, amounts) **centred** in their columns.
  The figures at the top (Staff, Salaries, Net pay, To pay …) spill out of their boxes: fit them inside, aligned.
- R10-3. **Days columns on the payroll page**, in this order: **Days in month**, **Absent**, **Half days**,
  **Working days**, then Bonus days … (today one "Days" column shows "31/31", which is not clear).
  - Working days = days in month − absent − half days × ½. E.g. 31 days, 2 absent, 1 half day → 31 − 2 − 0.5 =
    **28.5 working days**; no bonus (absence / half day), and the salary follows these days.
- R10-4. **Enter manually** page (Payroll → Enter manually):
  - Columns: Use, **EMP.code**, Name, **Working days**, **Half days**, **Bonus days** — no "Days in month" (taken by
    itself), no "Days on staff", no "Absent" (worked out: days in month − working days − half days × ½).
  - **Working days filled in by itself** from the attendance; changed only when it must differ.
  - **Bonus days filled in by itself**: 1 (or as set in Payroll rules) when the person has no absence and no half
    day and the rules give them the bonus; can be changed, e.g. to 0 when a person is not to get it.
  - A **search box** that filters the list while typing (no Enter): "a" shows names with "a", "aa" narrows further;
    clearing it shows everyone again. Ticked rows stay ticked while searching.
  - **Save and work out** updates the payroll page with these figures.
- To confirm with the lead: for a person who joined (or left) during the month, "days in month" for their pay means
  the days they were on staff, as today; working days count from those days.

## Round 11 (14 Nov 2026) — built 16 Nov 2026 (installer v20, CHANGELOG 0.46.0)
- R11-1. **Payroll → Enter manually** columns, in this order: Use, EMP.code, Name, **Monthly salary** (new, after the
  name), Working days, Half days, Bonus days, Net pay now.
- R11-2. **Net pay now changes while typing**: as working days, half days or bonus days are changed, the person's
  net pay is worked out again on the page at once, without saving. "Save and work out the pay" still saves.
  - Worked out the same way as payroll: day's pay = monthly salary ÷ days in the month; cut for absent days and
    half a day's pay per half day; plus bonus days; GP Fund, EOBI, advance, security and other amounts as already
    set for that month (Claude's note: the page shows the figure; the saved payroll stays the one that counts).
- R11-3. **Search while typing** (no Enter, no "Show" button), as on Payroll → Enter manually, also on:
  - the **Payroll** page (name or EMP.code);
  - the **Staff** list (name, EMP.code, mobile, designation);
  - the **Students** list (name, admission no., father name, mobile, CNIC).
  The list narrows as each letter is typed; clearing the box shows everyone again. (Claude's note: on long lists —
  e.g. 1,215 students over several pages — the page asks TASEMS for the matching rows a moment after typing stops,
  so the whole list is searched, not only the page on screen.)
- R11-4. **Back link** ("‹ Staff", as on other pages) at the top of the pages opened from the buttons on the Staff
  page — **Today's staff attendance**, **Import machine file**, **Monthly sheet**, **Leave** — taking the user back
  to the Staff page.
- R11-5. **Staff leaving** (lead, 14 Nov 2026: "there is no option for a staff member who leaves"). Today it exists
  only at the bottom of **Edit** (Status: Resigned / Services ended / Retired + Leaving date), which is hard to find.
  To add:
  - A clear **"Staff member is leaving"** button on the staff member's page (beside Record leave; not next to Delete):
    **last working day**, **reason** (Resigned, Services ended, Retired, Other), a note.
  - From the day after the last working day: no attendance is marked (machine or by hand), no "absent", no salary
    for the days after; the person stays in all records and reports up to that day (already how TASEMS works once a
    leaving date is set).
  - The page shows **"Left on <date> — <reason>"**; the Staff list has a **"Left"** filter (the record is never
    deleted); a link to the payroll **Final settlement** (last salary, advance, security).
  - Taking it back (left by mistake) by the Director.
- R11-6. **Payroll → Salaries and bank details**: an **EMP.code** column first, before Name (centred, like the other
  payroll pages), instead of the code written small after the name.
- R11-7. **Setup → Attendance machine**: the box "machine users not given to any staff member" (Name on the machine
  / staff member TASEMS suggests) leaves an empty strip on the left and squeezes the table to the right. Make the
  heading sit on top and the table use the **full width** of the page.

## Round 12 (18 Nov 2026) — built 18 Nov 2026 (installer v21, CHANGELOG 0.47.0)
- Context: on 18 Nov the machine (192.168.1.222) answered a ping but took no connection on port 4370 (TCP or UDP);
  **restarting the machine fixed it** (lead, 18 Nov 2026). Likely cause: TASEMS reads all ~40,000 records every
  5 minutes, and a "Get attendance now" at the same moment opens a second connection.
- R12-1. (Proposed by Claude) Only **one connection** to a machine at a time: "Get attendance now" waits for an
  automatic reading in progress instead of opening a second connection.
- R12-2. **Decided by the lead (18 Nov 2026)**: a setting on Setup → Attendance machine for **how often TASEMS reads
  by itself**: **Never (only when "Get attendance now" is pressed)**, every 15 minutes, every 30 minutes, every
  hour. No 5-minute option. Starting value: **Never** — the office presses "Get attendance now" when it wants the
  latest attendance.
- R12-3. (Proposed) After a machine does not answer, TASEMS waits **30 minutes** before trying again by itself (the
  page says so; "Test connection" still works at any time), and suggests restarting the machine.
- R12-4. **Monthly sheet print** (lead's print preview, 18 Nov 2026, A4 landscape): the sheet does not fit the paper
  width — days 28 to 30/31 and the totals (P, L, H, A, LV, EL, !, Unpaid) are cut off. To do: a print layout that
  fits every day of the month and the totals on the page width (smaller type and narrower day columns on paper,
  landscape), headings repeated on each page, and the "‹ Staff" link and buttons left off the paper.
  - Lead, 18 Nov 2026: **no empty space on the left** of the printed / PDF sheet (the page starts at the margin), and
    the **whole sheet from EMP.code to Unpaid** fits one page width **with the browser's normal (default) margins**;
    type may be smaller to fit.
- R12-5. **Setup → Attendance machine**, table of machine users not given to anyone (Save, MAC.ID, Name on the
  machine, Punches, Staff member): spacing is uneven — a wide gap between Save and MAC.ID, MAC.ID too close to the
  name, a very wide gap after Punches. Even column widths: Save and MAC.ID narrow and **centred**, Punches narrow
  and centred, the name and the staff member choice taking the rest; a cleaner layout overall.
- R12-6. **Setup → Attendance machine — spacing and the side line** (lead, 18 Nov 2026):
  - The box with the machine users has a dark line down its side. (Claude: that line is TASEMS's "needs attention"
    note style — a yellow box with a bar on one side, used for warnings. This box is a working list, not a warning,
    so it becomes a plain box like the others, without the side line. The real warning above it — machine not on
    this computer's network — keeps it.)
  - Even space between: the table and "Save the ticked rows"; the box and "Get attendance now / Test connection";
    those buttons and "Change"; and the note at the bottom of the page ("On the machine: M/OK → …").
  - The same even spacing between text, tables and buttons on this page first; the other pages to be checked for
    the same in a later round.
- R12-7. **Staff → Monthly sheet, first columns** (EMP.code, MAC.ID, Name, Designation): sensible widths — narrow
  for EMP.code and MAC.ID, wider for Name and Designation — so the gaps are even; and the **heading row centred**
  (every heading of the sheet centred over its column).

## Round 13 (19 Nov 2026) — built 19 Nov 2026 (installer v22, CHANGELOG 0.48.0; R13-9 moved to the website)
- R13-1. **Side menu — one group open at a time** (lead, 19 Nov 2026): the menu groups (Overview, Students,
  Academics, Finance, Events, Staff, Hiring, Settings) open when clicked, but an open group stays open when another
  is clicked, so several are open together. To do: opening a group closes the others by itself, so only **one
  drop-down is open at a time** (e.g. Settings → Setup open, then clicking Staff or Hiring closes Settings).
- R13-2. **Staff → Monthly sheet, the rows** (lead, 19 Nov 2026): the headings are centred (R12-7); now **everything
  in the rows below centred too** (EMP.code, MAC.ID, Name, Designation, the day marks and the totals), with cleaner
  alignment overall.
- R13-3. **Staff → Monthly sheet, the sheet fills the page width** (lead, 19 Nov 2026): the table now takes less than
  half of the page and leaves empty space on the right; it should **stretch across the full width**.
- R13-4. **Staff → Monthly sheet, the key to the marks** (lead, 19 Nov 2026):
  - The key text goes **at the top**, the buttons **below it** (now the buttons come first).
  - Written as **P = Present | L = Late | H = Half day | A = Absent | LV = Leave | HD = Holiday | – = Off day |
    E = Early left** (and the other marks the same way: ! = In with no Out, or Out with no In; Unpaid = absent days +
    days of unpaid leave), with the first letter of each word in capitals, separated by "|" (or commas), **well
    spaced** so it is easy to read.
  - (Claude: the sheet shows early left as a small "e" next to the mark; the key will match whatever the sheet shows
    — to be confirmed whether the mark itself also becomes a capital "E".)
- R13-5. **Staff → Monthly sheet, Print, Excel and PDF** (lead, 19 Nov 2026): options to **print**, download as
  **Excel** and download as **PDF** on this page. (Claude: Print and Excel buttons already appear on the page; to
  check that Excel downloads the monthly sheet itself, and add a **PDF** download.)
- R13-6. **Side menu — capital first letter of every word** (lead, 19 Nov 2026): every item in the menu groups with
  each word starting with a capital, e.g. "Needs attention" → **Needs Attention**, "Admission enquiries" →
  **Admission Enquiries**, "Admission report" → **Admission Report**, "Staff attendance" → **Staff Attendance** —
  the whole menu the same way (group names and the items under them). (Claude: small joining words such as "of",
  "and", "by" to stay small, as usual in titles — to be confirmed if the lead wants those capital too.)
- R13-7. **Staff → Staff attendance (today's page) — a report for the day** (lead, 19 Nov 2026):
  - **Print, Excel and PDF** buttons for the day's attendance, placed on the **right side, on the same line as the
    "From the attendance machine" heading**, just above the table.
  - The report is for the date shown on the page (today or the day chosen): the **summary** (present, late, half day,
    on leave, nothing recorded, …) and the list of staff with their In / Out times and marks, **including the staff
    who have not marked attendance yet** ("Nothing recorded").
  - **Absent is not marked during the day**: e.g. school starts at 8:30; a person who has not come by 9:30 is
    **not** marked absent on the day — they stay "Nothing recorded" (as now; "Nothing recorded 25" is fine as it
    is), and absent is counted from the next day. Nothing to change in that rule; only the report is added.
- R13-8. **Side menu — a new group "School Fee"** (lead, 19 Nov 2026): the fee items move out of Finance into a new
  group **School Fee**, placed above Finance: Barcode, Fees, Generate vouchers, Vouchers, Family vouchers,
  Defaulters, Daily collection, Discounts. **Finance keeps**: Expenses, Cash & bank book, Profit & loss, Shop & stock,
  Sell, Royalty. Order in the menu: … School Fee, Finance, …
- R13-9. **NOT IN TASEMS — moved to the school website (lead, 19 Nov 2026)**: the Books ordering feature will be
  built on the website and its admin panel, not in TASEMS. The prompt for the website's Claude is in
  `docs/BOOKS_WEBSITE_PROMPT.md`. The notes below are kept for the record only.
  **Books — a new section for selling books** (lead, 19 Nov 2026; the lead will send a reference of the
  present online system). Menu group **Books**, below Finance. Today books are sold through a separate online
  system; it is to come into TASEMS.
  - **Book inventory**: every book with its name, class (e.g. Play Group), stock in hand, **purchase price** and
    **sale price**.
  - **Customers** (branches, or anyone buying books) are known by their **mobile number** (main key), with name and
    address.
  - **Order link**: an open link is sent to the customer; they type their mobile number (no password) and see an
    order form with **every book in stock, class by class** (class, book, sale price, a quantity box, the line
    total), and the order total at the bottom. **View / preview** shows a summary of the books chosen (e.g. 8–10
    items) to check again; they choose **Pick up** (they collect it) or **Delivery**, then **Place order**.
  - The order reaches TASEMS: whose it is (mobile number, name, address), the books, pick up / delivery. The office
    checks it, packs it and delivers it (or it is collected).
  - **Invoice with an order ID and a barcode** (like a fee voucher ID): order status shows whether it is **paid or
    pending**.
  - **Recording the payment** (before or after delivery): scan or type the order ID → how it was paid (cash / bank),
    **received by** = the person signed in (filled by itself), **which account / bank account** it went into,
    **attach the receipt**, date, a note → Save; the payment is recorded against the order.
  - (Claude, points to settle before building:
    1. The open link has to be reachable from the customers' phones over the internet. TASEMS now runs on the
       office computer (Windows), which phones outside cannot reach. This needs TASEMS (or the order page) on an
       internet server — a hosting decision, and possibly a paid service, which need the lead's approval first.
    2. With no password, anyone who knows a mobile number can place an order in that name. Since every order is
       checked by the office before it is packed, this may be acceptable; or a one-time code by SMS / WhatsApp
       (paid) could be added later.
    3. Is the stock taken off when the order is placed, when it is packed / delivered, or when it is paid?
    4. Are branch orders a sale (with an invoice and payment) like any customer, or a transfer?
    5. Delivery charges, discounts, part payments, cancelled or changed orders, returns?
    6. Is this the same stock as Finance → Shop & stock, or a separate books stock?
    To be settled with the lead's reference.)
  - **Decided by the lead (19 Nov 2026)** on the points above:
    1. Hosting: the school has its own domain and hosting (the website already runs, with its admin panel).
       **Not live now** — the features are built and tested first; going live (on that website, e.g. a "Login"
       button leading to TASEMS) is a later step, with the lead's approval. (Domain name as heard:
       "theyearcomesschools.com" — exact spelling to be confirmed.)
    3. **Stock is taken off when the payment is recorded.**
    4. **Every buyer is simply a customer** — a branch, a book shop or anyone; no branch role. A customer = **name,
       mobile number, address** (mobile number the main key).
    5. **No delivery charges.** **Discount**: none on the customer's form; the office may type a discount by hand
       when recording the payment (not shown to the customer). **Part payments allowed**: recorded against the
       order with the discount, on the payment page.
       **Orders can be edited by the customer before payment**: on the link, after the mobile number, the customer
       sees their **order history** and can change an unpaid order; every change is kept on record ("edited").
       **Returns allowed**, also part of an order (e.g. 2 of 10 books) — how a part return works to be proposed by
       Claude.
    6. **Books is a separate system** — its own stock and its own accounts, apart from Finance → Shop & stock and
       the other Finance books; it works in a similar way but its process and accounting stay separate.
  - (Claude, still to confirm: with part payments, is the stock taken off at the **first** payment or when the
    order is **fully paid**? Proposal for part returns: a **return note** against the order — pick the order, type
    how many of each book come back (not more than were taken), the stock goes back up, and the amount is either
    paid back or kept as credit for the customer's next order; the order shows what was returned.)
- **Lead, 19 Nov 2026**: early left stays a small **"e"** on the sheet and in the key ("e = Early Left"); in the menu,
  small joining words (of, and, by, from, a …) stay small, every other word starts with a capital.

## Round 14 (20–24 Nov 2026) — built 24 Nov 2026 (installer v23, CHANGELOG 0.49.0)
- R14-1. **Setup → Staff duty times — a different time for a day of the week** (lead, 20 Nov 2026): Friday has
  different In / Out times (Sunday is off), so the duty times need a way to set the times of a day separately —
  either **Friday only**, or **every day of the week**. (Claude's proposal: on each set of duty times (per staff type,
  summer / winter), a row for each working day Monday–Saturday with In time, Out time and half day after; left blank
  = the normal times of the set. So Friday is filled in today, and any other day can be changed later without a new
  build. Late, half day and early left on that day are worked out from that day's times.)
  **Decided by the lead (20 Nov 2026): every day of the week** (as proposed; a blank day keeps the normal times).
- R14-2. **Payroll — "Pay employees" (pay many at once)** (lead, 20 Nov 2026): a button **Pay employees** on the
  Payroll page, before "Acknowledgement sheet (PDF)" (next to Payslips, Bank transfer sheet, Excel). It opens a list
  of the staff not yet paid for the month; tick the ones to pay and press one button — **all the ticked staff are
  marked as paid** at once, instead of opening each person and paying one by one. (Claude's proposal: the list shows
  EMP.code, name, designation, net pay and how they are paid (cash / bank, from their salary record); a "tick all"
  box; one payment date for all (today to start); each person is paid their full net pay for the month by their own
  method; only after the month's payroll is finalised; staff already paid are not listed; the total of the ticked
  rows shows before saving. Paying part of a salary stays on the person's own page.)
- R14-3. **Academics → Exams & Results — the year's assessments** (lead, 24 Nov 2026; more details to follow).
  The academic session starts in **March**. The main assessments of a year, in order:
  1. **Periodic Assessment – I** — before the summer vacation.
  2. **Summer Vacation Work** — given for the summer vacation.
  3. **Mid-Term** — after the summer vacation, in August / September.
  4. **Periodic Assessment – II** — in November (e.g. the date sheet of 10–17 Nov 2026 and the result card
     "Result of Periodic Assessment – II" the lead shared: subjects with their own total marks — for Class Seven
     English 40, Urdu 40, Mathematics 30, Science 30, Islamiyat 30, Computer 25, Tarjama tul Quran 25, Social Studies
     30, total 250 — percentage, Attentive / Punctual / Neatness / Participation as Excellent / Good / Fair, remarks,
     Teacher and Head / Principal signatures).
  5. **Finals** — in February / March.
  (Claude: TASEMS's exams now know only Class test, Mid-Term and Final.)
- R14-4. **Exam kinds — four exams only** (lead, 24 Nov 2026): **Periodic Assessment – I, Mid-Term, Periodic
  Assessment – II, Final**, in that order under each session (e.g. Session 2026-27). These are ready to choose when an
  exam is added. **Summer Vacation Work is not an exam** of its own; its marks are added **into the Mid-Term**.
  **No other exam's marks are added into the Final** (the Final stands on its own). The **total marks of every
  paper are typed by hand** for each exam in each session, and can be changed.
- R14-5. **Date sheet** (lead, 24 Nov 2026; the printed 10–17 Nov 2026 sheet is the sample, to be made better): in
  the exam (e.g. Periodic Assessment – I) a **Generate date sheet** button makes a printable date sheet:
  - At the top the **logo** and **The Arqam Schools**, below it **DATE SHEET**, below that the **exam's name** (e.g.
    Periodic Assessment – II), the **dates it runs** (e.g. 10 November – 17 November 2026) and the **session**
    (Session 2026-27).
  - Then the grid as in the sample: a row per date, a column per class (Playgroup, Nursery, Prep, One … Seven,
    Pre-Ninth …), the paper of each class on each date, "–" where a class has no paper.
  - **No times anywhere** on any date sheet — dates only.
- R14-6. **Question papers kept on record** (lead, 24 Nov 2026): for every exam, the **question paper of each
  subject of each class is uploaded** and kept in TASEMS (only the question paper — not the checked answer
  papers), so it is known later what, e.g., Class 7 English's paper was last year and what the students' results
  were.
- R14-7. **Entering the marks — two ways** (lead, 24 Nov 2026; as quick and simple as possible):
  1. **On the screen, a whole section at once**: open the exam → the section → one table with the **students down
     the left** and the **subjects across the top**; type every student's marks in every subject on that one table.
     The **Attentive / Punctual / Neatness / Participation** ratings (Excellent / Good / Fair) are marked by a **tick
     / one click** for each student — on the same table or right next to it, whichever is quicker (Claude to
     propose).
  2. **On paper / Excel**: TASEMS gives a **sheet** (Excel, and a printable sheet) with every student of the class /
     section and the subjects; the marks are filled in (typed in Excel, or written by hand) and brought back into
     TASEMS. The lead asked that a **photo or scan of the hand-written sheet is read by itself**.
     (Claude: reading hand-writing from a photo needs an AI reading service. The lead decided on 13 Nov 2026 (D-097)
     that TASEMS has no AI or paid integration and sends nothing out; CVs are read by the office in its own Claude
     with the TASEMS skill and brought in as TASEMS's Excel template. Proposal: the same for marks — the office gives
     the photo / scan to Claude with a TASEMS "marks reader" skill, which fills TASEMS's marks Excel; the Excel is
     imported, checked on screen and saved. To be confirmed by the lead.)
- R14-8. **Summer Vacation Work in the Mid-Term** (lead, 24 Nov 2026): in the Mid-Term, every class / section has
  **Summer Vacation Work as a subject** of its own, with its own total marks (typed first) and marks like any
  subject. **Periodic Assessment marks are not added into the Mid-Term** (or into any other exam).
- R14-9. **Result cards** (lead, 24 Nov 2026): **one card per student, for every one of the four exams**, exactly
  like the sample "Result of Periodic Assessment – II" — **black and white**:
  - Logo and THE ARQAM SCHOOLS, "RESULT OF <exam name>"; Name, Class, **Code = the admission code**, Section.
  - The subjects with total and obtained marks, total marks, percentage.
  - Attentive / Punctual / Neatness / Participation with Excellent / Good / Fair boxes (the chosen one ticked).
  - **Remarks** — written by hand on the printed card (left empty by TASEMS); Teacher and Head / Principal lines.
  - The address line at the bottom: The Arqam Schools, Sanora Colony, Samanabad, Faisalabad (as on the sample).
  - Cards can be **exported** (PDF) one student at a time or the whole section.
  - Every exam's marks stay on record, so each student's **progress across the exams and the years** is kept.
- R14-10. **Lead, 24 Nov 2026**: the exams process above is an overview — it need not be built exactly so; anything
  that makes it easier, quicker or better is to be done. **Claude's proposals** (for the lead to accept or change):
  1. **One click for the year**: "Add this session's exams" makes Periodic Assessment – I, Mid-Term, Periodic
     Assessment – II and Final for the session at once (dates added later).
  2. **Papers copied from last time**: when an exam is set up, the subjects and total marks of each class are copied
     from the same exam of last year (or the previous exam), then changed where needed — no typing from scratch.
  3. **Date sheet made on one grid**: dates down the side, classes across the top, the subject chosen in each box;
     "–" where empty; then Generate date sheet (PDF, logo, no times).
  4. **Marks table made for speed**: Enter goes to the next student, Tab to the next subject; "A" = absent; marks
     above the total turn red and are not saved; total and percentage fill in by themselves while typing.
  5. **Ratings in one move**: Attentive / Punctual / Neatness / Participation start as **Good for everyone** (a
     "set all" choice); only the students who are Excellent or Fair are clicked — most of the class needs no click.
  6. **The same sheet for paper and Excel**: one sheet per section (student code, name, subjects with their totals)
     to print and fill by hand, or fill in Excel and import; the import shows the marks on screen before saving.
  7. **Question papers private until the exam**: a paper uploaded before its date is seen only by the principal /
     exam staff; after the exam it is open to teachers of that subject for record.
  8. **Marks closed after the due date**: after "marks due on", only the principal can change marks (TASEMS already
     has this rule; kept).
  9. **Progress on the student's page**: every exam of every year in one table (percentage of each exam), so
     progress can be seen at a glance.
  10. Result cards as in R14-9 (black and white, A4, one student per page; the whole section in one PDF).
- **Lead, 24 Nov 2026 ("ok kr do")**: Claude's proposals in R14-10 accepted, and the marks reader skill for photos
  of hand-filled sheets (read in the office's own Claude, not inside TASEMS).

## Round 15 (24 Nov 2026) — built 24 Nov 2026 (installer v24, CHANGELOG 0.50.0)
- R15-1. **Colour logo on the result card and the date sheet** (lead, 24 Nov 2026): the official logo in its own
  colours (not grey) on both, with "The Arqam Schools" beside it as on the school's own designs. The lead will send
  the logo file to use.
- R15-2. **Exams & Results — the exams list**: beside each exam (Periodic Assessment – I, Mid-Term, Periodic
  Assessment – II, Final) **two clear buttons: Edit and Date sheet** (in place of the "Papers & question papers ·
  Date sheet" links); the table's alignment and look made proper, so it is easy to see which exams there are.
- R15-3. **Setup → Classes & Subjects** (new): for **each class** (class-wise, not section-wise — Claude: sections of
  a class share its subjects, e.g. 9th's Biology / Computer stay subjects of the class), choose its subjects; new
  subjects can be added here. Only a class's subjects then show for that class in the exams (and elsewhere subjects
  of a class are listed).
- R15-4. **Edit = one page for everything of an exam** (the present "Papers & question papers" page): the classes
  across the top (Play Group, Nursery, Prep, One … ); for the chosen class only **its subjects** (from R15-3), each
  with **total marks, the paper's date and the question paper** on the same row; at the top the exam's **first and
  last day**; "Save <class>" at the bottom. The separate "Set the dates" page is no longer needed. A **Date sheet**
  button (and "Generate date sheet (PDF)") at the top of this page too.
- R15-5. **The date sheet PDF — layout** (lead, 24 Nov 2026; the lead sends the logo to use):
  - At the top **the logo** (the file the lead sends). The school name is **not** written separately above (the logo
    carries it), and the campus line under it ("The Arqam Schools — Samanabad Campus (Head Office)") is removed.
  - The band: **DATE SHEET**; directly under it, **in the centre, the exam's name** (e.g. Periodic Assessment – I);
    on the same line, **the dates on the left** (e.g. 10 November – 17 November 2026) and **the session on the right
    corner** (Session 2026-27) — not all run together as now.
  - The table: every box and column evenly aligned, the text well placed and centred in each box.
  - At the very **bottom: the branch's address only** (where the date sheet is made; no "Head Office" wording, no
    phone or website).
  - Better alignment, a better-looking sheet and a better colour scheme overall.
- R15-6. **Setup → Branch details** (lead, 24 Nov 2026): one place in Settings for the details of the branch the
  software runs in: **branch name** (as shown at the top of TASEMS), **full address**, **phone numbers** (several),
  **mobile / WhatsApp numbers** (several; mobile and WhatsApp are the same number), and **website**. Printed papers
  take them from here (e.g. the date sheet's address, R15-5).
  (Claude: TASEMS already keeps a branch's address, phone 1–2 and mobile 1–2 under Setup → Branches, entered by head
  office. To do: a "Branch details" page the branch's own principal / owner can fill, the mobiles marked as WhatsApp,
  and a **website** field added.)
- R15-7. **Exams & Results — "All sections" list** (lead, 24 Nov 2026): fine as it is, but better with a **filter at
  the top** (Claude: choose a class, or type a section, to see only those rows).
- R15-8. **Marks & cards — the marks table** (lead, 24 Nov 2026):
  - **No roll number**: the student's **admission number (ADM.NO.)** shows instead; the Roll column is removed.
  - Better alignment, spacing and ease of use of the table (subjects, Total, %, Attentive, Punctual, Neatness,
    Participation, Card); the **Card** link made proper (a clear button).
- R15-9. **Result card — fonts and layout like the school's own card** (lead, 24 Nov 2026):
  - "THE ARQAM SCHOOLS" beside the logo in **Helvetica Inserat** (the font of the school's card); **everything
    else in Poppins** (e.g. "RESULT OF PERIODIC ASSESSMENT – II"). The **date sheet uses the same fonts** (R15-5).
  - **Name, ADM.NO., Class, Section**: the line runs **beside** each label (the value written on the line), not
    under it; "Code" becomes **ADM.NO.**
  - The whole card aligned properly, as on the sample.
  - (Claude: Poppins is free to use and can ship with TASEMS. Helvetica Inserat is a paid (licensed) font: TASEMS can
    use it only if the school has the font file with a licence for it — the lead to send it; otherwise a free font
    that looks very close is used, e.g. Anton. To be confirmed by the lead.)
- R15-10. **Result reports** (lead, 24 Nov 2026): after the marks are saved, reports to see **how a class / section
  did overall** in an exam, and **each student's progress**. (Claude's proposal, for the lead to confirm:
  1. **Section / class result** (per exam; print, PDF, Excel): number of students, how many sat, class average %,
     highest and lowest %, **subject-wise average** and highest in each subject, the students ranked by percentage
     (top three marked), and students below a chosen percentage listed for attention; a class report adds the
     sections side by side.
  2. **Student progress report** (print / PDF): one student's percentage in every exam of the session (and earlier
     sessions), subject by subject, with the change from the exam before — the "Exam results by year" table made
     printable with subjects.
  To confirm: is a pass / fail line wanted (e.g. 33%), and should positions (1st, 2nd, 3rd) show?)
- R15-11. **"All sections" table — columns** (lead, 24 Nov 2026): **Class**, then **Section**, then the exams
  (Periodic Assessment – I, Mid-Term, Periodic Assessment – II, Final) — not the class and section run together in
  one column. (Lead also suggested arranging this part exam-wise; with R15-7's filter.)
- **Lead, 24 Nov 2026 — fonts received**: Helvetica Inserat LT Std (Roman) and Poppins (OFL) sent by the lead; kept in
  `static/fonts/` for R15-9 / R15-5. (Helvetica Inserat is a licensed Linotype font; the zip had no licence file —
  the school is responsible for its licence.) Logo file still to come.
- **Lead, 24 Nov 2026 — logo received**: the colour banner (round logo + "THE ARQAM SCHOOLS" + "دی ارقم سکولز"), kept
  as `static/img/arqam-banner.png` (and the original .webp), used exactly as sent at the top of the date sheet and the
  result card (R15-1, R15-5). (Claude: since the banner already carries the name, the separate title in Helvetica
  Inserat is used only where the name is written as text.)
- **Lead, 24 Nov 2026 — R15-10 decided**: result reports show **pass / fail at 33%** and **positions (1st, 2nd,
  3rd)**. (Claude: 33% of the exam's total marks, as the 33% pass rule TASEMS already uses; positions by percentage,
  equal percentages share a position.)

## Round 16 (24 Nov 2026) — built 24 Nov 2026 (installer v25, CHANGELOG 0.51.0)
- R16-1. **Date sheet — subject names on one line** (lead, 24 Nov 2026): "Mathematics" breaks, its last "s" going to a
  second line. Every subject name must fit on one line: the class columns a little wider (and the type sized to fit).
- R16-2. **Date sheet — the logo does not show** (lead, 24 Nov 2026, on the installed v24): the logo banner must show
  at the top of the date sheet. (Claude: on the test build it shows in the PDF; to check on Windows whether the
  banner file is found when the PDF is made there, and whether the lead means the Date sheet *page* on the screen —
  which has no logo — or the PDF.)
- R16-3. **Exam → Edit — "Exams start on / end on" once, at the top** (lead, 24 Nov 2026): the two dates are the same
  for every class, so they should not sit inside each class's box. Put them **once, right under the exam's name**
  (e.g. "Periodic Assessment – I") at the top of the page — above the class buttons (Play Group, Nursery, Prep …) and
  above / beside "Date sheet" and "Generate date sheet (PDF)" — and saved on their own, not with a class.
- R16-4. **Exams → Date sheet page (on the screen) — layout** (lead, 24 Nov 2026, photo of Periodic Assessment – II,
  10–17 Nov 2026, Play Group to Pre-Nine):
  - The day written **under the date** (e.g. "10-11-26" and below it "Tue"), not beside it.
  - More open: columns wider and clearly visible; **every box the same size**, each with room for **three lines**
    (the longest now, "Social Studies + Tarjama Tul Quran", takes three).
  - Everything in each box **centred both ways** (across and up-down).
  - (Also from the photo: the lead's date sheet uses "+" for two papers on a day and "Biology/Computer" for a choice;
    both kept as typed.)
- R16-5. **Results — the whole school's result too** (lead, 24 Nov 2026): on an exam's Results page, the class-wise
  table ("All classes") is there; at its end add **the whole school's result** for that exam — a total row / summary:
  students, passed, failed, pass rate, average and highest for the whole branch (Claude: also in the print, PDF and
  Excel; optionally the school's top three students by percentage).
- R16-6. **Result card — the logo does not show** (lead, 24 Nov 2026, photo of the installed v24: the card shows only
  the words "The Arqam Schools" where the banner should be — the same as R16-2 on the date sheet). (Claude: the PDF
  is made with the image's file path written as `file://` + the folder; on Windows that folder is like
  `C:\Program Files\…`, which does not make a valid address, so the picture is not found. To fix by building the
  address the proper way (`Path.as_uri()`) for the banner, logos and fonts in every PDF, and test it with a Windows
  folder path.)
- R16-7. **Result card — type and lines** (lead, 24 Nov 2026, same photo):
  - **Bold and larger**: the title "RESULT OF PERIODIC ASSESSMENT – II" (lead: bigger type too).
  - **Bold**: the four labels **Name, ADM.NO., Class, Section**; the table
    headings **SUBJECT, TOTAL MARKS, OBTAINED MARKS** (and 1–2 points larger); the rows **TOTAL MARKS** and
    **PERCENTAGE** (lead, same day: the subject names — English, Mathematics, E.V.S, Kids Book, Urdu … — stay
    **not bold**);
    **ATTENTIVE, PUNCTUAL, NEATNESS, PARTICIPATION**; **Remarks**.
  - Name / ADM.NO. / Class / Section lines: **shorter**, and **raised** so the line sits right under the written
    value (now it falls well below it); **Class and Section moved further to the right**.
  - **Remarks**: its line runs **all the way to the right**, ending where the Head / Principal line ends; the two
    remark lines **the same** (now the first is dark, the second light) with **more space between them**.
  - **Teacher** and **Head/ Principal**: both signature lines **the same length**, and each word **centred under its
    own line**.
- R16-8. **Result card — the line at the foot** (lead, 24 Nov 2026): it shows "The Arqam Schools" twice (the name
  plus an address that itself starts with the school's name). The foot shows **only the branch's address exactly as
  written in Setup → Branch details**, nothing added before it — the same as the date sheet.
- R16-9. **"Admission number" is called "Computer code"** (lead, 24 Nov 2026): everywhere in TASEMS a student's
  admission number (Admission no., Admission number, ADM.NO.) is renamed **Computer code**, and in short
  **COMP.code** (like EMP.code for staff) — student list and record, forms, imports and Excel sheets, exams (marks
  table, marks Excel, sheet to fill by hand, result cards, result reports, progress report), slips, ID cards,
  certificates, vouchers and every other place. Only the name changes: the numbers themselves stay the same.
  (Claude: about 65 places; the Urdu wording changes too, and the marks reader skill's instructions.)
- R16-10. **"Marks & cards" renamed "Marks & Results"** (lead, 24 Nov 2026): on Exams & Results (the section buttons)
  and the page's own heading / links.
- R16-11. **Marks & Results — the marks table headings** (lead, 24 Nov 2026):
  - Under each subject's name its total marks **in brackets**, e.g. "English" and below it "(20)"; the Total column
    the same, e.g. "(100)"; the "%" column as it is.
  - The last column's heading **"Result card"** (in place of "Card"), and in each row **only the print icon** (no
    word "Card" beside it).
- R16-12. **Exams & Results — the four exam boxes** (lead, 24 Nov 2026, photo): **Edit, Date sheet and Results on one
  line** (Results now drops to a second line); the boxes **shorter**, with no empty space at the bottom.
- R16-13. **Exams & Results — the sections table** (same photo):
  - Heading **"All classes & sections"** in place of "All sections".
  - The space between the heading row (with the Class / All classes filter) and the table is **even**: now it is
    large above and none below — the same space above and below.
- R16-14. **Marks & Results page — spacing** (lead, 24 Nov 2026): the "Bring in marks from Excel …" box and the line
  under it ("Enter goes to the next student; A = absent …") touch; add space between them (more space above that
  line).
- R16-15. **Exams & Results — a section's button turns green when its marks are complete** (lead, 24 Nov 2026): in
  "All classes & sections", the **Marks & Results** button of a section for an exam turns **green** once every
  student of that section has every paper of that exam entered and saved (marks, or A for absent) — so it is clear
  from outside which sections are done. Not started stays as now; **partly entered shows how many students are
  complete, e.g. "12 / 30"** (lead, 24 Nov 2026: yes).

## Round 17 (24 Nov 2026) — built 24 Nov 2026 (installer v26, CHANGELOG 0.52.0)
- R17-1. **Date sheet PDF — spacing, type and one page** (lead, 24 Nov 2026):
  - The logo **higher** (less empty space above it), so room is saved lower down.
  - The space **between the logo and the DATE SHEET band** the same as the space **between the band and the line
    below it** (dates · exam name · session) — equal above and below the band.
  - The **exam's name** (e.g. Periodic Assessment – II) about **2 points larger**.
  - The **heading row bold**: Date, Play Group, Nursery, Prep … (the class names).
  - The whole date sheet **on one page** — never running onto a second page (Claude: rows and type shrink to fit
    when the exam has many days).
- R17-2. **Change the logo / header from the Date sheet page** (lead, 24 Nov 2026): on the Date sheet page, next to
  the logo at the top, a **Change logo** option — **choose a file** (the header picture) and **Save**; the new picture
  is then used at the top of the date sheet (page and PDF). (Claude: the same header picture to be used on the result
  cards too, so the school's papers match — to confirm; only exam setup / head office may change it; a "Back to the
  school's logo" option to return to the one sent on 24 Nov 2026; PNG / JPG, shown as uploaded, not redrawn.)
- R17-3. **Result card — even spacing between the blocks** (lead, 24 Nov 2026): the space above and below each block
  the same:
  - the title "RESULT OF PERIODIC ASSESSMENT – II": equal space between the logo and the title, and between the
    title and the Name / Class / COMP.code / Section lines;
  - the marks table: equal space above it (from the Name … Section lines) and below it (to the ratings);
  - the Attentive / Punctual / Neatness / Participation block: equal space above (from the table) and below (to
    Remarks).
  (Claude: one even gap used between every block, so the card looks balanced.)
- R17-4. **Result card — the border box evenly placed on the page** (lead, 24 Nov 2026): the box around the card has
  the **same margin from the page edge on all four sides** (left, right, top, bottom). Now the address line at the
  foot is far below the box's bottom line; the address sits just under the box, with the same spacing as the rest.
- R17-5. **Result card and date sheet — finished like a designer would** (lead, 24 Nov 2026): look at both as a
  graphic / UI-UX designer and make them neat and beautiful: everything aligned on clear lines, e.g. the
  EXCELLENT / GOOD / FAIR headings **centred over their boxes** (FAIR is not centred now), the rating boxes evenly
  spaced, consistent type sizes and weights, even gaps (R17-1, R17-3).
- R17-6. **Result card — many subjects break the layout** (lead, 24 Nov 2026, photo: Pre-Nine, Periodic Assessment –
  II, 8 subjects): the marks table grows, and the Remarks lines run into the Teacher / Head-Principal lines (the
  second remark line falls on top of the signature lines). To do: the card must stay in order for any number of
  subjects — the signature lines always below the Remarks with proper space (not pinned to a fixed spot), and with
  the border box placed evenly on the page (R17-4) the extra room at the bottom is used; when there are many subjects,
  the rows and gaps tighten a little so everything still fits on one page. (Also seen: the logo now shows on the
  Windows computer.)
- R17-7. **Exams & Results — the exam boxes' inner spacing** (lead, 24 Nov 2026, photo): the Results button touches
  the box's right border. Equal padding inside each box — **left = right, top = bottom** — and the three buttons
  evenly spaced, never touching the edge at any screen width (Claude: the buttons share the box's width, or the box
  grows, instead of running to the border).
- **Standing instruction from the lead (24 Nov 2026)**: whenever anything is built, look at it as a graphic designer
  and a UI / UX designer before handing it over — equal spacing left / right and top / bottom, aligned edges, nothing
  touching a border, consistent sizes — so it looks good. (Claude to check every new or changed screen and printed
  paper this way, at the screen sizes the office uses, before sending a version.)
- R17-8. **Teachers do not show as class teacher / subject teacher** (lead, 24 Nov 2026): staff (teachers) were added
  under Staff, but Setup → Classes and sections → a section → Class teacher, and Academics → Timetable → subject
  teacher, list none of them. (Claude: why — those two lists show only people with a **TASEMS login** that has a role
  in the branch (Setup → Users and roles), because a class teacher signs in to mark attendance, write the diary and
  enter marks. A staff record under Staff is not a login, so it is not listed. Proposal, for the lead to choose:
  (A) the lists show the **staff records** (teaching staff of the branch); choosing a teacher who has no login yet
  makes one for them by itself (username = their EMP.code, a first password to change, role Class teacher), linked to
  their staff record; or (B) keep as now: give each teacher a login under Setup → Users and roles first, then they
  appear.)
  - **Decided by the lead (24 Nov 2026)**: **show every teacher (staff record) in both lists without a login**, so they
    can be assigned as class teacher and subject teacher now; the login is made later, and once made it is tied to
    the same person, so their class / subjects follow them (no assigning again). No login is made by itself.
    (Claude: the class teacher and subject teacher are kept against the staff record; when that record gets a login
    (Setup → Users and roles, or on the staff member's page), the class teacher's rights — marks, attendance, diary of
    their own section — work through it. Until then the name shows on timetables, result cards' lists etc.)
- R17-9. **Academics → Timetable — the sections list and Subject teachers page** (lead, 24 Nov 2026):
  - The list's columns: **Class**, **Section** (separate, not run together), Class teacher, Subjects with a teacher,
    Periods filled.
  - **Timetable** and **Subject teachers** as **buttons** (not links) on each row.
  - **Subject teachers page**: the **class teacher is chosen here too** — at the top, the section's Class teacher
    (from the teachers list, R17-8), then each subject's teacher; one **Save** for both. (It can still be set from
    Setup → Classes and sections; both show the same.)
- **Claude, at build (24 Nov 2026)**: R17-2's open question (the changed header on result cards too?) was not
  answered; built so the one header picture is used on **both** date sheets and result cards, so the school's papers
  match. Easy to change to date sheets only if the lead prefers.

## Round 18 (26 Nov 2026) — built 27 Nov 2026 (installer v27, CHANGELOG 0.53.0)
- R18-1. **Setup — "Classes & subjects" inside "Classes and sections"** (lead, 26 Nov 2026): no separate card for
  Classes & subjects on the Setup page. Open **Classes and sections**; next to "Add a section" (before or after it) a
  button **Class subjects** that opens the Classes & subjects page.
- R18-2. **Setup → Branch details — phones and WhatsApp** (lead, 26 Nov 2026):
  - Labels **Phone 1** and **Phone 2** (Phone 2 beside Phone 1).
  - **Mobile 1** and **Mobile 2**, each with a tick box **"On WhatsApp"**: ticked → the number shows with the
    **WhatsApp icon** wherever it is printed or shown; not ticked → it shows as a plain **mobile** (mobile icon, no
    WhatsApp), e.g. a number not on WhatsApp or one the school does not want people to WhatsApp.
- R18-3. **Academics → Timetable → Bell times — several sets of bell times** (lead, 26 Nov 2026): the bell times
  differ by class and by campus, e.g. Play Group to Two one set; Three to Five another (girls campus); Six to Ten
  another, and for Six to Ten the boys campus and the girls campus each their own. To do: under Bell times, add
  **several bell-time sets**, each with a **name**, **from class … to class**, the **campus** (or all campuses), and
  its periods and breaks (number, start, end, break or not). Each section's timetable then uses the set that matches
  its class and campus. (Claude: a section matching no set uses the branch's general set; two sets may not cover the
  same class in the same campus — TASEMS warns. Teacher clash checks compare real clock times, since periods of
  different sets do not line up.)
- R18-4. **Short form written "Comp. Code"** (lead, 26 Nov 2026): on the exams' Marks & Results page (and, Claude:
  everywhere the short form shows — result cards, marks Excel, reports — so it is the same throughout) "COMP.code"
  becomes **"Comp. Code"**: capital C, "omp" small, a full stop, a space, capital C "Code".
- R18-5. **Marks & Results — sort by Comp. Code or Name** (lead, 26 Nov 2026): the students on the marks table can be
  put in order by **Comp. Code** or by **Name** (click the heading, or a choice above the table), so marks are typed
  in the same order as the paper sheets.

## Round 19 (27 Nov 2026) — built 27 Nov 2026 (installer v28, CHANGELOG 0.54.0)
- R19-1. **Exams & Results — Edit, Date sheet and Results still not on one line** (lead, 27 Nov 2026): on the lead's
  screen Results again drops under Edit and Date sheet although there is room beside them. All three on **one row**
  in each exam box, at the office's screen size and zoom. (Claude: since R17-7 the buttons may wrap; to fix so they
  never wrap — smaller buttons / icons, or the boxes laid out so each is wide enough — and check at the office's
  zoom, e.g. 125% on a 1366-wide screen.)
- R19-2. **Marks & Results → "Sheet to fill by hand" — totals** (lead, 27 Nov 2026, Pre-Nine Rose, Periodic
  Assessment – II): after the subjects (English, Mathematics, Urdu, Physics, Chemistry, Islamiyat, Tarjama tul
  Quran, Biology/Computer …) add **Obtained marks** and **Percentage** columns to fill; the **total marks** of the exam
  written once at the top (e.g. "Total marks: 250") — or a Total marks column too (Claude: the total once at the top
  and in the Obtained heading, e.g. "Obtained (250)", so the columns stay narrow).
- R19-3. **Marks & Results — Comp. Code order by default** (lead, 27 Nov 2026): when a section's Marks & Results
  opens, the students are in **Comp. Code order, smallest first (ascending)** — not by name; Name order stays a
  choice. The **Sheet to fill by hand**, the **marks Excel** and the **result cards** of the section come in the same
  Comp. Code order (smallest first).
- R19-4. **Sheet to fill by hand — the class teacher's name** (lead, 27 Nov 2026): at the top of the sheet, with the
  exam and the section, the **class teacher's name** (e.g. "Class teacher: …"; Claude: "—" when none is set).
- R19-5. **Subject short names** (lead, 27 Nov 2026): each subject can have a **short form**, e.g. Mathematics →
  Math, Biology → Bio, Computer → COMP, Islamiyat → I.S, Tarjama tul Quran → TQ, Summer Vacation Work → SVW. Where
  space is short the short form is used. (Claude's proposal: the short form is typed in **Setup → Classes and sections
  → Class subjects** — a "Short name" box beside each subject, network-wide, head office. Used on: the sheet to fill
  by hand, the marks table's headings, the marks Excel's headings, the date sheet grid when its columns are narrow,
  and report tables. A subject with no short form shows its full name everywhere.)
  **Lead, 27 Nov 2026: the result cards use the short names too.**
- R19-6. **Class subjects — a list in order, set by dragging; the same order everywhere** (lead, 27 Nov 2026):
  - In Setup → Classes and sections → Class subjects, a class's **ticked subjects show as a list** (the tick boxes
    stay for adding / removing).
  - The list can be **dragged up and down** to set the subjects' **order** (sequence) for that class.
  - **That order is used everywhere**: result cards, the marks table, the sheet to fill by hand, the marks Excel,
    the Edit page, reports, diary and timetable lists. E.g. Play Group now shows English, Math, EVS, Kids Book, Urdu;
    the lead wants **English, Urdu, Math, …** — set once here, it follows on every page and paper.
  - (Claude: the order stays per class; Summer Vacation Work stays at the top in the Mid-Term unless placed
    elsewhere; also "Move up / Move down" buttons for keyboards and phones, where dragging is awkward.)
- R19-7. **All the sheets to fill by hand of an exam at once** (lead, 27 Nov 2026, during the build): e.g. for
  Periodic Assessment – II, every section's sheet of the school in one PDF. Built: on the exam's **Results** page, a
  button **"Sheets to fill by hand (all sections)"** — one section per page, in class order; with a class chosen in
  the filter it gives that class's sections only.

## Round 20 (27 Nov 2026) — built 27 Nov 2026 (installer v29, CHANGELOG 0.55.0)
- R20-1. **Sheet to fill by hand — the heading on three lines** (lead, 27 Nov 2026): under the exam's name
  (e.g. PERIODIC ASSESSMENT – II) the details now run on one line ("Six-Daisy · Class teacher: … · Total marks: 250")
  and are hard to read. Put them on **three lines**:
  1. **Class: 7 (Rose)** — the class, a space, the section in brackets;
  2. **Class teacher: <name>**;
  3. **Total marks: 250**.
- R20-2. **Exam boxes — keep the words on the buttons** (lead, 27 Nov 2026, photo): v28 dropped the words "Date
  sheet" and "Results" (only icons showed) on the lead's wide screen, where the four boxes sit in one row and each
  box is narrow. Not wanted: the buttons keep their words — **Edit, Date sheet, Results** — **all on one line**.
  (Claude's mistake in v28: the boxes were made to shrink and the words hid. To fix: each box is wide enough for the
  three worded buttons — four boxes in a row only when there is room for that, else two per row — and the words
  never hide.)
- R20-3. **Sheet to fill by hand — a wider "%" column** (lead, 27 Nov 2026, photo of Play Group-Jasmine,
  Periodic Assessment – II): the % column is too narrow to write in by hand; make it wider (like Obtained).
- R20-4. **Result card in the school's own design** (lead, 27 Nov 2026: "change the result to exact same design",
  with "MASTER template" and "Example — Pre-Nine Jasmine" PDFs): rounded frame; grey round logo with THE ARQAM SCHOOLS
  (Helvetica Inserat) and the campus line (e.g. SAMANABAD CAMPUS, FAISALABAD); a "STUDENT RESULT CARD" badge; the exam
  on a black pill; Name / Code / Class / Section on a grey panel; the subjects table (No., Subject, Total marks,
  Obtained marks) with a faint logo behind; Personal qualities beside Total marks / Obtained / Percentage; Remarks;
  Teacher and Head / Principal; the address under the frame. (Claude: filled in by TASEMS — name, code, class,
  section, obtained marks, total, percentage, the ticked ratings; subject short names as decided in R19-5; the label
  "CODE" as in the design.)
- R20-5. **Date sheet PDF in the school's colour design** (lead, 27 Nov 2026: "datesheet ka design bi ya kr do", with
  Date_Sheet___Colour_A4_landscape.pdf): the same layout, colours and fonts as that file — logo and blue school name,
  DATE SHEET tab, dates / exam / session bar, blue heading row, date + red weekday column, zebra rows, "NO PAPER" row,
  note at the foot; one A4 landscape page. **Built (v29).**

## Round 21 — result card and date sheet finishing (lead, 27 Nov 2026, voice note after v29) — built (v30, 28 Nov)

- R21-1. **Result card — title block:** "THE ARQAM SCHOOLS" a little smaller; less gap between it and the campus line
  (SAMANABAD CAMPUS, FAISALABAD) so the two sit together as one block; aligned as a graphic designer would.
- R21-2. **Result card — more space between the school name and the "STUDENT RESULT CARD" badge.**
- R21-3. **Result card — room to sign (main problem):** "Teacher" and "Head / Principal" go right down, a little above
  the frame's bottom line; a clear empty space to sign between the Remarks box and those words, as in the sample.
  Spread the card's spacing so this room is there.
- R21-4. **Result card — Total marks / Obtained / Percentage boxes the same:** at the moment Total marks is the one
  highlighted (grey, large bold) and Obtained is hard to see. Make the three boxes alike; only the Obtained marks a
  little bolder / highlighted so they stand out.
- R21-5. **Date sheet — the DATE SHEET tab as in the original:** the box differs from the sent design (there: a large
  rounded curve at the top-left, the other corners only slightly rounded, a taller box, the words centred in it).
- R21-6. **Date sheet — header lower, less spacing:** the logo and DATE SHEET sit too high on the page — bring them
  down a little; less space between the header, the dates / exam / session bar and the table.
- R21-7. **Date sheet — bar text centred:** "10 – 17 November 2026", the exam name and "Session 2026-27" are not in
  the middle of their light box (height-wise) — centre them; check every alignment with a designer's eye.

## Round 22 — result card back to the earlier layout (lead, 28 Nov 2026, photo of Eshal's card) — built (v31)

- R22-1. **Result card in the earlier black-and-white layout** (the one printed for Eshal, Pre-Nine Rose, Periodic
  Assessment – II): subjects table with Total marks / Percentage rows, the ratings with boxes, Remarks on two lines.
  Header as on the v30 card — round logo with THE ARQAM SCHOOLS and the campus line, **no Urdu**. The room to sign
  between Remarks and Teacher / Head / Principal stays (R21-3). Samples sent 28 Nov; lead: "yeh wala result ka theek hai". **Built (v31).**
- R22-1a. (lead, after the samples) campus line right under the name, centred; logo and name block closer, their
  middles on one line, the pair centred on the page. Lead: "yeh wala result ka theek hai". **Built (v31).**
- R22-2. **Exam boxes — no empty space on the right** (lead, photo): the same space right of the buttons as left;
  then the fourth box (Final) comes up into the same row. **Built (v31)** with R22-5.
- R22-5. **Exam boxes — the name on one line, all boxes one size** (lead, 28 Nov: "Periodic Assessment – I" broke onto
  two lines with "I" alone): the number beside the name, the name on one line, equal room left / right / top / bottom,
  every box the same size. **Built (v31):** the buttons fill the box; four in a row when four fit with the name on one
  line (1920 px screens), otherwise two and two (1366 px laptop, or zoomed) — on a 1366 screen four in a row would need
  the name on two lines or very small, so two-and-two was chosen.
- R22-3. **Date sheet page — no logo and no "Change logo (header picture)"** (lead): the design inside the PDF is
  right. **Built (v31);** an uploaded header picture is no longer used.
- R22-4. **Date sheet PDF — DATE SHEET centred in its tab, left–right** (lead). **Built (v31):** centred both ways
  (measured).


## Round 23 — subject names: full or short (lead, 28 Nov 2026, voice note after v31) — built (v32, 28 Nov)

- R23-1. **Result cards — full subject names, never the short form**, on every exam's card (Periodic Assessment – I,
  Mid-Term, Periodic Assessment – II, Final): e.g. "English", "Mathematics", "Islamiyat", not "Math", "I.S". (Changes
  R19-5, which put short names on cards.)
- R23-2. **Sheet to fill by hand (marks sheet) — short forms** in the headings, as now (R19-5).
- R23-3. **Date sheet — short names stay** (lead, 28 Nov, voice note read as "date sheet pe bhi short naam aayenge"),
  as now (R19-5, as on the school's design).

## Round 24 — Samanabad online from the school's own computer through a Cloudflare Tunnel (lead, 28 Nov 2026) — lead: "haan ji, v32 bana daan"; built (v32)

The lead chose to put Samanabad online from the school's computer (Windows install) with a free Cloudflare Tunnel
(`tasems.thearqamschools.com` → `http://localhost:8000`). Claude checked the Windows copy against that and found what
should change in TASEMS first:
- R24-1. **Real visitor address behind the tunnel:** every request then arrives from 127.0.0.1, so the "20 failed
  sign-ins per address" lock (apps/accounts/views.py) would lock *everyone* out for 15 minutes after one person's
  20 wrong tries, and the audit log would show 127.0.0.1 for all. Use the `CF-Connecting-IP` header — only when the
  request comes from the local tunnel.
- R24-2. **Online setting in the Windows copy:** a switch (in `config.env`, e.g. `PUBLIC_URL=https://tasems.thearqamschools.com`)
  that makes the session and CSRF cookies https-only for that address and adds it to the trusted origins, while the
  office network (http://192.168.x.x:8000) keeps working.
- R24-3. **TASEMS starts by itself** when the computer starts (Windows Startup), so a power cut does not leave it off.
- R24-4. **Daily backup copied off the computer** (e.g. to a USB or Google Drive folder), checked by the principal.

## Round 25 — Staff mobile app (Android, .apk installed by the school) (lead, 1 Dec 2026) — pages built (v34); .apk after the lead approves the pages

Lead's words (voice note): a mobile app for teachers — in fact for all staff — linked to TASEMS, showing only their
own things; most staff use Android; not on the Play Store / App Store for now: the school installs the .apk itself.
- R25-1. **My attendance:** each day — the time I came, the time I left (machine punches), late / early / absent;
  the month at a glance.
- R25-2. **My leaves:** leaves taken and left (by type), my leave requests.
- R25-3. **Attendance bonus:** for every staff member — whether I am eligible this month (bonus for my designation,
  no absence, no half day so far) and, after payroll, whether I got it.
- R25-4. **My classes:** which class / section I am class teacher of; which lectures I teach in which classes.
- R25-5. **Today, from the timetable:** once the timetable is set, "today: <subject>, <class>, <from>–<to>" for each
  of my periods, and "I am class teacher of <class>".
- R25-6. **Students' attendance:** the class teacher marks the attendance of her own class from the app.
- Staff see nothing else (no other staff, no fees, no other classes).

Claude's plan (to agree with the lead before building):
- A mobile part of TASEMS for staff (`/staff-app/`, phone-sized pages, own sign-in, only the R25 pages), installable
  from the browser like the parents' portal — and the same pages wrapped as an Android **.apk** (a "trusted web
  activity" shell, the TASEMS icon, opens `https://tasems.thearqamschools.com/staff-app/`). Data stays in TASEMS:
  no second database, nothing to sync, works the day the app is installed.
- Needs TASEMS online (Round 24 tunnel); when the school computer or its internet is off, the app shows "TASEMS is
  not reachable" — the same limit as the website.
- Every staff member needs a TASEMS login linked to their staff record (R17-5 lets the office make them).
- Questions for the lead: sign-in on the phone (Comp./staff code or mobile number + password; two-step code or
  not); stay signed in for how long; one app for every campus later or only Samanabad now.
- Lead's answers (1 Dec 2026): sign-in with **mobile number + password**; **no two-step code**; **stay signed in until
  the app is removed** (or signed out); **Samanabad only** for now. (Claude: each staff member's mobile number must be
  unique in TASEMS; the office can end a lost phone's sign-in by giving that person a new password; the app sign-in
  opens only the R25 pages, so the two-step rule for office logins stays as it is.)

## Round 26 — one staff member's whole month of attendance on one page (lead, 1 Dec 2026) — built (v35)

- R26-1. **Edit a whole month for one employee:** today the monthly sheet (Staff → Attendance → Monthly sheet) can
  only be corrected date by date. Wanted: on the staff member's own page (and from the monthly sheet) an **"Edit
  attendance"** button that opens the month for **that one person** — every day on one page with its status (Present /
  Late / Half day / Absent / Leave / Off / Holiday), In and Out time and a note — set by hand and saved at once.
- Who: the master login and anyone given the right (the existing "correct staff attendance" permission,
  `hr.change_staffday`). Days changed this way are kept as corrected by hand (the machine does not overwrite them),
  with who changed them, as with today's single-day correction (`hr.services.correct_day`).

## Round 27 — class teachers' sheet and employee code beside the class teacher (lead, 1 Dec 2026) — built (v35)

- The class teacher setting stays where it is: Setup → Classes and sections (lead: "chalo yahi ho jaye").
- R27-1. **Class teacher with the employee code:** on Setup → Classes and sections the class teacher is shown as
  **"(EMP.code) Name"** — the code in brackets before the name.
- R27-2. **Class teachers' sheet — PDF / print and Excel** (button on Setup → Classes and sections): one row per
  section — Class, Section, Boys / Girls (mixed, boys, girls), Campus, Class teacher "(EMP.code) Name", Strength
  (students now), Capacity. A section with **no class teacher has an empty space** to write the name by hand.

## Round 28 — apply for leave from the staff app (lead, 1 Dec 2026) — built (v36)

- (Lead's phone shows the staff app working on v35: sign-in and the Leave tab.)
- R28-1. **"Apply for leave" button** on the staff app's Leave tab. The form: which leave (Casual, Sick, Other … —
  the leave types set up in TASEMS), from date, to date, and an open box for the reason / details. Sent as a
  **pending** leave request.
- R28-2. **Approved in TASEMS** by the principal, the director (master login) or the admin who has the right to
  approve leave (Staff → Leave, as today's leave requests). The staff member sees the status (Pending / Approved /
  Rejected) under "My leave requests" in the app, and can withdraw a pending one.

## Round 29 — month picker: open with one click, change at once (lead, 1 Dec 2026) — built (v36); lead: "haan ji har jagah laga dein"

- R29-1. **The month box opens on a click anywhere on it**, not only on the small calendar icon (Staff → a person →
  Attendance; Edit attendance).
- R29-2. **No "Show" button:** choosing a month updates the page at once (today: pick November, then press Show).
- R29-3. **A nicer calendar:** a neat month picker (year with ‹ › and the twelve months) in TASEMS's own look.
- Where: the staff member's page and Edit attendance (asked); Claude: the same picker on every page with a month box
  (Monthly sheet, My attendance, Payroll, Fees vouchers / royalty, Income & expenses, Reports, Hifz report) so they
  all work alike — to confirm with the lead.

## Round 30 — "Download app" on the staff app's sign-in screen (lead, 2 Dec 2026) — built (v37; the .apk itself still to make)

- R30-1. A **Download app** button low on the sign-in screen: tapping it downloads the Android app (.apk) so a staff
  member can install it. (Claude: needs the .apk first — R25's next step. TASEMS will serve the .apk file itself from
  `/staff-app/download/`; until it exists the button installs the app from the browser ("Add to home screen").)

## Round 31 — "About me" tab: personal information, change requests, photo (lead, 2 Dec 2026) — built (v37); lead agreed to Claude's points ("haan ji theek hai")

- R31-1. A fifth tab **About** in the staff app: the staff member's own personal information — name, father's /
  husband's name, CNIC, date of birth, mobile, other phone, e-mail, present and permanent address, qualifications,
  certificates, experience, joining date, designation, EMP.code.
- R31-2. **Edit = a change request:** the staff member changes or adds anything (a new number, a new degree, a missing
  detail) and sends it; it is **not** saved on the record straight away. The office sees the request in TASEMS (what
  is now → what is asked), **approves** (then the record changes) or rejects it.
- R31-3. **Photo:** the staff member adds or changes their own picture (from the phone camera or gallery) — also
  through the same approval. (TASEMS has no staff photo yet: a photo field is added to the staff record and shown on
  the staff member's page.)
- To confirm with the lead: who approves (principal / director / admin with the staff-records right, as for other
  staff edits); fields the staff member may not change (e.g. designation, joining date, EMP.code — shown, not editable).

## Round 32 — leave requests: a count on the menu for those who approve (lead, 2 Dec 2026) — built (v37) with the dashboard line

- R32-1. **A number on the menu:** Staff → **Leave** shows a small red badge with the number of leave requests waiting
  (e.g. **1**) — only for people who may approve leave (master login, director, principal, an admin given the right).
  Also on **Staff** (the group heading) while the group is closed, so it is seen from any page.
- R32-2. Claude's suggestion for a better process (to confirm): a line at the top of the dashboard — "2 leave requests
  are waiting for approval" — that opens Staff → Leave; there each request has **Approve** and **Reject** side by
  side (with an optional note), so the office decides in one click without opening each one. The count updates when
  the page is opened or refreshed (no outside notification service; TASEMS sends no SMS / e-mail).
- R32-3. Approving stays in the **desktop TASEMS** (principal, director, admin). The staff mobile app stays as it is
  — for every staff member's own things (lead: "staff ki app abhi rehne dein same hai").

## Round 33 — staff app UI / UX (lead, 2 Dec 2026) — screenshots approved ("haan ji theek hai"); built (v38)

- R33-1. **About fell to a second row** of the tab bar on the lead's phone: the tab bar keeps 4 tabs (Today,
  Attendance, Leave, Classes); a **⋮ menu** at the top right (beside "The Arqam Schools") holds **About me, Change
  password, Language (English / اردو — moved there from the top bar), Install app, Sign out**.
- R33-2. **Change password:** the office gives the first password; the staff member sets their own from ⋮ → Change
  password.
- R33-3. **About:** the photo small and round at one side (like Facebook), name / code / designation beside it;
  each detail on one line — label on the left, value beside it (not under it); neater cards.
- R33-4. **"Full name (Urdu)" removed** from the staff app and from staff details (not needed for staff).
- R33-5. Claude to look at every page as a mobile-app developer and propose further improvements; screenshots to the
  lead before building.

## Round 34 — Pre-School PA-II results "direct upload" (lead, 2 Dec 2026) — built (v39)

- Lead sent the scanned award lists (34 pages, Play Group to Class Two, 19 sections, 425 students) and asked to put
  them into TASEMS directly, empty where a mark is missing. Claude cannot reach the school's TASEMS, so: Claude read
  every page into one Excel (row per student per subject) and added **Results → Import award lists (Excel)**, which
  takes that one file for all sections, checks it and saves on one press. Quarter marks are now accepted (also
  settles the Pre-Nine Jasmine question).


## Round 35 — a paper with marks cannot be removed (lead, 3 Dec 2026) — built (v41)

- Prep had "E.V.S" and "E.V.S + I.S" in PA-II. The lead removed E.V.S from Class subjects (it went) and emptied its
  total marks on the exam's Edit page — the paper stayed ("has marks entered; it was kept"), also after clearing the
  marks on the marks page.
- Why: (1) TASEMS never deletes a paper that has marks (marks are kept safe); (2) emptying a cell on the marks page
  means "not entered yet" and does not delete a saved mark — so the marks stayed and the paper stayed. Class subjects
  only decide which subjects new papers are made for; existing papers keep their marks.
- Proposed: on the exam's Edit page, a paper with marks gets "Remove with its N marks" (asks to confirm, principal
  only, audited); and on the marks page an emptied cell removes that saved mark.
- Also fixed now (in the code, next installer): the award-list import puts "E.V.S + I.S" on its own paper when a
  class has both "E.V.S" and "E.V.S + I.S" (exact name first).

## Round 36 — moving a student to another section / class, with history (lead, 3 Dec 2026) — built (v41)

How it is now (checked by Claude): a fee voucher already belongs to the **student** (Comp. Code); its "section" is
only a label of where the student was when the voucher was made. Moving a student today = editing the student's
section (the old section is not kept anywhere except the audit log), and the old vouchers keep the old label — which
then stops the old section from being deleted.

Proposed (school-system practice):
- R36-1. **Students → a student → "Move to another section / class"**: new class and section, the date it counts
  from, and a reason (e.g. parents' request, section full, wrong section at admission). Roll number in the new section.
- R36-2. **Section history** on the student's page: "Tulip → Rose, from 3 Dec 2026, reason …, by …"; kept for good.
- R36-3. What moves with the student: attendance, marks and results stay with the student (each day / paper keeps
  the section it was taken in, so old registers and award lists stay correct); **fee vouchers not yet paid are
  relabelled to the new section**, paid ones keep their old label (receipts as printed). A class change uses the new
  class's fee rates from the next voucher.
- R36-4. **Move a whole list at once** (Students → select several → Move) for splitting or merging sections.
- R36-5. Deleting a section: allowed when no student is left in it; vouchers still labelled with it are relabelled
  to each student's current section (asked to confirm; principal only; audited) — fits Round 35's question.
- R36-6 (lead, 3 Dec 2026): "Husband's name" → "Spouse's name" everywhere for staff. Built (v41). The hiring Excel
  template keeps its column heading "Father / Husband Name" so CV files already filled still import.

## Round 37 — the staff app as an Android .apk (lead, 3 Dec 2026: "ab apk bana daan") — built (TASEMS-Staff 1.0)

- Built in the cloud session with Ubuntu's Android tools (Google's own Android download site is not reachable from
  it): a WebView app, package `pk.thearqam.staff`, Android 6+, signed with a new school key given to the lead.
  Not tried on a real phone by Claude (no phone or emulator in the session) — the lead installs and checks.


## Round 38 — filters on staff attendance, and the PDF / Excel / print of what is shown (lead, 3 Dec 2026) — **built 17 Dec 2026** (lead: "jitne task reh gaye hain complete kar lo"; installer v70)

- R38-1. **Staff → Staff attendance** (the day) and **Staff → Monthly sheet**: filters above the table — **designation**
  (e.g. only Teachers, only Sweepers), **staff type** (teaching / Hifz / office / support), **campus**, and **status
  of the day** (present / late / absent / leave …, on the day page) — and a name / EMP.code search.
- R38-2. **PDF, Print and Excel follow the filters**: what is shown on the page is what is printed, with the filter
  written under the title (e.g. "Designation: Teacher").
- R38-3. **"Get attendance now" on Staff → Staff attendance** (lead, 3 Dec 2026): the same button as on Staff
  attendance → Machines, so the machine(s) can be read from the day page itself; the page shows the new punches at
  once. (For people allowed to read the machines; one button reads every machine in use.)
- R38-4. **Exam → Edit: "Remove" as its own column** (lead, 3 Dec 2026): instead of the tick under the total marks, a
  last column headed **Remove** after Question paper; in a paper's row with marks a tick box, and under it "with its
  marks (N)"; rows without marks leave it empty (emptying the total still removes those). Laid out to match the table.
- R38-5. **Subject order on the marks table / result card not as set** (lead, 3 Dec 2026, screenshots of Four):
  Class subjects and the Edit page show English, Urdu, Math, Science, Computer, Islamiyat; the marks table shows I.S
  after Math. Claude checked the code (all three use the same class order) and the demo (order correct). Likely cause
  in the school's data: the same subject entered twice (the Add list shows Islamiyat, Science, Computer and Al-Quran
  twice), so a paper can point at the other copy, which is not in the class's order. Proposed: papers fall back to the
  class order by subject **name** when the copy differs, and Setup → Class subjects gets "Merge duplicate subjects"
  (moves papers, marks and class lists to one copy, after asking).

## Round 39 — the school's bell times and timetables into TASEMS (lead, 3 Dec 2026) — **closed 17 Dec 2026**: done through Rounds 41, 43, 60 and 68 (the school's Monday–Thursday and Friday bell times loaded from the Bell times page; timetables entered in Change timetable)

- Bell times for Mon–Thu and **Friday** (shorter day) by campus and class group, and section timetables with
  teachers — kept in docs/school-data/bell-times-2026-12.md.
- TASEMS today: bell-time sets by class range and campus (R18-3) but **one set of times for every day**; no
  Friday-only times. Needed: a "Friday" (or per-day) version of a bell set, and an "Import timetable (Excel)" so
  Claude's transcription of all sections' timetables is uploaded once.

## Round 40 — Timetable, teacher lectures and leave substitutions (design only, 3 Dec 2026)

Lead asked for a report first: how timetables run now and how TASEMS will run them. Report published (private artifact).
Planned: bell plans per day (Mon–Thu / Friday) with per-section override; activity slots; teacher per cell; clock-time
clash rule; staff app shows lectures and substitutions; leave approval lists the teacher's lectures with free teachers
to pick as substitutes; "Today's substitutions" page; timetable Excel import; school-design PDFs.
Winter poster received: Class 6/7 is 8:30–1:45; Hifz follows Prep–10th; bell plans need a Winter/Summer season.
Waiting on the lead's answers (Class 2 Friday end 11:45 vs 12:00, break positions, teacher lists, who assigns substitutes, absences
without leave, activity teachers, remaining timetables). **Not built — waiting for "kar do".**
- 3 Dec: lead asked to reduce the bell schedules (11 today: 6 Mon–Thu, 5 Friday) with 5–10 minute adjustments, school
  start/end times fixed, no Saturday bells. Proposal sent as Excel: **A = 2 plans** (one Mon–Thu: Assembly, 20-min
  morning period, P1–P4 30 min, Break 11:00–11:15, P5–P8 35 min, Dispersal; PG & Nursery leave after P7 at 1:00 — and
  one Friday: 6 × 30, Break 10:40–10:50, PG & Nursery leave 11:45), or **B = 3 plans** (6–10 keep 8 × 35 before the
  break). Waiting for the lead's choice, common vs staggered break, use of the morning period, Friday assembly manual.
- 3 Dec (later): lead confirmed Rose/Jasmine = girls, Pansy/Daisy = boys, and breaks must stay **in portions** (not one
  common break). Revised proposal: **4 bell groups**, each with a Mon–Thu and a Friday version — G1 PG/Nursery/Prep/1–2
  (break 10:45 / Fri 10:25), G2 Classes 3–5 (11:20 / Fri 10:50), G3 Girls 6–10 (11:00 / Fri 10:40), G4 Boys 6–10
  (11:35 / Fri 11:10). G2–G4 unchanged; only Group 1 adjusts 5–10 min. Waiting for the lead's OK.
- 4 Dec: Classes 3–5 also need separate boys and girls breaks → **5 groups**. Girls 3–5 keep today's times (break
  11:20 / Fri 10:50). New Group 5 Boys 3–5: break after P5, Mon–Thu 11:50–12:05, Friday 11:20–11:30 (L5 +5, L6 −5).
  Break order: G1 10:45 → Girls 6–10 11:00 → Girls 3–5 11:20 → Boys 6–10 11:35 → Boys 3–5 11:50 (Fri 10:25, 10:40,
  10:50, 11:10, 11:20). Waiting for the lead's OK.
- 4 Dec (final direction): drop the "groups" idea; **keep each portion's existing schedule and only move its break**,
  5 minutes apart, youngest first. Mon–Thu (15 min): PG/Nursery/Prep/1–2 10:45, Girls 3–5 11:05, Boys 3–5 11:25,
  Girls 6–10 11:45, Boys 6–10 12:05. Friday (10 min): 10:15, 10:30, 10:45, 11:00, 11:15. Off: PG & Nursery 1:00 / Fri
  11:45, others 1:45 / Fri 12:00. Lectures next to the break move ±5 min (Girls 6–10 Friday L6 +10). Excel sent.
- 4 Dec (revision): Al-Quran is an ordinary period (no separate name/slot). Break order now Girls 3–5 → Girls 6–10 →
  Boys 3–5 → Boys 6–10 (Mon–Thu 11:05, 11:25, 11:45, 12:05; Fri 10:30, 10:45, 11:00, 11:15). Class 1–2 Mon–Thu ends
  with Dispersal 1:35–1:45. Friday: every class has a 10-min Dispersal before its off time (PG & Nursery 11:35–11:45,
  others 11:50–12:00). Timeline cells show the time and "(N min)".
- 4 Dec (decision): **drop the new plans; keep the school's own schedules and update them**: Al-Quran is a normal
  period; "P" everywhere (no "L"); every class ends with a 10-min Dispersal before its off time (Mon–Thu and Friday);
  PG & Nursery Mon–Thu break 10:45–11:00 (same as Prep–Class 2); other breaks as they are. File:
  Bell-times-school-ke-schedules.xlsx. Friday PG & Nursery blocks still missing.
- 4 Dec (refined): **PG to Class 5 share one set of bells** (Classes 3–5 pattern), Mon–Thu and Friday, break
  10:45–11:00 for all of them. PG & Nursery activities fitted into periods (P1 Board Reading + Activity, P2 Book Work,
  P3 EVS, P4 Note Book, P5 Note Book + Kid's Book, P6 Reinforcement, Wrap up, Dispersal 12:50–1:00). Prep added to
  Friday (same as Class 2). No overlapping breaks: Mon–Thu juniors 10:45 → girls 6–10 11:00 → boys 6–10 11:35; Friday
  juniors 10:45 → girls 11:00 → boys 11:10.
- 4 Dec (FINAL, lead's own edit): Mon–Thu PG–Class 5: P1–P3 35 min, Break 10:45–11:00, P4–P7 30 min, P8 1:00–1:35,
  Dispersal 1:35–1:45 (PG & Nursery P7 Revision + Wrap Up 12:30–12:50, Dispersal 12:50–1:00). Girls 6–10 break
  11:00–11:15, Boys 6–10 11:35–11:50 (unchanged). Friday PG–Class 5: P1–P3 35, Break 10:45–11:00, P4/P5 25 min,
  Dispersal 11:50–12:00 (PG & Nursery Wrap Up 11:25–11:35, Dispersal 11:35–11:45); Girls 6–10 P5 10:40–11:00, Break
  11:00–11:15, P6 11:15–11:50; Boys 6–10 P5 10:40–11:15, Break 11:15–11:30, P6 11:30–11:50. All text in English,
  Poppins. Excel + PDF sent (Arqam-School-Timings-Winter). These are the bell times TASEMS should use.

## Round 41 — Lock bell times; Timetable feature with subject + teacher per period (4 Dec 2026)

Lead: lock the final winter bell times and put them in TASEMS. Classes: Play Group, Nursery, Prep, One–Seven,
Pre-Nine (= Class 8), Nine, Ten; sections Rose, Jasmine, Daisy, Pansy (as in the system). Sent first: a hand-fill form
for every class and section (52 pages, Excel + PDF): Period, Mon–Thu time and minutes, Monday–Thursday boxes with
"Subject" and "Teacher" lines, and a Friday column with Friday's own times.
Then build a **Timetable** feature (proposed flow, waiting for the lead's OK):
1. Bell times: 6 bell sets (PG & Nursery, Prep, Class 1–2, Classes 3–5, Girls 6–10, Boys 6–10), each with a Mon–Thu
   and a Friday version (per-day periods), loaded once from the final sheet; sections attach by class range and
   Girls (Rose, Jasmine) / Boys (Pansy, Daisy).
2. Timetable page: pick class + section → the same grid as the paper form (periods down, Monday–Friday across, Friday
   with its own times). Each box: Subject dropdown (that section's subjects) + Teacher dropdown (staff), filled
   automatically from the section's subject teacher; "copy Monday to Tue–Thu" button.
3. Clash rule on save: a teacher cannot be in two sections at overlapping clock times (box turns red with the name of
   the other section).
4. Teacher view + staff app "Today" use these lectures. Print / PDF in this design; Excel import of the filled forms.

**Approved 4 Dec ("haan ji theek hai, ab kar do") — built in v42:** points 1–3 and the teacher view. Bell sets now
have Boys / Girls and per-day periods (Every day / Mon–Thu / Friday) with a note (e.g. "Board Reading + Activity");
"Load school bell times" on Timetable → Bell times (or `manage.py load_bell_times <branch code>`) loads the six final
sets. Each lecture box has Subject + Teacher dropdowns (blank teacher = the section's subject teacher), copy Monday to
Tue–Thu, and the clash rule checks the chosen teacher. Still to do: PDF print in the paper-form design and Excel
import of filled forms.

## Round 42 — Staff app "About me": Emp. C label, lighter values, Education and Experience (4 Dec 2026)

Lead (noted, waiting for "kar do"):
1. Employee code label: write **"Emp. C: 7"** (label, colon, code).
2. Personal information: the values next to Full name, Spouse, etc. the same size as the label, bold but lighter than
   now.
3. After "Last qualification" add **Education**: levels Matric, Inter, Bachelors, Masters, PhD (as set in the system),
   and under it **Certificates and courses**. After Education add **Experience**. Design left to us; teachers can add
   and update these themselves from the staff app.
4. "These are set by office" goes in small text in brackets after the "At school" heading.

**Approved 4 Dec ("haan ji, Round 42 ab kar do") — built in v43:** all four points. Education (levels from the
system), Certificates and courses and Experience are saved straight away by the staff member (audited), with + Add,
change (pencil) and Remove; personal details still go to the office for approval.

## Round 43 — Lead's edit of the winter bell sheet (4 Dec 2026)

Lead sent back Arqam-School-Timings-Winter.xlsx with changes (no message; noted, waiting for "kar do"):
1. **Classes 3–5, Monday–Thursday:** P4 10:45–11:15 (30 min), **Break 11:15–11:30**, then P5 11:30 as before (was
   Break 10:45–11:00, P4 11:00–11:30). Friday unchanged.
2. **Play Group & Nursery:** activity names removed from the periods (Board Reading + Activity, Book Work, EVS,
   Notebook, Notebook + Kids' Book, Reinforcement, Revision + Wrap Up); just P1–P7. Friday "Wrap Up 11:25–11:35" is now
   **P5 11:25–11:35 (10 min)**.
3. Spacing inside some cells changed (layout only).
Still to match: the Summary sheet (Classes 3–5 Mon–Thu break 11:15–11:30), the note "PG to Class 5 follow the same
bells", the hand-fill forms (Classes 3–5, PG & Nursery), and TASEMS bell times (Classes 3–5 set; PG & Nursery notes).
- 4 Dec (lead, voice note): Monday–Thursday in the sent file is final. **Friday:** breaks in the same order as
  Mon–Thu — PG to Class 2 first, then Girls 6–10, then Classes 3–5, then Boys 6–10 (Boys' break is too late now).
  Girls 6–10 and Boys 6–10 Friday break **10 minutes**. Manage class timings around it.
  Proposed Friday (waiting for "kar do"): PG–Class 2 P1–P3 30 min (9:00–10:30), Break 10:30–10:45, P4 10:45–11:20,
  P5 11:20–11:50 (PG & Nursery P4 10:45–11:15, P5 11:15–11:35, Dispersal 11:35–11:45); Girls 6–10 P1–P3 30 min,
  P4 10:10–10:45, Break 10:45–10:55, P5 10:55–11:25, P6 11:25–11:50; Classes 3–5 P1–P3 30 min, P4 10:30–10:55,
  Break 10:55–11:10, P5 11:10–11:50; Boys 6–10 P1–P5 30 min (8:40–11:10), Break 11:10–11:20, P6 11:20–11:50.
  Assembly 8:30–8:40 and Dispersal 11:50–12:00 as before.
- 5 Dec: lead approved the Friday proposal ("ye time table theek lag raha hai"). Hand-fill forms (52 pages, Excel +
  PDF) rebuilt on the new Mon–Thu (Classes 3–5 break 11:15–11:30) and Friday times. TASEMS bell presets still to be
  updated (waiting for "kar do").
- **Approved 5 Dec ("haan ji, Round 43 bhi kar do") — built in v47:** TASEMS bell presets now match the approved sheet
  (Classes 3–5 Mon–Thu break 11:15–11:30, PG & Nursery without activity names, new Friday times). Loading again over
  sets that timetables use updates the times in place and keeps subjects and teachers.

## Round 44 — Staff app About me, more (5 Dec 2026)

Lead (voice note; noted, waiting for "kar do"). Some points repeat Round 42 (already in v43: Education /
Certificates / Experience with + Add, values same size as label, "(These are set by the office.)" next to "At school")
— the lead may still be on v42 or older.
1. Code label is **"Emp. Code: 7"** (E capital, "mp" small, dot, space, "Code", colon), under the name; replaces
   "Emp. C".
2. Show the **Biometric ID** (attendance machine ID) in the app (At school).
3. Show the **current salary** (At school / a Salary row).
4. A **Notes** field on education, certificate/course and experience entries.
5. Values (Full name, Mobile, Other phone…) smaller; overall more user-friendly; keep Joining date.

**Approved 5 Dec ("haan ji, Round 44 kar do") — built in v44:** all five points.

## Round 45 — Users and roles: staff app logins, layout; forgotten passwords (5 Dec 2026)

Lead sent a screenshot of Setup → Users and roles (staff-app logins with "—" for mobile and role; Username / Mobile
right-aligned under left-aligned headings; TAS-master with no role). Proposed: "Staff app only" badge and mobile from
the staff record; filter Office logins / Staff app logins / All; left-align columns; show TAS-master's real role.
Lead (5 Dec, for the next update): the master login (TAS-master; maybe also the principal) should **see users'
passwords** on this page, so a forgotten password can be read out.
Our advice (agreed with the lead before building): TASEMS keeps passwords only as one-way hashes, so they cannot be
shown, and keeping readable passwords would let anyone with the master login (or a copy of the database / backup)
read every password. Instead: **"Reset password"** for the master (and principal, if wanted) on the user's page and in
the staff record → TASEMS makes a new temporary password, shows it **once** to copy / send on WhatsApp, and the person
must set their own at the next sign-in; the reset is recorded in the audit trail.
Approved 5 Dec ("haan ji, Round 45 bhi kar do") — built in v46: staff app logins listed with "Staff app only" badge and
mobile; Kind filter; left-aligned columns; "Main admin · All of TASEMS" badge; Reset password in the list (Head Office
admin / main admin; branch owner and principal only view) with the temporary password shown once and **Send on
WhatsApp**. Forced password change at the next sign-in is **not** built yet.

## Round 46 — Staff app About me: Education / Courses / Experience design, fewer buttons, back button (5 Dec 2026)

Lead (voice note; noted, waiting for "kar do"): the Education, Certificates and courses and Experience parts do not
match the rest of the screen (the order/sequence looks off); too many buttons (+ Add on top and an edit button on every
row) — fewer, e.g. one Edit button on top that opens a page where everything is edited; the "‹ About me" back button
on the add/edit pages should be better. Repeated: "Emp. Code: 7" (not "Emp. C") and Biometric ID under At school —
both already in v44 (the lead may still be on v43).
Proposal:
1. Education, Certificates and courses and Experience each as its own card in exactly the Personal information style
   (uppercase heading, one line per entry: level / name on the left, degree · institute · year on the right, notes
   small underneath). No buttons on the rows.
2. One small pencil button at the top right of each card (like the one on the profile card) → "My education" /
   "My courses" / "My experience" page: entries listed as tappable rows (tap = change or remove) and one wide
   "+ Add" button at the bottom. Empty card: one line "Nothing added yet — tap ✎ to add".
3. Order: profile → Personal information → Education → Certificates and courses → Experience → At school → "Change or
   add my details".
4. Back: a clear back bar at the top of the inner pages (arrow + "About me", full-width tap area, same look on every
   inner page of the app).

**Approved 5 Dec ("haan ji, Round 46 kar do") — built in v45:** points 1–4 as proposed.

## Round 47 — Duplicate subjects: merge them (lead, 8 Dec 2026, three screenshots) — **built v51**

Lead's screenshots: Django admin → Subjects shows 26 subjects, seven of them twice — Al-Quran, Computer, English,
Islamiyat, Mathematics, Science, Urdu: one copy with a word code (`al-quran`, `computer`, `english` …, TASEMS's own)
and one with a number code (17, 9, 1, 4, 3, 10, 2 — from the school's earlier entry). The lead ticked the seven
word-code copies and chose "Delete selected subjects": Django refused ("Cannot delete subjects") because Four's class
subjects and its Periodic Assessment - II papers (with marks) use them — **nothing was deleted**. Setup → Class
subjects → Ten shows both copies of each in the Add list (highlighted). This is the cause of R38-5 (Four's I.S out of
order on the marks table).
Proposal: **Setup → Class subjects → "Merge duplicate subjects"** (for Head Office admin / main admin):
1. Lists subjects whose names match (ignoring case and spaces), each copy with where it is used: classes, papers,
   marks, timetable lines, subject teachers, diary entries, ratings.
2. Choose the copy to keep (pre-chosen: the one with more use; Four's results use the word-code copies). Merge moves
   everything from the other copy onto it, then removes the other copy; recorded in the audit trail.
3. Where both copies are on the same class (or have a paper in the same exam for the same class, or the same
   section's teacher) TASEMS keeps one: the class keeps its place in the order; two papers with marks are **not**
   merged automatically — the screen names them so the office decides.
4. The Add list on Class subjects then shows each subject once; the marks table / result card order follows the class
   order again (R38-5).
Do not delete subjects from the Django admin meanwhile.
- 8 Dec (lead, voice note): these subjects were deleted many times but **keep coming back** as duplicates; Four
  shows them again. **Cause found:** every time TASEMS starts, the Windows launcher runs `seed_tasems`, which
  re-creates the seven starter subjects (English, Science, Mathematics, Computer, Islamiyat, Urdu, Al-Quran — word
  codes) and puts them back on **Four's class subjects in their original order** (also undoing any change to Four's
  order — part of R38-5). Proposed fix (part of Round 47): the starter subjects and Four's list are made only on a
  brand-new TASEMS (no subjects yet / Four has no subjects); after that TASEMS never adds them back or changes Four's
  order. Then the merge above, once, removes the duplicates for good.
- 9 Dec (lead, voice note): merge all seven that come twice — **Al-Quran, Computer, English, Islamiyat, Mathematics,
  Science, Urdu**. The code shown must be **the school's own numbering** (the number-code copies: 1, 2, 3, 4, 9, 10,
  17), **not the word codes** (`english`, `urdu` …). So the copy kept is the number-code one; the word-code copy's
  classes, papers and marks move onto it. Lead: "note kar lein abhi — nayi build banani, us mein ye bhi changing
  karni" → include in the next build (with the seed fix above so the word-code copies do not come back).

## Round 48 — Staff app in Urdu: three small fixes (found 7 Dec 2026 while making the Urdu user guide) — **built** (lead, 10 Dec: "haan ji, Round 48 bhi kar do"); in the next installer

Seen on the Urdu screenshots of the staff app (lead: "abhi na banayein, bas note kar lein", 8 Dec):
1. Lecture times show reversed in Urdu on **Today** and **My classes** (e.g. "09:35–09:00" for 09:00–09:35): the
   time range needs to stay left-to-right (`.sa-time`).
2. "New password confirmation" on Change password is not translated.
3. "Old password" shows "پرانا لفظ اجازت" (Django's own wording): should be "پرانا پاس ورڈ".
After the fix: retake the Urdu screenshots and resend the Urdu staff app guide. **Done 10 Dec:** times read 09:00–09:35
in Urdu; labels "پرانا پاس ورڈ", "نیا پاس ورڈ", "نیا پاس ورڈ دوبارہ"; the user manual remade with the new screenshots.

Also made 7–8 Dec (not code): **TASEMS Staff App user guide** PDFs, English (12 pages) and Urdu (11 pages) — download
link and QR code, install steps, first-time password by WhatsApp to 0339-2406479 (name + mobile number), "works during
school timings only", every screen, updates, problems and answers, contacts.

## Round 49 — Staff app: my salary history (lead, 8 Dec 2026, voice note) — **built 17 Dec 2026** (lead: "jitne task reh gaye hain complete kar lo"; installer v70)

Lead: the staff app should show the salary history — for each month how much salary was made, how much the person has
received, and how it was received (cash or otherwise).
What TASEMS already keeps (Payroll): for each **finalised** month a payslip (monthly salary, unpaid days, attendance
bonus, GP Fund, EOBI, advance and security cuts, other deduction / addition, **net pay**) and, once the office records
it, the **payment** (amount, date paid, **Cash / Bank transfer / Online (JazzCash / Easypaisa)**, reference); advances
with their monthly cuts.
Proposal: a **"My salary"** page in the staff app (from About me → At school → Monthly salary, and the ⋮ menu):
1. One line per finalised month, newest first: month, **salary made** (net pay), **received** (amount, date, Cash /
   Bank / Online) or **"Not paid yet"**.
2. Tap a month → the payslip: salary, cuts and additions line by line, net pay, and the payment.
3. Advance (if any): amount taken, cut so far, still to cut.
4. Only the person's own figures; only finalised months (a month being worked on or cancelled is not shown).
Questions for the lead before building: show it to every staff member, or only some designations? Show the
cuts in detail, or only net pay and received?
- 8 Dec (lead's answers): **every staff member** sees it; show **only net salary and the salary received** (no cuts
  line by line). So point 2 (payslip detail) is dropped: each month shows net salary, received amount, date and how
  (Cash / Bank / Online), or "Not paid yet". Advance (point 3): not asked — leave out unless the lead wants it.
  Still noted only (waiting for "kar do").

## Round 50 — Employee code made by TASEMS (lead, 8 Dec 2026, screenshot of Staff → Add staff member) — **built v49**

Lead: the **Employee code** should be generated automatically and be unique (today it is a required box the office
types in; the screenshot shows "Please fill out this field").
Today: TASEMS already refuses a code used twice **in the same branch** (database rule); the code is typed by hand.
Proposal:
1. On **Add staff member** the code is filled in already with the **next number** for the branch (highest number
   used + 1, e.g. after 41 → 42); the office just saves. The box stays changeable for keeping an old code; a code
   already used shows a clear message instead of saving.
2. Also on the staff Excel import and CV → staff (Hiring): an empty code gets the next number.
3. Existing staff keep their codes.
Question for the lead: unique **within each branch** (as now — branch A and branch B may both have code 7), or
**across all branches** (one series for the whole network, e.g. 1001, 1002 …, or with a branch prefix)?
- 8 Dec (lead's answer): **one series across all branches, with a branch prefix.** So: each branch gets a short
  **staff code prefix** (e.g. SMB for Samanabad), set by head office in Setup → Branches; the number is one running
  series for the whole network (the next free number anywhere), so a code looks like **SMB-1001**, the next new staff
  member in another branch **GLB-1002**. A code is unique across all branches (database rule network-wide, not only
  per branch). Still to confirm when building: each branch's prefix letters and the starting number; existing staff
  keep their current codes unless the lead asks to renumber. Noted only (waiting for "kar do").

**Built (v49, "Round 50 bhi kar do"):**
- Setup → Branches → **Staff code letters** (e.g. SMB), set by head office; stored in capitals. Empty → the code is
  the number only. **The letters for each branch are still to be given by the lead** — none are filled in.
- **Add staff member** (also from a hired CV): the box comes filled with the next code — highest number used in any
  branch + 1 (existing codes like 41 or E-12 count by their number), e.g. SMB-1001. It can be changed to keep an old
  code; left empty, TASEMS gives the next one. A code used by anyone in **any** branch is refused with a message.
  Two offices saving at the same moment get different codes (the second gets the next free one).
- **Staff Excel import:** Employee Code is no longer required; empty rows get the next codes in order; a code used in
  any branch is shown as a problem.
- Existing staff keep their codes; editing someone keeps their old code even if another branch has the same one.
- Not done: a database rule across all branches — older records may already share codes between branches (each
  branch started its own numbers), so the check is made by TASEMS when a code is given or changed. The rule within one
  branch stays in the database. The starting number is not set separately: the series continues after the highest
  number in use (the lead can say if it should start at e.g. 1001).

## Round 51 — Hiring and joining: documents refined, process improved, parts on the staff app (lead, 8 Dec 2026) — built (v48)

Lead (voice note) after the redesigned teacher contract ("overall achha hai"):
1. Contract letterhead: **THE ARQAM SCHOOLS** in capitals in Helvetica Inserat, **no tagline**; title then its
   sub-title — done in the contract PDF; the rule kept in `docs/DOCUMENT_STANDARDS.md` for all documents.
2. **Personal details order** for every document (also kept in DOCUMENT_STANDARDS.md): Name, Father's name,
   Spouse's name (if married), CNIC, Date of birth, Phone 1, Phone 2 / Mobile 2, Father's / Spouse's phone, Email
   address, Current address. Father's / spouse's CNIC is also taken.
3. The lead is sending the other documents used in hiring and joining. Task: make each more professional, summarise
   where possible, show how the hiring process can be better, and which steps go on the **staff app**. Examples given:
   - **Terms and conditions**: signed on paper, and also accepted in the staff app with a tick; TASEMS puts an
     **automatic reference number and date** on the acceptance.
   - **Teacher demo evaluation sheet**: the filled (manual) sheet attached to the person's record.
   - **Documents uploaded by the staff member in the app** (photo or scan): degrees, **CNIC front and back**,
     father's / spouse's CNIC and the others; the hard copies are still taken.
4. The lead's design philosophy is in another claude.ai chat ("TS design material"), which Claude here cannot open —
   asked the lead to paste or upload it.
Next: analyse the documents as they arrive, then one proposal (documents + process + app) for the lead's approval.
- 8 Dec: documents received (photos): Teacher Application Form, Teacher Demo Evaluation Sheet, Profile — Demo
  Report, Document Check List, Teacher Clearance Form, Teacher's Item Issuance Form (and the contract). Review and
  proposal written in **`docs/HIRING_PROCESS.md`** (7 paper documents → 4; one evaluation sheet instead of three
  scorings; staff record from the candidate; terms accepted and documents uploaded in the staff app; items issued and
  clearance linked; resignation in the app). Six questions for the lead there. Nothing built.
- 8 Dec (voice): evaluation marks and pass rule "jo behtar lagta hai"; required documents as on the check list;
  application questions unchanged; **online application form — yes**; uploads checked by principal, admin or HR; make
  the forms in PDF first and show the 7 → 4 document. Done as PDFs (overview, application form, demo and interview
  evaluation, staff clearance form; the agreement from before) — decisions in `docs/HIRING_PROCESS.md`. TASEMS / app
  parts not built yet.
- 8 Dec (voice, after seeing the forms): "THE ARQAM SCHOOLS" beside the logo in the **purple (brand blue)** instead
  of black, **larger** and **closer to the logo**; in the agreement, "Terms and Conditions" on **its own line under**
  "Teaching staff" instead of "Teaching staff · Terms and conditions". The personal-details order is confirmed. Done in
  all five PDFs (other forms' sub-titles split the same way); rule added to `docs/DOCUMENT_STANDARDS.md`.
- 8 Dec (voice): Teacher Application Form order changed to: 1 Personal information, 2 Academic qualifications,
  **3 Skills and certifications**, 4 Professional experience, 5 Teaching preference, **6 Salary**, **7 References**,
  8 Other questions (travel, motivation, social media, strengths), 9 Essay. **More space to sign** after the
  declaration. "For office use only": demo date and time, principal's remarks and signature. Done (PDF).
- 8 Dec (voice): print is usually black and white — the filled heading bars use a lot of ink. **All documents made
  ink-light** (outlined headings and boxes, no fills) and given **in black and white** too (and in colour). The
  **agreement on 2 pages** instead of 3 (tighter spacing, appraisal points in 3 columns, employee details in 3 columns,
  signatures in one row with the stamp). **More room to sign** under the Demo and Interview Evaluation. Done (PDFs).
- 8 Dec: "haan ji, ab Round 51 aur 52 kar do" — **built in v48** (CHANGELOG 0.72.0): terms accepted in the app with
  Ref. No.; agreement and clearance printed from TASEMS; joining documents uploaded and verified; items issued and
  "Items with me"; probation confirm / extend with reminder; resignation from the app; the Demo and Interview
  Evaluation (10 × 5) in TASEMS; online application form with link and QR; candidate experience copied to the staff
  record. **Not built (not approved): automatic Emp. code (R50).**


## Round 52 — Staff app: education, certificates and experience by request, with document uploads; CNIC images (lead, 8 Dec 2026) — built (v48)

Lead (voice note):
1. In the staff app, **Education, Certificates and Experience are no longer saved directly** (today, R42/R46: saved
   straight away). The staff member makes the change and **sends a request**; once **approved** the entry is
   **locked**. To change it again they edit it and send a new request; it changes only if approved, otherwise it stays
   as it was.
2. **Every entry gets a document upload** under it — e.g. Matric under Education gets "Upload certificate"; the same
   for each certificate / course and each experience (letter).
3. A place to upload the **CNIC — front and back** (images).

Proposal (to confirm before building):
- Add / change / remove of an entry all go as requests; the office sees the old and new values and the document side
  by side and approves or rejects (with a note). Approvers: principal, admin or HR of the branch (as Round 51).
- Each entry shows its state: Waiting for approval / Approved (locked) / Rejected (with the reason).
- Uploads: photo or scan (JPG, PNG or PDF); one file per entry, replaced by a new request.
- CNIC front and back in "About me"; with Round 51 the father's / spouse's CNIC (front and back) the same way.
- Entries already saved before this change: treated as approved (locked), so nothing is lost.
- Documents are private: only the staff member and their branch's principal, admin and HR can open them.

Fits Round 51 step 6 (joining documents in the staff app).
- 8 Dec: "haan ji, ab Round 51 aur 52 kar do" — **built in v48** as proposed (see CHANGELOG 0.72.0).

## Round 53 — Hiring papers: evaluation inside the application form; Item Issuance Form for a new teacher (lead, 8 Dec 2026) — **built v48**
Two voice notes while Rounds 51–52 were being built (a photo of a filled Item Issuance Form was sent; it has a
teacher's personal details, so it is **not** kept in the repository).

1. **Teacher Application Form + Demo and Interview Evaluation = one document.** The application form is 3 pages; the
   Demo and Interview Evaluation becomes its **4th page** (the back of the form), not a separate document. Paper
   documents then go from 4 to 3 (Application form with evaluation, Agreement, Clearance) plus the issuance form below.
2. **Teacher's Item Issuance Form** (for a new teacher, when items are given — the Staff Clearance Form is only for
   leaving). Today's paper: "THE ARQAM SCHOOLS SAMANABAD"; session; teacher details (name, father / husband name,
   grade / section, contact number); items issued — S.N., date, item, quantity, condition New / Used, issued by
   (signature), received by (signature); the usual items listed (board markers, attendance register, cabinet keys,
   marker / painting / pencil colours, duster, scissors, stapler, books — course and reference); items for class
   decoration; additional notes; acknowledgement "I confirm that I have received the above-listed items and will
   return them as required"; teacher's signature and date; issued by (Admin / Store In-charge) and date.
   Proposal: the same form in the new document design (ink-light, B&W), **printed from TASEMS** with the teacher's
   details and the items already entered on the staff page (Joining → Items issued) filled in, blank rows for the
   rest; the name written THE ARQAM SCHOOLS with the campus under it; "Father's / spouse's name" split as in R51.

**Built (v48, "Round 53 bhi kar do"):** the paper set now has the evaluation as **page 4 of the Teacher Application
Form** (one document, 4 pages). Staff page → Items issued → **Item Issuance Form** prints the form (1 page) with the
session, campus, teacher's details, class / section, the items already given (with "Confirmed in the staff app" and
the date where the teacher ticked), then the school's usual items not given yet (New / Used to tick), blank rows,
class decoration, notes, acknowledgement and signatures. A blank printed copy is in the forms set.

## Round 54 — Timetable page: Emp. code with the class teacher's name (lead, 9 Dec 2026, voice note) — **built v51**
Academics → Timetable lists Class, Section, **Class teacher** … The lead wants the teacher's **employee code** shown
with the name, **in brackets**, so it is clear it is the Emp. code — e.g. **Sana Ahmed (SMB-1001)**.
Proposal: the Class teacher column shows "Name (Emp. code)"; the same on the teacher cards under the table (each
teacher's timetable). A teacher without a staff record shows the name only.

## Round 55 — Staff app: terms note, My documents, Items with me; About me flow redesigned (lead, 10 Dec 2026, photo of the app + voice note) — **built v51**
1. **Text above "Duties and appointment"** on Terms and conditions (a developer's note, "{# R51: … #}") showed in the
   app — not needed: removed (it was a template comment written over two lines; also showed on the printed
   agreement). **Built.**
2. **My documents:** CNIC front and back stay; **father's / spouse's CNIC front and back removed** from the app (older
   uploads stay on the staff page). New **"Other documents"**: the staff member writes the name (e.g. Domicile) and
   attaches a photo or PDF; any number; each checked by the office (Verified / Upload again with the reason).
   **Built.**
3. **Items with me:** hidden from the app for now; stays in TASEMS (staff page → Items issued, Item Issuance Form).
   **Built.**
4. **About me — design review** (lead: "pehle screenshots dikhane hain, functionality change nahi karni"): the flow
   (Education → open → upload; "Approved", "No document" badges) should be one easy flow, uploads in the same place,
   and the app should say what is still missing ("aap ka ye reh gaya hai"). **Mock-up screenshots first; nothing
   changed in the app until the lead approves.** Mock-up (4 screens) approved — lead: "haan ji, design pasand hai, kar
   do aur build bana do". **Built v51** (Round 56 below).

## Round 56 — Staff app About me: one flow with a to-do list and uploads in place (lead approved the mock-up, 10 Dec 2026) — **built v51**
- About me opens with **"Your file is X of Y complete"** and a bar.
- **Still to do**: one line for each missing thing — accept the terms, missing personal details, CNIC front / back, and
  every education / certificate / experience entry without its document — each with its own **Upload** button.
- **Waiting for the office**: what was sent and is not decided yet.
- **My file**: Terms, My documents, Education, Certificates and courses, Experience, each with "N to do" / Waiting /
  Done.
- Education, Certificates and Experience pages: one card per entry with its status, and the document (sent / approved)
  or a dashed **"+ Add … certificate"** right under it.
- Upload opens a sheet from the bottom: **Take a photo** or **Choose a file** (photo or PDF), with tips; nothing is
  sent until a file is chosen. Adding a document to an approved entry goes to the office as a request (the entry itself
  does not change).
- What is approved and who approves is unchanged (principal, admin or HR).
- Also fixed: the page titles on these three pages stayed in English in Urdu.

**After v51 (10 Dec 2026, found while making the user manual; in the next build):** the "Accept the terms" line on About
me showed "زیرِ عمل" in Urdu on its Open button (the word for an open status) — now "کھولیں". The Urdu translations of
the Education / Certificates / Experience page titles are kept in the translation file (they were marked in a way the
translation tool did not pick up). Also made: **TASEMS Staff App User Manual** — one PDF, Part 1 English and Part 2
Urdu (28 pages), with the new About me flow, sending documents, My documents, Terms and conditions and resignation.

## Round 57 — Staff app: review every screen, flow, button and icon (lead, 10 Dec 2026, voice note) — noted; mock-ups first
Lead: just as the upload process was improved (Round 56), look at the app's other processes too — design, flow, buttons,
icons, the whole user experience — and see what can be easier and more attractive. **Send screenshots / mock-ups
first; nothing changed in the app until the lead approves.**

7 proposals sent as mock-ups (R57-1 … R57-7). **Lead approved all 7 ("haan ji, saare 7 kar do"), 10 Dec 2026 — built:**
1. **Me tab and Today** — a fifth tab "Me" (About me) with a red number of what is still to do; Today greets by name,
   always shows In / Out / Status (— until the machine has a time), the class teacher's class as one line ("8 students
   · not marked yet" + Mark attendance), a yellow "Your file: N things to do" card until the file is complete; the
   attendance bonus card only for designations that get it; small icons on card headings.
2. **Attendance** — coloured totals; the month as a calendar (present green, late orange, absent red, half day purple,
   leave blue; tap a day for its In / Out); both month arrows (next greyed when in the future); the list still there
   under "All days as a list".
3. **Leave** — leave taken as tiles with "N days waiting"; requests as cards with a coloured stripe and weekday dates;
   Apply: the type as big buttons (with days left), From / To side by side, a live "N working days · L left" line
   (the same count the request gets), shorter intro.
4. **Classes and register** — classes and subjects in one card (Class teacher badge); the week as day buttons with
   today open; register one line per student with P / A / Lv / Lt (Urdu حاضر / غائب / چھٹی / دیر) and a key, live
   counts and Save in a bar at the bottom.
5. **Uploads and entries** — My documents as one card with each document's state, Upload / Upload again only where
   needed (through the upload sheet), "+ Add another document" asks the name in the sheet; entries and the photo use
   "Take a photo" / "Choose a file" tiles; Education level as buttons; subjects, marks, grade and notes behind
   "+ More details".
6. **Personal information and terms** — details in three groups (Personal / Contact / Address) with "Missing" and
   Change / Add on each line (one detail at a time; what is already waiting is kept in the new request); a camera
   button on the photo; the terms with A–G chips, a reading bar and accept once read to the end.
7. **Sign-in** — English | اردو switch, Show inside the password box, help on WhatsApp 0339-2406479 (message
   prefilled), Download app kept; success messages go away by themselves after a few seconds.
- Also fixed: on About me the upload sheet was inside the page title, so it did not open from that page.

## Round 58 — Office (TASEMS): review the whole system's design and flow, like Round 57 (lead, 11 Dec 2026, voice note) — **built** (installer v54)
Lead: the staff app's design and flow were improved (Round 57); apply the same formula to the whole management
system — review every screen's design and flow and say what can be better. **Proposals first; build only on approval.**
Reviewed (11 Dec, as principal, 1366 px and 360 px): 34 menu pages plus the register, student profile, marks,
staff record and diary pages. Proposals:
1. **Menu by daily work** — the Students group holds 9 pages (admissions, attendance, import, promotion…); regroup
   (Today · Students · Admissions · Attendance · Academics · Fees · Staff · Hiring · Settings) and give each section
   the same tabs at the top, in place of the button rows that repeat the menu (Staff, CV bank, Reports).
2. **Filters without the Show button** — lists change as soon as a filter is picked or a name is typed; chosen
   filters shown as chips with ×; on a phone the filters fold under "Filters (2)" instead of filling the screen.
   Dates shown as 11 Dec 2026 everywhere (the browser's date box now shows 12/11/2026, month first).
3. **Dashboard** — on a phone two figures per row and the quick actions as a grid of icon tiles; "Registers taken
   0/5" opens the classes not yet taken; each row of Classes today opens its register.
4. **Wide tables** — Monthly sheet and Payroll run off the right side: name column fixed while scrolling, header
   fixed, a shadow showing there is more; Students list shows the parent's mobile once (with WhatsApp), the whole row
   opens the student.
5. **Profile pages** — student page has 8 buttons in a row, staff page 5 plus a long page: two main buttons and
   "More ▾"; sections as tabs (Details / Family / Classes / History; Details / Joining / Leave / Attendance / Items).
6. **Forms** — diary: subjects as a short list (write one, the rest stay folded, Publish fixed at the bottom); file
   boxes become "Choose file / drag here" tiles; Save fixed at the bottom of long forms (Add a CV, student); a warning
   before leaving a form with unsaved changes.
7. **Empty and waiting states** — each empty page gets its next step as a button (Holiday calendar → Add a holiday;
   Notices → New notice); Absent students says "registers not taken yet" instead of "Absent (0)"; one "Waiting for
   me" page for leave, detail changes and documents (the dashboard banners point there).
8. **One look everywhere** — "Take register", "Write diary", "Correct" as small buttons, not underlined links; the
   same coloured chips for statuses; the app's back bar ("‹ Staff"); shorter branch name in the top bar; success
   messages go away by themselves; every page checked in Urdu.

**Mock-ups sent (11 Dec); lead: "sab 8 kar do". Built (installer v54):**
1. Menu: Today (Dashboard, **Waiting for me**, Needs attention, Notices, Reports) · Students · Admissions ·
   Attendance (students' and staff attendance, Absent students) · Academics · School Fee · Finance · Events · Staff ·
   Hiring · Settings. "School Fee" kept as the lead named it in Round 13. A page of the menu shows its group's other
   pages as tabs under the title; the button rows that repeated them are gone (Staff, Students, CV bank); rare actions
   (Import machine file, Import from Excel, Parent access codes, ID cards) are under **More ▾**.
2. Filters: lists change as soon as a filter is picked (and while typing on Students and Staff) — the Show button is
   hidden where it is not needed; applied filters show as chips with × and "Clear all"; on a phone only the search
   box shows, the rest under "Filters (2)". (The date box itself is the browser's own and shows the computer's date
   order.)
3. Phone: two figures per row, quick actions as icon tiles; Students as cards (name, code, class, father) with the
   WhatsApp sign; more figures open their page (attendance, on leave, staff late / on leave, Absent).
4. Wide tables: header and the first visible column stay in place while scrolling, with a shadow; Monthly sheet shows
   Name with EMP.code · designation under it on screen (EMP.code / MAC.ID / Designation columns still print); parent
   mobile once with WhatsApp (+1 for the other number); the whole row opens the student.
5. Profiles: student — Edit student, Print ▾ (Parent Tree, ID card, Character certificate), More ▾ (Move section,
   Fee account, Hifz record, Parent login code, Leave school, Delete); staff — Edit, Record leave, Print ▾ (CV,
   Agreement, Clearance form), More ▾ (Staff member is leaving, Delete). Sections are real tabs (student: Details /
   Family / Brothers and sisters / Classes / History; staff: Details / Joining / Education & experience / Leave /
   Attendance).
6. Diary: each subject one line — Written ✓ / Not written with Write / Change — one open at a time; the bottom bar says
   "2 of 8 subjects written" next to Publish. File boxes look like tiles; long forms keep Save in view; leaving a form
   with unsaved changes asks first.
7. **Waiting for me** page: leave (Approve / Reject with a note, right there), detail changes (Approve / Reject / Open),
   education & experience, documents, resignations, probation reviews — tabs with counts; dashboard lines open its
   tab. Absent students before any register: "Registers not taken yet" with Take registers. Empty Notices / Holiday
   calendar give their next step. **Not built:** "Remind class teachers" (shown on the mock-up) — needs a way to send
   the reminder; to be decided.
8. One look: top bar shows "Samanabad Campus (Head Office)"; back link styled as a bar; "Take register" / "Correct"
   as small buttons with Taken / Not taken chips; success messages go away after a few seconds (errors stay);
   WhatsApp on staff mobiles; Urdu for every new word.


## Round 59 — Office: "Remind class teachers" by WhatsApp (lead, 11 Dec 2026) — **built** (installer v55)
Lead: "Remind class teachers WhatsApp se bhej do" (the button shown on the Round 58 mock-up).
Built without any paid WhatsApp service: Attendance → **Remind class teachers** lists the classes whose register is not
taken for the day, one line per class teacher (all their classes together), with a **WhatsApp** button that opens
WhatsApp (phone or WhatsApp Web) with the message already written to that teacher's mobile; the office presses Send.
The message is in the language the office is using (English or Urdu). A teacher with no mobile, or a class with no
class teacher, is shown so it can be set in Staff / Setup. The button shows on Today's attendance and on Absent
students while registers are still not taken.

## Round 60 — Office: Bell times page easier, Excel format, Saturday (lead, 11 Dec 2026, voice note) — built (installer v56)
Lead:
1. Remove **Load school bell times** from the Bell times page.
2. In its place an **Excel format**: download it, fill it, upload it back.
3. Make the whole Bell times part better and easy to understand.
4. **Saturday** in Days (Every day / Monday–Thursday / Friday / **Saturday**) — even if not used now; e.g. Class 10
   sometimes comes on Saturday.
5. The **No.** column: setting Assembly to Every day with No. 1 sends it to the end of the list; numbers must not be
   duplicated.
6. No double entries: in Classes 3–5, Assembly 08:30–08:40 is written twice (Monday–Thursday and Friday) with the same
   time.
7. Separate parts for Every day, Monday–Thursday, Friday and Saturday — e.g. tabs at the top — or whatever is easiest.
8. Order of the set buttons at the top: **Play Group & Nursery, Prep, Class 1–2, Classes 3–5, Girls 6–10, Boys 6–10**
   (today they are in A–Z order of the name). Proposal: sort by the set's first class (as classes are ordered in
   Setup), girls before boys when the classes are the same — so a new set falls in its place by itself.
Today (checked): one table per set with a Days column and a hand-typed No.; the list sorts by Days first ("Every day"
sorts first, so rows jump around); Monday–Thursday also covers Saturday; the same assembly is typed once for
Monday–Thursday and again for Friday.

### Round 60 (b) — Whole timetable flow: senior UX review (lead asked, 11 Dec 2026) — lead: "sab 6 kar do"; built (installer v56)
Proposals (mock-ups R60-1 … R60-6):
- **A. Timetable home as 3 steps:** Bell times → Subject teachers → Timetables, each with progress and a continue button.
  Each class row shows its bell set, class teacher, missing subject teachers, periods filled and status. A class that
  no bell set covers is flagged.
- **B. Bell times page:** sets in class order with the classes they cover; day tabs Every day / Mon–Thu / Friday /
  Saturday. Every-day rows show greyed in each day. Numbers and order come from the start time (no No. column). There
  is a Lecture/Break switch, "+ Add next period" and a coloured day strip. Checks cover overlap, gap and duplicate
  (→ Every day). Excel download/upload replaces Load school bell times.
- **C. Excel format:** one sheet per set plus "How to fill". After upload, a preview of changes and errors appears
  before saving; timetables keep their subjects and teachers.
- **D. Timetable editor:** a subject colour palette; click or drag boxes instead of two drop-downs per box. The teacher
  comes from Subject teachers (right-click to change). Shows placed vs periods a week wanted. Teacher clashes show
  before saving. Saturday column only when the set has Saturday. Copy Monday → Tue–Thu, Copy Thursday → Friday, and
  Clear a day.
- **E. Teachers view:** weekly load, free periods and clashes; "Who is free?" for substitutes.
- **F. Phone:** one day at a time (day tabs, period cards) for class, teacher and parent timetables.

Built (v56): all of 1–8 and A–F as in the CHANGELOG 0.78.0. Notes: the teacher's weekly limit and each subject's
lectures a week are optional settings the school fills in (no number is assumed). The `load_bell_times` command
stays for setting up a new branch; the button on the page is gone.

## Round 61 — Duplicate subjects still not merged; delete refused in Advanced setup (lead, 11 Dec 2026, voice note) — **built** (lead, 11 Dec: "haan ji, sab kar do"; installer v57)

Lead: Settings → Advanced setup → Academics → Subjects shows **Al-Quran twice**. Deleting either one is refused
("used in timetable"), so they are still not merged (R47 asked for the merge).
Checked (11 Dec):
- Delete in Advanced setup is refused **on purpose**. A subject that classes, timetable lines, papers or marks use is
  protected, so nothing is lost. Advanced setup has no merge.
- The merge built in R47 (v51) is on a different screen: **Setup → Class subjects → "Merge duplicate subjects"**. It
  shows only as a yellow line at the top of Class subjects when duplicates exist (Head Office admin / main admin).
- Tested on demo data with two Al-Quran (codes `17` and `al-quran`, timetable lines on one, both on a class). Merge
  worked: the timetable lines, classes and teachers moved to the kept copy, and the other copy was removed. The 5 R47
  tests pass.
- The merge stops only when both copies have a paper **with marks** in the same exam for the same class. Then it names
  the exam and class; remove the wrong paper's marks first.
Proposal (small):
1. Advanced setup → Subjects: a line at the top, "Some subjects are entered twice. Merge duplicate subjects", linking
   to the merge screen.
2. When a delete there is refused because the subject is in use, the message says to use Merge instead.
3. A "Merge duplicate subjects" link on the Setup home (under Class subjects), so it is not only on the yellow line.

## Round 62 — Timetable: no Saturday (lead, 11 Dec 2026, voice note) — noted; lead: "agli changing mein ye nikaalna hai" → **built** (installer v57)

Lead: "Saturday nikaal dena hai … Saturday rakhna hai off hi … Saturday matlab show na ho yahan pe." Saturday is off
at the school, so Saturday must not show in the timetable work.
Where Saturday shows today (added in R60, v56):
1. Bell times page: the **Saturday** day tab (and Saturday in "Copy this day to").
2. Bell times Excel: the Saturday choice in the Days column and on the "How to fill" sheet.
3. Class / teacher / parent timetables: the **Saturday column** (shown when a class attends Saturdays or its bell set
   has Saturday rows), and the Saturday tab in the phone day view.
4. Monday–Thursday bell times no longer cover Saturday by themselves.
Proposal: remove Saturday from all four places. The days stay Monday–Friday. Any Saturday bell rows already entered
are not shown or used (none are made by TASEMS itself). Include in the next build.

## Round 63 — Bell times: show the minutes of each row (lead, 11 Dec 2026, voice note) — **built** (installer v57)

Lead: on Bell times (e.g. Play Group & Nursery, or Class 5 → Every day / Monday–Thursday / Friday), each row has
"from – to" times. Next to them TASEMS should **work out the minutes by itself**, e.g. Assembly 8:30–8:40 → **10 min**;
a lecture 8:40–9:15 → **35 min**. The same goes for every lecture and break.
Today (checked): rows show only the start and end times. The minutes are used only for the coloured day strip and are
not written anywhere.
Proposal:
1. A "Minutes" column after "To" on every row of every day tab, e.g. "10 min". It changes at once while a time is
   typed (before saving), and shows "—" when a time is missing or the end is before the start.
2. The same on the phone layout of the page, and on the greyed Every-day rows shown in the other day tabs.
3. Nothing is stored: the minutes always follow the times.

## Round 64 — Timetable editor: a row turns white under the mouse (lead, 11 Dec 2026, voice note + photo) — **fixed** (installer v57)

Lead: while placing subjects (pick English, move down over the boxes), the whole row under the mouse turns white; the
photo (Three-Rose, period 2) shows the row blank with only the clash tooltip.
Cause: the general table rule "row under the mouse gets a light background" (`tbody tr:hover td`) was stronger than the
subject colours of the boxes, so the boxes of that row lost their colour while their text stayed white — the row
looked empty. Nothing was lost; the subjects were still there.
Fix (11 Dec): the subject colour of a placed box always wins (`.tt-grid td.tt-cell.tt-on`). Checked in the browser:
the box under the mouse keeps its colour and text.

## Round 65 — Timetable editor: clash on save, day names (lead, 11 Dec 2026, voice note + photo of Three-Rose) — **built** (installer v57)

Photo: "Not saved: a teacher would be in two places at once" with 7 lines (Muqadas Qaiser in Three-Daisy, Aiana Nadeem
in Three-Pansy / Three-Jasmine, Javaria Khalid in Three-Daisy / Three-Pansy), and the Clash line under it.
1. **Save anyway, and empty the other class's box** — **built** (lead: "haan ji, sab kar do"; v57).
   Lead: today I have to find the other class, empty that box there, then come back and save. Instead, when I save
   and a teacher is already in another class at that time, TASEMS should first ask ("there is a clash; if you save
   here, that teacher's box in the other class will be emptied") and then save here and empty it there.
   Proposal:
   - On Save with clashes, a box opens listing each one: "Monday, Period 1 (9:00–9:35): Muqadas Qaiser — Al-Quran in
     Three-Daisy will be emptied".
   - Two buttons: **"Save and empty those boxes"** and **"Go back"** (nothing saved).
   - Only the clashing boxes of the other classes are emptied; everything else there stays. The other classes' box
     becomes empty (no subject), so they show on Timetable home as "periods to fill". Recorded in the audit trail.
   - A clash inside this same class (one teacher twice at one time here) is not emptied automatically; it is still
     shown, to be fixed on this page.
2. **Day names (Monday … Friday) centred and bold** above the timetable — **done** (11 Dec): bigger, bold, dark,
   centred over each day; same in Urdu.
3. Found in the photo: the "Not saved" lines said **"Period 2 (09:00–09:35)"** for the 9:00 lecture that the grid shows
   as **1** (the number counted Assembly Manual). **Fixed** (11 Dec): the message uses the lecture number the grid
   shows. Test added.
4. Found in the Urdu check: the "⋯" button covered the start of the time in each box. **Fixed** (11 Dec).

### Built 11 Dec 2026 (installer v57) — lead: "haan ji, sab kar do aur v57 bana do"
- R61: as proposed (1–3). The merge itself was already right (R47); only where to find it changed.
- R62: Saturday removed from Bell times, Excel, class / teacher / parent timetables and "Who is free?". The class
  setting "comes on Saturdays" stays for attendance only.
- R63: the minutes show as a small badge after the end time (not a separate column), so the phone layout keeps its
  shape; "—" when a time is missing or the end is before the start.
- R65-1: the question is the "Not saved" box itself plus a confirm dialog ("Save and empty" / "Go back"). The other
  class shows the emptied period as a box to fill.

## Round 66 — Timetable editor fills boxes without a click (lead, 11 Dec 2026, voice note, v57) — **fixed** (installer v58)

Lead: Three-Rose, 4th lecture: picked English, clicked Monday (fine), clicked Tuesday — then just moving the mouse to
Wednesday, Thursday … put English in every box the cursor passed, without clicking.
Cause: drag-to-fill (R60) starts on "button down" and stops on "button up". When the browser takes over the mouse
(e.g. it starts dragging the box's text), the "button up" never reaches TASEMS, so it kept filling on every box the
mouse passed. Reproduced in the browser: 5 of 5 Friday boxes filled by moving only.
Fix: boxes are filled while moving **only when the mouse button is actually held down**; filling also stops when the
browser takes over the drag, the pointer leaves the table, or the window loses focus. Checked: moving without a click
fills nothing; click fills one box; holding the button and dragging still fills the boxes dragged across.

## Round 67 — Minutes beside the time; minutes on the timetable; "Period" heading like the days (lead, 11–12 Dec 2026, voice notes + photo of Three-Rose) — **built** (installer v58)

1. Bell times: the minutes came **under** the end time and pushed the row up. Lead: put them between the two times or
   right after them. **Done:** the minutes sit on the same line, right after the end time (computer); on the phone they
   stay under it.
2. Timetable (view and Change timetable): minutes in brackets after every time, e.g. **Assembly 8:30–8:40 (10 min)**,
   lectures **9:00–9:35 (35 min)**, breaks too; phone cards show them under the end time. **Done** (Urdu: "(35 منٹ)").
3. "PERIOD" heading bold like Monday … Friday, all one size and **one point smaller**, on the view and on Change
   timetable. **Done.**

## Round 68 — Bell times: the Name box becomes a choice of row types (lead, 12 Dec 2026, voice note) — **built (v59, "kar do" 12 Dec 2026)**

Lead: instead of typing a name, a drop-down with: **Assembly, Assembly Manual, Circle Time** (for small children, in
place of Assembly Manual), **Period** (a lecture), **Break, Dispersal** (children pack up, line up and are taken down
class by class at home time). Only **Period** rows are counted 1, 2, 3 …; every other type shows its own icon (like
the cup for Break today). Then the **Lecture / Break** switch is no longer needed: Period = lecture, all others =
breaks. Dispersal ends the day; nothing comes after it.
Proposal:
1. Each row: **Type** drop-down (Assembly · Assembly Manual · Circle Time · Period · Break · Dispersal), Starts, Ends,
   minutes, Note (optional), ✕. No Name box and no Lecture / Break switch.
2. Icons: Assembly 🏫 (flag), Assembly Manual 📖, Circle Time ⭕, Break ☕, Dispersal 🎒; Period shows its number.
3. "+ Add next period" adds a Period; after Dispersal nothing more can be added for that day (a check warns if a row
   starts after Dispersal).
4. Rows already saved: their name decides the type ("Assembly" → Assembly, "Break" → Break, "Dispersal" → Dispersal,
   "Assembly Manual" → Assembly Manual, "Circle Time" → Circle Time; an unnamed lecture → Period; any other named
   break → Break, its old name kept in the Note). Timetables keep their subjects and teachers.
5. Excel: the "Name" and "Break" columns become one **Type** column with the same six choices.
6. Timetables show the type's name and icon on each band (Assembly, Circle Time, Break, Dispersal).
Built: as proposed. When a day ends with Dispersal, the button reads "+ Add a period before Dispersal" and puts the
new period just before it (Dispersal moves later by one period). Old Excel files with Name / Break columns still read.

## Round 69 — Timetable view: Friday shown on its own (lead, 12 Dec 2026, voice note) — **built (v59, "kar do" 12 Dec 2026)**

Lead: on a class's timetable (the view, not Change timetable) show Friday a little apart, because its lecture times
and Dispersal differ. Friday's empty boxes after the last lecture should not show (no "—"), and Friday's Dispersal
should come right under its last lecture. "If not, this is also fine — with the minutes written it shows well."
Proposal:
1. Monday–Thursday stay as one table, as today.
2. **Friday** in its own column block, separated by a gap, with its own times and its own bands: Assembly, lectures,
   Break and **Dispersal right under its last lecture**; no empty "—" rows after it.
3. On the phone (one day at a time) Friday already shows only its own rows — no change there.
4. Print keeps both on one page.
Built: as proposed. On narrower screens (under 1100 px) Friday moves below Monday–Thursday.

## Round 70 — Class-teacher warning, "no teacher for now", combined classes (lead, 12 Dec 2026, voice note) — **built (v60)**

### 70-A. "54 sections have no class teacher" — but every section has one
Lead: all class teachers are entered, yet Setup → Sections says 54 sections have none; show where.
Found: since R17-8 the class teacher is picked from the staff records (with or without a login). The warning still
counts only class teachers **who have a TASEMS login**, so a section whose class teacher has no login yet is counted
as "no class teacher". The table itself is right (it shows the name; "None" only where nobody is chosen).
Proposal:
1. Count only sections where **nobody** is chosen; the warning gets a link "Show them" that lists just those sections.
2. A second, separate note: "N class teachers have no TASEMS login yet, so they cannot take the register or write the
   diary themselves" — with a link that lists those sections and teachers (logins are made on Users).
3. In the table, a small "no login" mark next to such a teacher's name.

### 70-B. Change timetable: a lecture with no teacher for now
Lead: in a box's teacher list (Subject teacher, then all teachers) add "—", so a lecture can show only the subject
with an empty space for the teacher until it is finalised — e.g. a teacher left and a new one is being hired; the
timetable itself stays as it is.
Proposal:
1. Teacher list in a box: **Subject teacher (name)** · **— No teacher for now —** · then every teacher.
2. A lecture set to "— No teacher for now —" shows only the subject; the teacher line stays empty on the timetable,
   print, phone and parent view (no red "No teacher"). In Change timetable it shows a small grey "teacher later".
3. Such lectures never cause a clash, and are not counted in any teacher's load.
4. When a subject has no subject teacher (Subject teachers left empty, e.g. after a teacher leaves), the timetable
   view and print also show only the subject, with an empty teacher line (the red mark stays only in Change
   timetable, as a reminder).

### 70-C. Combined classes
Lead: in senior classes some subjects are taught combined (two or more sections together, one teacher); there should
be an option for it.
Proposal:
1. In Change timetable, the box's "⋯" menu gets **Combine with other sections…**: tick the sections (same time on
   their bell times) that sit together for this lecture.
2. Saving puts the same subject and teacher in that box in every ticked section; changing or emptying it in one
   changes all of them (TASEMS asks first).
3. The same teacher in combined sections at the same time is **not a clash** — no warning, save is not stopped.
4. The box shows "Combined: Nine-Rose + Nine-Daisy" on the timetables (class, teacher, print, phone); in the
   teacher's timetable it is one lecture, counted once in the teacher's load.
5. Only sections of the same branch; their bell times must have that lecture at the same start and end time (if not,
   TASEMS says which section differs).

## Round 71 — Timetable print / PDF / Excel: class-wise, teacher-wise, whole school (lead, 12 Dec 2026, voice note) — **built (v60)**

Lead: each class's timetable on **one A4 landscape page**; also **teacher-wise**; options to take out (download,
print or PDF) the whole school section by section, all sections of one class, or teacher-wise; and one **grand
timetable** of the whole school.
Proposal:
1. **One section** (class timetable page → Print / PDF): always one A4 landscape page — school name and logo, class
   and section, class teacher, session; Monday–Thursday with Friday beside it (as R69); text made smaller by itself
   if the day is long, so it never spills to a second page.
2. **One teacher** (teacher's timetable → Print / PDF): the same one-page A4 landscape layout — days across,
   lectures down, each box the class-section and subject; their lectures a week at the bottom.
3. **Timetable → "Print / download" panel** with choices:
   - What: **Whole school (every section)** · **One class (all its sections)** · **Some sections** (tick) ·
     **All teachers** · **One teacher**.
   - How: **Print** · **PDF** · **Excel**.
   - PDF / Print: one A4 landscape page per section or per teacher, in class order (teachers by name).
   - Excel: one sheet per section or per teacher, laid out like the page.
4. **Grand timetable (whole school)**: one big table — every section down the side (in class order), lectures 1, 2,
   3 … across, each box the subject's short name and the teacher's short name; one table for Monday–Thursday and
   one for Friday (or one per day, if days differ). A second grand table by teacher: every teacher down the side,
   lectures across, each box the class-section. Print / PDF on A4 landscape (spread over as few pages as needed) and
   Excel (one sheet, fits for printing). Lead (12 Dec 2026): **A4 only** — no A3 choice.
5. Empty boxes stay empty; "— No teacher for now —" lectures (R70-B) show only the subject; combined lectures
   (R70-C) show "Nine-Rose + Nine-Daisy".
6. Who can use it: whoever can see the timetables today (principal, coordinator, office); teachers only their own.

## Round 72 — "Server Error (500)" on Staff → Detail changes (lead, 12 Dec 2026, screen video) — **built** (points 2–3 in v60, the fix in v61)

Lead's video (installed TASEMS, Samanabad): Waiting for me lists 2 detail changes (date of birth, last
qualification) and 17 probation reviews; Approve there works ("Decision saved"), but opening **Staff → Detail
changes** (/staff/changes/), also through "Open", shows "Server Error (500)".
Checked on the demo: the page opens with pending detail changes, education / certificate / experience requests,
documents (every kind), a resignation, decided requests, and as a superuser — no error. So it depends on something in
that school's data; the exact error line is needed (it is printed in the black TASEMS window).
Proposal (with the fix, once the cause is known):
1. Fix the cause and add a test for it.
2. Errors are also written to a file, %LOCALAPPDATA%\TASEMS-data\logs\errors.log (kept 30 days, no passwords or
   personal data beyond the page address), so a future error can be sent without a screenshot of the black window.
3. A plain error page in TASEMS's look ("Something went wrong — the office has been told; go back") with the time,
   instead of the bare "Server Error (500)".

Built in v60 (lead's "kar do", 12 Dec 2026): Rounds 70 and 71 as proposed. Notes:
- R70-C: combining is offered only between sections of the **same class** (same branch and session); a section whose
  bell times have no lecture at that start and end time is named in the refusal.
- R71: Print / PDF / Excel from Timetable → "Print / download", and Print / PDF on each class and teacher timetable.
  The grand tables are added to the same panel. Teachers see their own timetable as before ("My timetable").
- R72: errors.log (TASEMS-data\logs, 30 days) and the plain error page are in. The cause on the Detail changes page is
  still not found on the demo: waiting for the lead's photo of the black TASEMS window (or the errors.log file) after
  installing v60.
- R72 cause (lead's errors.log, 12 Dec 2026, v60): the Recent list shows requests the staff member withdrew; those
  have no "decided by", and `decided_by.get_full_name|default:decided_by.username` raised "Failed lookup for key
  [username] in None". Fixed in v61 with a `who` filter ("—" when empty), used on every such name in the templates;
  test: a withdrawn request on /staff/changes/.


## Round 73 — Timetable redesign: printed page, Print / download, on-screen timetable (lead, 12 Dec 2026, voice note) — **built (v62)**

Lead: the Timetable page and the new "download different timetables" part are not good, neither the design nor the
experience. A whole class must come on **one A4 landscape page**, nothing going to a second page. Look at it as a
senior graphic designer: like the date sheet in quality, but **not** the date-sheet style — simple, minimalistic,
logo, every alignment exact. Re-check the Print / download part and the timetables inside, and make them
interactive and easy.

What is wrong now (v61):
- Printed page: days across and periods down, so Monday–Thursday repeat the same column four times; the time is
  written in every box; Friday is a narrow second table; the page is half empty; "The Arqam Schools" twice in the
  heading; emoji icons on the bands; "Per iod" breaks in two.
- Print / download: a fold-open box above the steps with seven radio buttons, two drop-downs and loose tick boxes;
  nothing shows what will come out (how many pages), and a choice (e.g. a class) works only if its radio is picked.
- Class timetable on screen: the same days-across layout, long page, time repeated in each box.

Proposal (mockup sent with this note: one class, A4 landscape, one page):
1. **The printed class timetable** — days down (Monday … Friday), lectures across (1 … 8), as a real school
   timetable is read:
   - Heading: logo and THE ARQAM SCHOOLS with the campus line on the left; "Class Four-Rose" large on the right with
     "Class timetable · Session 2026-27". One thin line under it.
   - One info line: class teacher · Monday–Thursday times · Friday times · lectures a day / a week.
   - Lecture number and time once, at the top of each column. Each box: subject (bold) and teacher (small); no
     teacher for now → only the subject; combined → "with Four-Daisy" under it.
   - Assembly and Break as thin soft strips running down the page (time written once, Friday's break time beside
     it). Friday's own times in small red above each Friday lecture; Friday's empty boxes faintly hatched.
   - Rows grow to fill the page; text gets smaller by itself only when there are many lectures — always one page.
   - Footer: "Knowledge with values. Education with purpose." · www.thearqam.com · printed date. No emoji.
   - Colours: school blue for the day column and numbers, warm cream for breaks, red only for small accents.
2. **The printed teacher timetable** — the same page and grid; each box the class-section and subject; free
   lectures left white; the info line gives lectures a week and free lectures.
3. **Grand timetable** — the same clean look: one row per section (or per teacher), lectures across, short subject
   and teacher in each box; Monday–Thursday on one page set and Friday after it; as few A4 landscape pages as
   needed, with the heading on each page.
4. **Print / download as its own tab** on Timetable ("Classes · Teachers · Clashes · **Print & download**")
   instead of the fold-open box:
   - Three large cards to choose from: **Class timetables** · **Teacher timetables** · **Grand timetable**.
   - Under the chosen card, one simple choice row: Class → *All classes* / *One class ▾* / *Pick sections* (chips
     you tap on and off, with "Select all"); Teacher → *All teachers* / *Pick teachers* (chips with a search box);
     Grand → *By section* / *By teacher*.
   - A live line: "**5 pages** · A4 landscape" that changes as you pick; a small preview picture of the first
     page.
   - One row of buttons: **Print** · **Download PDF** · **Download Excel**. Nothing is opened until one is pressed.
5. **Quick selection from the lists**: on the Classes and Teachers tabs, a tick box on each row; ticking shows a
   bar at the bottom "3 selected — Print · PDF · Excel". The Print / PDF buttons on each class and teacher page stay.
6. **Class timetable on screen** uses the same days-down layout as the paper (what you see is what prints): times
   once at the top, breaks as strips, Friday times inside Friday's boxes; shorter page. Change timetable (the
   editor) keeps its working layout; the phone keeps the day cards.
7. Excel keeps the same layout as the printed page (one sheet per class or teacher, set to A4 landscape).

Lead's changes to the mockup (12 Dec 2026, second mockup sent):
- Title THE ARQAM SCHOOLS larger; "Samanabad Campus · Faisalabad" right under it with less space, spread to the
  title's full width; the two lines centred on the logo's height.
- "Class Teacher" with a capital T.
- **Days across the top (Monday … Friday), lectures down the side** (as TASEMS showed it before): lecture number
  with its Monday–Thursday time in the left column; Assembly, Break and Dispersal as cream strips across the page
  (Friday's time beside them); Friday's own time in small red at the top of each Friday box; Friday's boxes after
  its last lecture faintly hatched.
- **Minutes in brackets after every time**, one point smaller: under each lecture time "(35 min)", on Friday's times,
  and on Assembly, Break and Dispersal (Monday–Thursday and Friday).
- Footer: only "Printed on 12 Dec 2026" (no motto, no website).
Rest of the proposal (points 2–7) waiting for the lead.

Lead's changes to the second mockup (12 Dec 2026, third mockup sent):
- THE ARQAM SCHOOLS and the campus line moved down a little, so the two lines sit on the logo's centre line.
- **Friday's Break shown separately** in Friday's column with its own time (Monday–Thursday's strip covers only
  Monday–Thursday), because the times differ.
- **Friday's Dispersal right under Friday's last lecture** (e.g. under Al-Quran), with its own time; Monday–
  Thursday's Dispersal strip after lecture 8 covers only Monday–Thursday. Assembly stays one strip when its time is
  the same on every day (otherwise split the same way).

Built in v62 (lead: "is design ke upar ab bana dein", 12 Dec 2026): points 1–7 with the three rounds of mockup
changes. Notes:
- The printed page is always in English (like the date sheet): Urdu letters are too tall to keep a class on one page.
- The small preview picture of the first page (point 4) was left out; the line gives the number of pages.
- The old Print / download box opened a new tab on every click (the filter forms' auto-submit); the new tab and the
  tick bars are kept out of it.
- The teacher's own timetable page on screen keeps its layout; its Print / PDF use the new page.

Fix in v63 (lead, 14 Dec 2026: Print and PDF of a class showed "Something went wrong"): the "Printed on" date used
a Linux-only date format that Windows rejects. Fixed; a test guards against it.


## Round 74 — Free periods and substitutes (replacement teachers) (lead, 15 Dec 2026, voice note + screenshot) — **built (v64, staff app 1.1; "kar do" 15 Dec 2026)**

Lead: (1) show each teacher's free time in the system's timetable and in the staff app; (2) when a teacher is away
(ill, on leave, any reason) the Principal, or whoever arranges cover, sees each of that teacher's lectures today with
the teachers who are free at that time, and assigns a substitute; (3) the staff app's "My lectures today" shows the
whole day: lectures, **free time "from … to …"** in the gaps (e.g. 10:10–10:45), and a **highlighted substitute
lecture** ("from this time to this time, this class"); (4) the substitute gets a notification. "Sketch first, then we
implement." Mockups: project files `tasems/substitution-design/` (principal.png, ttable.png, today.png, notif.png).

What exists already: Timetable → Teachers → "Who is free? — for a substitute" (one day and one lecture time at a
time, `timetable.who_is_free`); the teacher's week (`teacher_grid`); approved leave (`hr.LeaveRequest`) and the day's
attendance (`hr.StaffDay`); the staff app's Today list (`staffapp.services.lectures_on`). No push notifications yet:
the Android app is a WebView with no Firebase.

Proposal:
1. **Free time everywhere.** A teacher's free time = a lecture period (not Assembly/Break/Dispersal) of their bell
   times on that day with no lecture for them. Bell times = the set of the sections they teach most (their class's
   set when they are a class teacher). Before the first lecture and after the last one count too, inside the school
   day.
   - System → teacher's timetable: free boxes show "Free" (light green hatching) and the top line gives
     "24 lectures a week · 16 free periods". The printed page keeps free boxes white (as in R73).
   - Staff app → My lectures today: a "Free time" row with its from–to time and minutes, hatched grey, with a
     "Free" pill; breaks keep their own rows. A small line on top: "7 lectures · 1 substitute · 1 free time".
2. **Timetable → new tab "Substitutes"** (Principal and anyone given the new permission "Assign substitutes"):
   - Date (today by default, ◀ ▶ to plan tomorrow); counts: teachers away · lectures to cover · assigned · still
     without a teacher.
   - **Away today** list (left): filled by itself from approved leave covering the day and from teachers with no In
     by a set time (setting, e.g. 8:15; off by default until the machine data comes in early enough); plus
     "+ Mark a teacher away" (reason: Sick, Leave, Official duty, Other; whole day or some lectures). Each shows
     "2 of 5 lectures covered".
   - For the chosen teacher, each lecture of the day (combined lectures once): class · subject, and the teachers
     **free at that time** — present today (In marked or no machine data yet), not on leave, not away, no lecture
     and no other substitute then. Sorted best first, ★ on the best: teaches that class, then that subject, then
     fewest lectures today, fewest substitutes this week. Each shows "3 lectures today · 1 sub this week".
   - **Assign** one tap; "Assign all ★ suggestions" in one go; Change / Remove after. When no one is free: "Pick a
     busy teacher" (warns of the clash), or a note (e.g. combine with another section, self-study).
   - Assigned rows show "Notified 7:41 · Seen 7:52" or "not seen yet".
   - **Print substitute sheet** (A4, for the staff room) and **WhatsApp list** (text to copy).
   - The teacher's own free periods are shown greyed: "Free period — nothing to cover".
3. **Staff app → Today**: the substitute lecture sits in its place in the list, **highlighted orange** with a
   "Substitute" pill: time, class · section, subject, "for Ayesha Noor". A banner on top until the teacher taps
   "OK, seen" (that tick goes back to the Principal's screen). The lecture also shows in the teacher's timetable for
   that week (not in the printed timetable). If a substitute is removed, that time shows as free time again.
4. **Notification** to the substitute when assigned, changed or removed: "Substitute lecture today · 10:10–10:45 ·
   Five · Pansy · Urdu · In place of Ayesha Noor". In English or Urdu by the staff member's language. Delivery:
   see question 1 below.
5. **Records**: Reports → Substitutes: by month, how many substitute lectures each teacher took and how many each
   absent teacher needed (fair sharing; can feed into pay later only if the lead asks).

Data (new model, academics app): `Substitution` — branch, date, timetable entry (absent teacher's lecture; one per
entry per date; combined lectures via the entry's group), absent teacher (Employee), substitute (Employee, empty =
not covered), reason (leave / absent / duty / other), leave (link to LeaveRequest, optional), note, assigned by,
assigned at, notified at, seen at. `TeacherAway` — branch, date, employee, reason, from/to period (empty = whole day),
created by. Audit log on both. Permission `academics.assign_substitute`. `HRSettings.absent_after_bell_minutes` (default 30).
For notifications: `StaffNotice` — employee, text, link, created, delivered at (by the app's 15-minute check), seen at.

Questions for the lead:
1. Push notification: (a) **Firebase (Google) push** — free, arrives at once even with the app closed; needs a
   Firebase project on the school's Google account and a new app version that all staff install once; or (b) the app
   checks for news every 15 minutes in the background (no Google account; may arrive late, some phones stop it); or
   (c) no push: banner inside the app + WhatsApp list only. Suggested: (a), with the banner and WhatsApp as backup.
   **Lead's choice (15 Dec 2026): (b)** — the app checks every 15 minutes in the background (Android WorkManager,
   no Firebase / Google account). Needs a new app version (versionCode up) that staff install once. The in-app
   banner stays; the Principal's screen shows "not seen yet" so a late one can be followed up on WhatsApp.
2. Who can assign: Principal only, or also Vice Principal / Coordinator? (Suggested: anyone given "Assign
   substitutes"; Principal by default.)
   **Lead (15 Dec 2026): Principal, Vice Principal and Coordinator** — the permission is given to those three roles
   by default.
3. Automatic "away" from no In by a set time: yes / no, and which time?
   **Lead (15 Dec 2026): yes — 30 minutes after the school's bell time**, for all staff, not only teachers. E.g.
   bell 8:30 → absent at 9:00; bell 7:30 → absent at 8:00. Bell time = the first bell of the day (Assembly start) of
   the staff member's bell times (teachers: the set they teach most; other staff: the campus's earliest set; Friday
   uses Friday's times). At that time anyone with no In shows as **Absent** on the day and as "away" on the
   Substitutes tab. If an In comes later (machine file or by hand), the day follows the usual rules again (e.g.
   Late) and their lectures still uncovered drop off the list; substitutes already assigned stay unless removed.
   Leave, holidays and off days are never marked absent.

Built in v64 (lead: "kar do", 15 Dec 2026) as proposed, with the lead's three answers. Notes:
- Point 5 is on the Substitutes page as "This month by teacher" (substitute lectures taken, own lectures given to
  others, not covered), with Print. The teacher's timetable also lists this week's substitute lectures.
- Staff with no biometric machine ID are not marked Absent by the 30-minute rule (their attendance is entered by
  hand, as since R7).
- The staff app 1.1 must be signed with the school's key (`tasems-staff.keystore`, kept by the lead) so phones update
  in place; Claude built and checked it with a test key only. Not tried on a real phone.


## Round 75 — Staff app attendance: computer code before the name (lead, 15 Dec 2026, voice note + screenshot) — **built (v64)**

Lead: on the staff app's Mark attendance page, each student's **computer code** (Comp. code, `Student.admission_no`)
should show before the name: code · name · P / A / Lv / Lt. Mockup: `tasems/substitution-design/register.png`.
Proposal: the code in a small blue box at the start of each row, a header row "Comp. code · Name · Attendance"; order
stays as now (by name); long names wrap under the name, the buttons do not move.

## Round 76 — Changes noted by the lead (15 Dec 2026, voice notes + screenshots) — **built (v65; "kr do" 15 Dec 2026)**

Lead: "Abhi kuch karna nahi hai, sirf ye sari changing note kar lein, main baad mein batata hoon." More points may
follow.

- R76-1. **Timetable → Teachers → "Who is free? — for a substitute": better layout** (screenshot, school PC, Tuesday
  8:40–9:15, Boys and Girls 6–10). Today Free and Busy are two long run-on lines of names separated by dots, hard to
  read with 60+ teachers. Proposal (to confirm): a count on top ("23 free · 58 busy"); **Free** as a grid of name
  chips (green), in name order, each chip opening that teacher's timetable (and, for today, a link to Substitutes);
  **Busy** as a table or grid of cards: teacher · class-section · subject, grouped by class (Play Group … Ten) or
  sortable; a search box to find a name; on the phone one column.
- R76-2. **Change timetable: saving with a clash keeps both lectures** (screenshot, Pre-Nine-Tulip, Muhammad Anwar
  already in Nine-Rose, Monday–Thursday period 6). Today the editor stops with "Not saved: a teacher would be in two
  places at once" and offers only "Save and empty those boxes in the other classes". Lead: saving must not take the
  lecture out of the other class; **save both**, and show it under **Clashes** (Timetable → Clashes, and the red
  "Clash" mark on both classes and the teacher's timetable) so it can be fixed later. Proposal (to confirm): the
  warning stays, with two buttons — **"Save anyway (show as a clash)"** (new, the main one) and "Save and empty those
  boxes in the other classes" (as now); the clash count on the Timetable home goes up until it is fixed.
- R76-3. **Computer code next to every student name on the attendance pages, and wherever two students could be
  confused** (lead: two children can have the same name). Attendance pages that show names without the code today
  (checked in the code): Take register (`attendance/take.html`), Absent students (`absentees.html`), Today /
  people lists (`today.html`, `_people.html`), Reminders (`remind.html`). Other student lists without the code, to
  go through with the lead: Exams — enter marks, ratings, remarks, section results; Fees — vouchers, family vouchers,
  receive, quick receive, collections, concessions; Hifz record; Notices → compose (choosing students); Waiting /
  needs attention; Admissions detail; parent portal home and slips. Proposal (to confirm): the code in a small blue
  box before the name (as in R75), or "Name (4012)" where space is tight; printouts keep their own layout unless the
  lead asks.

## Round 77 — Class tests and student notes in the staff app (lead, 15 Dec 2026, voice note) — **built (v65; "kr do" 15 Dec 2026)**

Lead: "Iska flow kya banega, app ke andar kaise integrate karenge, system mein kaise show hoga, pehle mujhe bata
dein, aise screenshots dikha dein, phir isko aur baaqi jo changings ko implement kar dein." Mockups (made-up names
and codes): project files `tasems/round77-design/` (flow, a1–a4 staff app, s1–s2 system).

- R77-1. **Class tests** (separate from the 4 exams: Assessment 1, Assessment 2, Mid Term, Final).
  - Staff app → Classes → Class tests → New: class and subject (only from the teacher's own timetable), chapter /
    topic, total marks, date (today by default). "My recent tests" shows done and unfinished tests.
  - Marks entry: class list with computer code; students marked Absent in that day's attendance come pre-filled as
    Absent (teacher can change it); marks above the total are refused; "Save, finish later" or "Make result".
  - Class result sheet (school header, class, subject, chapter, date, teacher, total): students, appeared, average,
    highest, pass %, each student's marks, %, grade (from the school's grading scheme); highest marked, below pass in
    red. Buttons: WhatsApp share, Save JPG, PDF.
  - System: Academics → Class tests list (filters by class, subject, teacher, dates) for Principal / VP /
    Coordinator; student page Progress tab: class tests by subject (number of tests, last 6 as small bars, average,
    last test); progress report print: one line per subject with number of tests and average % for the term.
  - Data (proposal): `ClassTest` (branch, section, subject, teacher, date, chapter, total_marks, finished_at,
    created_by) and `ClassTestMark` (test, student, marks or absent, unique per test + student).
- R77-2. **Student notes** (complaints, behaviour, good work).
  - Staff app → Classes → class → student (or from the attendance list) → Add note: type (Complaint / Good work),
    category (Homework not done, Discipline, Late, Uniform, Disrespect, Fight, Other — list to confirm), level
    (Normal / Serious), note, "Tell the Principal now". Shows if the student already has complaints in the last 30 days.
  - System: Students → Student notes for Principal / VP / Coordinator: counts (new, serious this week, this month),
    filters, new notes on top, "Write action" (action taken is saved with date and name), side list "3 or more
    complaints in 30 days" and counts by category. Serious notes (or "Tell the Principal now") reach the Principal's
    staff app as a notice (Round 74 notices).
  - Student page Progress tab: notes timeline with teacher, status and action.
  - Data (proposal): `StudentNote` (branch, student, section, date, kind, category, level, text, teacher,
    notify_principal, seen_at/seen_by, action_text, action_at/action_by).
- Questions for the lead: should parents see class test results or notes (parent portal), or only via the teacher's
  WhatsApp share? Category list OK? Can a teacher edit a test / note after saving (proposal: same day; Coordinator
  any time)? Progress report: class test average per subject per term OK? Who may see notes (proposal: Principal,
  VP, Coordinator, and the class teacher of that class)?
- **Lead's answers (15 Dec 2026):** parent portal is not built yet — keep the data ready to show there later; for now
  the teacher sends the result to the class's WhatsApp group as an **A4 portrait sheet in the date sheet's style**
  (all information on top, marks per student, totals at the bottom). Categories OK. A teacher can make a test and
  enter marks **any time** (e.g. 4–5 days later, with the test date); a Coordinator can also make tests, enter and
  change marks. Notes are seen by the Principal, Vice Principal, Coordinator, Admin, Director and the class teacher.
- **Built (v65):** as above; see CHANGELOG 0.84.0. Not done: parent portal display (no portal yet); notes are not on
  the printed progress report.

## Round 78 — A subject taken off a class in Setup still showed elsewhere (lead, 15 Dec 2026, voice note) — **built (v67)**

Lead: "Reading and Speaking" was added, then unticked and saved in Setup → Class subjects for Play Group, Nursery and
Prep. It went from Setup but still showed in Academics → Timetable (Subject teachers) and in Exams & Results → Date
sheet (edit). "Yahan se bhi khatam hona chahiye … isko theek karein."

- Cause: unticking only removed the class ↔ subject link. The section's subject teacher row (SectionSubject), the
  timetable lectures and the exam papers made while it was listed stayed, and those pages show whatever exists.
- R78-1. Saving Setup → Class subjects with a subject unticked also removes, for the **current session**, that
  subject's subject teacher rows of the class's sections, its timetable lectures in those sections, and its papers
  for the class that have **no marks**. A message lists what was removed. Written to the audit log.
- R78-2. Papers **with marks** are kept and named in the message (remove from Exams → Papers → "Remove with its
  marks", the lead's rule of 3 Dec 2026). Past sessions, class tests and Summer Vacation Work are never touched.
- R78-3. For subjects unticked before v67, the class's Setup page lists "Not in this class's list, but still used"
  with counts and a **Take off** button (network Setup permission only).
- Not changed: on a section's Subject teachers page, "Add another subject" still lists every active subject, so a
  subject can be given to one section on purpose.

## Round 79 — Staff app "My week": free periods, minutes, substitutes in advance (lead, 15 Dec 2026) — **built (v69)**

Lead's screenshot: staff app → Classes → My week (day buttons Mon–Fri with lecture counts, then the day's lectures).
Build only after "kar do". (Round 78 is the removed-subjects fix in another thread.)
- R79-1. **Free periods in My week**: in the same list and design, between the lectures in time order, show each free
  period (e.g. "10:10–10:45 · Free"), as on the Today screen (R74). Breaks stay out unless the lead asks.
- R79-2. **Minutes under the time**: under each time show the length in brackets, e.g. "09:00–09:35" then "(35 min)",
  for lectures and for free periods.
- R79-3. **Substitutes shown in advance**: when the Principal / VP / Coordinator gives a teacher a substitute lecture
  for a later date (e.g. a teacher's leave is 2 days away), that day in My week shows it at once ("Substitute ·
  Five Rose · English · in place of …"), marked like on Today. Today the notice already goes to the substitute when
  it is assigned (R74 "Substitute lecture on <day>"); the app picks it up on its 15-minute check. The lecture the
  away teacher loses could also show as "Covered by …" on her own week (proposal).
- Needs: My week to work on real dates (this week's dates, or the next 7 school days from today, so a Friday shows
  next week's Monday), not only weekdays. Proposal: the next 7 school days from today, date on each day button.
- R79-4. **Better buttons in My classes → Classes and subjects** (lead's screenshot: "Add note · New test" links look
  weak). Under each class name and subjects, two full-size buttons side by side with icons: red-tint "Add note"
  (pencil) and blue "New test" (+). The two top boxes (Class tests, Student notes) made shorter: icon in a tinted
  square, text on one or two lines. Mockup: project files tasems/round79-design/class-buttons.png.
- R79-5. **Add note and class test screens, full UI/UX pass** (lead: computer codes sit above the names and the
  alignment is bad). Every student list: computer code in its own fixed column first, then the name, all rows lined
  up (the note's student list showed the code above the name because the row stacks its parts). Add note: student
  list marks recent complaints / good work; form with Type as two big cards, Category chips, Level as one
  Normal/Serious bar, "Tell the Principal now" as a switch. Marks: narrower rows (code · name · marks · "A" for
  absent) so more students fit; recent tests as one line each with a date box and status (Done / N left), the whole
  row tappable. Mockup: tasems/round79-design/note-and-test-screens.png.
- R79-6. **New class test: class and subject picker** (lead's screenshot: one long dropdown "Five · Daisy · Art",
  "Five · Daisy · English" …). Instead: 1. Class as tap cards (class teacher's class marked, student count),
  2. Subject as chips for that class (only the subjects she teaches there; a manager sees all), 3. Chapter / topic.
  Opened from "New test" on a class, that class (and its first subject) is already chosen. Total marks: quick buttons
  (proposal 10, 20, 25, other) plus typing; date: Today / Yesterday / Other. A summary line before "Next: enter
  marks". Mockup: tasems/round79-design/new-test-picker.png.
- R79-7. **Share the day's attendance** (lead): after the class teacher saves the day's student attendance in the
  staff app, show "Share picture (WhatsApp)" and "PDF" there too, as on the class test result. A good-looking A4
  portrait image in the same style as the test result sheet: logo, ATTENDANCE tab, class · date · teacher, counts
  (present, absent, leave, late), the list in computer-code order with status (absent / leave clearly marked), and
  totals at the bottom. Mockup to be shown before building.
- Question for the lead: My week = this Monday–Saturday, or the next 7 school days from today (proposal)?
- R79-8. (lead, 15 Dec 2026) Today: assembly and break rows too wordy — one thin line. Class tests / Student notes
  boxes: icon and title only.
- Bug (lead, 15 Dec 2026): Share on the class test result showed the file in WhatsApp but sent nothing — the app
  fetched /exams/… which the app sign-in may not open. Fixed in v69 (see CHANGELOG 0.85.0).
- **Built (v69):** R79-1…8 as above. My week: next 7 school days (proposal; the lead did not choose, easy to change).
  Lead said "kar do" for all design changes on 15 Dec 2026.

## Deferred by the lead (17 Dec 2026)
- **Paid AI** (Teacher Assistant, Question Paper Generator, summaries; M13b) and **fee data from outside** (arrears
  from the old software, Bank Alfalah's API document and test account, JazzCash's real file layout): skipped for now.
  Lead: these will be taken up when the work on fee vouchers starts; until then other changes come first.

## Round 80 — Staff app: sharing a class test result to WhatsApp (lead, 17 Dec 2026, screen video) — **built (v70, staff app 1.2; lead "ok sab kr do" 17 Dec 2026)**
Seen in the video's stills (the sound could not be heard; to confirm with the lead), on the staff app 1.1 with
Five · Jasmine · Art (15 Dec 2026):
- **Share picture (WhatsApp)** opens WhatsApp's "Send to"; the item sent shows as a *document*
  ("Five-Jasmine Art class test result (15-12-2026)"), not as a picture.
- **PDF** opens result.pdf (12 kB) in WhatsApp with "Add a caption…"; after sending, the chat shows
  **"The file you picked was not a document."**
Waiting for the lead to say what is wanted (and whether anything else was said in the video); then a fix with the
next installer.

## Round 81 — Staff app: Class tests and Notes boxes smaller and neater (lead, 17 Dec 2026, voice note) — **built (v70, as the mockup; lead "ok sab kr do")**
Lead: the two boxes (notes and marks / class tests) can look better; make them smaller, remove the text under them,
keep only the two boxes; send a redesigned screenshot first.
Proposal (mockup: project files tasems/round81-design/tests-notes-boxes-before-after.png), on Today and My classes:
one slim white strip split in two — "Class tests" and "Notes", each on one line with a small icon (blue for tests,
red for notes) and a › arrow; about half the old height; "Student notes" shortened to "Notes" so it never wraps.
Waiting for the lead's OK; built with the next installer.

## Round 82 — Class test result picture: simpler, readable on a phone without zooming (lead, 18 Dec 2026, voice note) — BUILT (v71, lead "Ab kr do", 18 Dec 2026)
Lead: the class test result picture (the one shared to WhatsApp) has too much detail; the marks do not show well in
the image. It should read on a phone screen without zooming.
- The top part (heading, class, subject, chapter, date, out of) stays as it is.
- Table: keep **marks** and **percentage**; **remove the Grade column**.
- **Remove the lines at the end** (total students, appeared, highest marks, below 33% and the like).
- Everything larger and easier to read in the picture (fewer columns, bigger type), so no zoom is needed.
Not built yet; the lead will send attendance changes next, then one installer.
- R82-2 (lead, 18 Dec 2026): the green **"Share picture (WhatsApp)"** button (class test result and the day's
  attendance) becomes just **"Share picture"**: remove "(WhatsApp)" so the button is smaller and neater; the green
  colour and icon stay.
- R82-3 (lead, 18 Dec 2026): **the day's attendance picture** (staff app, R79-7; templates/attendance/day_sheet.html),
  also readable on a phone without zooming:
  - Remove the info row under the class bar (**Present today** % and **Students** count): the same figures are already
    in the totals row at the end.
  - Write the **class teacher's name** at the top instead, e.g. under the class name ("Five · Rose"), so that row goes
    and the table moves up.
  - Remove the line at the foot (**"Red: absent · Orange: on leave"** and "The Arqam Schools · TASEMS").
  - Larger, easier type overall (as for the class test picture, R82).
- R82-4 (lead, 18 Dec 2026, screenshot of Five · Rose register in the staff app): the button **"Share today's
  attendance (WhatsApp / PDF)"** above the register becomes **"Share today's attendance"** (remove "(WhatsApp /
  PDF)"). Its size is fine, but it should look better: today it is a plain white box whose text runs to both edges.
  Proposed: a neat button with the share icon, green like "Share picture", text on one line with space around it.
- R82-5 (lead, 18 Dec 2026, photo of a staff member's page in the office, More ▾ menu): the red **"Staff member is
  leaving"** in the More menu is too long (it breaks into two lines over Delete). Write only **"Left"** (one word, one
  line), with Delete under it as now. (The lead also said "Leaving" while thinking aloud; "Left" used unless the lead
  prefers "Leaving".)

Built in installer v71: the JPG is a narrow phone page (125 mm wide, rows and type sized by the class size); the PDF
keeps the A4 page. Grade column, totals table and foot lines removed; class teacher under the class name; "Left" used.

## Round 83 — Timetable → Clashes: interactive, fix a clash right there (lead, 18 Dec 2026, photo + voice note) — BUILT (v71, lead "Ab kr do", 18 Dec 2026)
Lead: the Clashes tab is a plain list (15 lines such as "Mamoona Amber — Monday, Period 7: Pre-Nine-Tulip (Physics),
Ten-Pansy (Physics)"); make it interactive and easy to understand, and let the office fix a clash there: choose which
lecture stays and give the other to another teacher.
Proposal (mockup: project files tasems/round83-design/clashes-mockup.png):
1. Figures on top: clashes, left to fix (the same clash on several days counted once), fixed today; All / By teacher /
   By day.
2. One card per clash, the same clash on Mon–Thu grouped into one card with the days marked red.
3. The two lectures side by side with "CLASH" between them; tap one to keep (green "Keep with <teacher>"), the other
   turns red "Give to another teacher"; "Swap which one stays".
4. "Choose teacher" list for the other lecture: only teachers free at that time on those days, teachers of that
   subject first; "Same change on Mon, Tue, Wed, Thu" ticked; Save.
5. Two sections of the same class with the same subject (e.g. Pre-Nine Daisy + Tulip, Biology/Computer): a hint and
   "Make it a combined lecture" (R70-C) — then it is not a clash.
6. A fixed clash stays as a faded card "Fixed — …" with Undo until the page is left.
Built in installer v71 (apps/academics/clash_fix.py, templates/academics/_clash_cards.html). The days of a fix are
ticked per day (all ticked by default); the faded "Fixed — …" card with Undo stays for an hour in that sign-in.
A teacher is offered only when free at that time on every day of the clash, and is checked again on Save.

## Round 84 — Hiring: TASEMS and Google Drive CV Bank kept the same; whole hiring flow simpler, fewer clicks (lead, 19 Dec 2026, voice note) — BUILT (v72, lead "ye changings kar dein", 19 Dec 2026)
Lead: CVs are imported into the branch the office is signed in to (Samanabad Campus / Head Office hiring). "Came By"
means how the CV arrived: WhatsApp, email, dropped at the office, etc. Many CVs are already in TASEMS with CV numbers;
check them against the Google Drive CV Bank (242 candidates, codes CV-0001 … CV-0243, made 19 Dec 2026 with Claude),
put the missing ones on each side, so both hold the same CVs. Then go through the whole hiring process again and make
it minimal, easy, with the fewest clicks.

Found (19 Dec 2026):
- The Drive CV Bank already holds the November batches (TASEMS-CVs-1 … 4 ZIPs, imported into TASEMS 13–16 Nov): all
  20 people checked from batches 3 and 4 are in it (e.g. batch 3 = CV-0073 … CV-0087). Batches 1 and 2 are over the
  Drive connector's 10 MB download limit and were not checked one by one.
- So **the 3 new ZIPs (all 242) must not be imported as they are**: for everyone already in TASEMS the importer adds
  a second CV with a new CV number (it matches by mobile / CNIC), and a person without mobile or CNIC becomes a second
  record. Import only the people not yet in TASEMS.
- Two numbering systems: TASEMS CV No. (1, 2, 3 … per branch) and the Drive codes CV-0001 …. Proposal: TASEMS CV No.
  is the one number; Drive file names follow it after the sync.

Proposal (mockup: project files tasems/round84-design/hiring-flow-mockup.png):
Sync
- R84-1. Sync once now: the office downloads the CV bank Excel (Hiring → CV bank → Excel); Claude compares it with the
  Drive bank and makes (a) an import file of only the Drive CVs not in TASEMS, (b) the list of TASEMS CVs missing in
  Drive, (c) Drive files renamed with the TASEMS CV No.
- R84-2. Import is safe to repeat: a row whose person already has a CV with the same received date is **skipped**
  ("already in TASEMS"), not added again; the check screen shows New / Adds a CV / Already there.
- R84-3. CV bank → **Download CVs (ZIP)** for the list as filtered: one file per CV named "CV-<No> - Name - Post",
  plus the Excel, to keep Drive the same as TASEMS (and as a backup).
- R84-4. Import page: one **Came By for the whole file** (e.g. all WhatsApp), used where a row's Came By is empty.
  Options stay: In hand at school, WhatsApp, Email, After an advertisement, Online, Referred, Other.
Simpler flow
- R84-5. **Hiring home**: four boxes — new CVs not checked, open vacancies, today's interviews / demos, selected
  waiting to join — each opens its list.
- R84-6. CV bank: **tabs** New · Relevant · Later · In process · Hired · All (with counts) in place of the eight
  drop-downs; search always on top; the other filters under "More filters".
- R84-7. **Check new CVs one by one**: the CV picture / PDF and the main details on one screen; Relevant / Keep for
  later / Not relevant in one click (keys 1 / 2 / 3), saved and the next CV opens; reason optional. Today: open the
  CV, pick, Save, back = 4 clicks and 3 page loads per CV.
- R84-8. Vacancy board: buttons on the card itself — "Spoke" (opens a small box for the interview date and time:
  call and next step in one save), "Did not pick up", "Marks", "Create staff record"; no separate step page needed.
- R84-9. **WhatsApp invite** button (free wa.me link): a ready message with date, time, campus and what to bring.
- R84-10. CV bank: tick several CVs → "Shortlist for a vacancy" (today only from the vacancy page or one by one).
To confirm with the lead: Came By for the 242 Drive CVs — proposed: paper scans = In hand, WhatsApp files = WhatsApp,
the rest = Other unless the office knows.
Built in installer v72 (lead, 19 Dec 2026: "ye jo changings hain ye kar dein"; the 3 import ZIPs were put in Drive
CV Bank → 3 TASEMS Imports): R84-2 to R84-10. R84-2 rule: a row is skipped when its person (same mobile or CNIC; with
neither, the same name and the same date) already has a CV received on that date or later — so the 3 ZIPs can be
imported after v72 is installed, and only the CVs not yet in TASEMS are added. The CV bank Excel now has a CNIC
column. Menu: Hiring → Hiring home first. R84-1 (renaming the Drive files with the TASEMS CV No.) is done by Claude
after the import, from the CV bank Excel. Came By of the 242: still to confirm with the lead.

## Round 86 — Hiring: CV bank linked with the Google Drive CV Bank folder (lead, 19 Dec 2026, voice note) — NOTED, proposal only, waiting "kar do"
Lead: can TASEMS's CV bank be linked to the Google Drive CV Bank folder? And if all old CVs are taken out and uploaded
again, will they be duplicated? (Answer: not from v72 on — R84-2 skips CVs already in TASEMS.)
Proposal (free, no Google account keys in TASEMS, works with the local school PC):
- Google Drive for desktop (free) on the school PC keeps the Drive "CV Bank" folder as a normal folder on the PC.
  TASEMS is told that folder once (Setup, or HIRING_DRIVE_FOLDER in TASEMS-data\config.env).
- R86-1 TASEMS → Drive: every CV file in the CV bank (old ones once, then each new one) is copied into
  "CV Bank\TASEMS CVs" named "CV-<No> - Name - Post"; Drive for desktop uploads it. A changed name or post renames it.
- R86-2 Drive → TASEMS: a ZIP / Excel put in "CV Bank\3 TASEMS Imports" shows on Import CVs and Hiring home as
  "New file in Google Drive — Check and import" (one click to the usual check screen; nothing saved without Import);
  imported files move to "3 TASEMS Imports\Done".
- Not proposed: Google Drive API inside TASEMS (needs a Google Cloud project, sign-in keys, internet on every run,
  more to maintain) — only if the PC cannot run Drive for desktop.
To confirm with the lead: is Google Drive for desktop installed (or may it be installed) on the Samanabad TASEMS PC,
with the school's Google account?

## Round 87 — Online Teacher Application Form: simpler and minimal (lead, 21 Dec 2026, three voice notes) — BUILT (v73, lead "kr do", 21 Dec 2026)
Lead: make the online hiring form simple and minimal so a person can fill it easily. More points to follow
("main batata hoon baqi"). Mockup: project files tasems/round87-design/.
- R87-1. Remove "Post applied for" and "Campus" from the top; the form starts with Personal information.
  (Post is required in the CV bank, so online CVs are saved as **Teacher** — the form is the Teacher Application Form —
  and the office can change it on the CV. To confirm with the lead.)
- R87-2. Personal information, in this order: Name, Father's name, CNIC, Date of birth, Gender, Phone 1, Phone 2,
  Email address, Marital status, Current address.
  Removed: Spouse's name (if married), Father's / spouse's phone, Children (number and ages), Permanent address.
- R87-3. "Academic qualifications" and "Skills and certifications" become one section:
  **"Qualification, Skills & Certifications"**. Only the **last qualification**, fields in this order:
  Level (Matric / Intermediate / Bachelor / Master / Other), Institution, Subjects, CGPA / Grade / Marks,
  Completion year. Below it, in the same section, a separate "Skills & Certifications" box.
  (Today: five rows, one per degree, each with Institution, Subject, Grade / marks, Year.)
- R87-3a (lead, third voice note): qualifications can be **added more than once**, like experience: one
  qualification box shown (Level, Institution, Subjects, CGPA / Grade / Marks, Completion year), then
  "+ Add another qualification" adds more, each with Remove. Skills & Certifications stays one open box.
- R87-4. Professional experience: no fixed Job 1 / 2 / 3 rows. A button **"+ Add experience"** opens one box
  (Institution, Position, Duration in years, Subjects taught); "+ Add more" adds another, each with Remove. Nothing
  shown if the person has no experience.
- R87-5. Teaching preference stays (tick the subjects you can teach, class levels); neater, even layout (same-size
  chips in an even grid).
- R87-6. Remove section 8 "Other questions" (travel, motivation, social media, strengths) and section 9 essay
  (My Self English + Urdu) completely.
- R87-7. New: **Attach your CV** — required (PDF or photo of the CV). Saved as the CV's file in the CV bank, like an
  imported CV.
- R87-8. At the end: Declaration (kept) and "Send the application".
- R87-9. Whole form easy, minimal, mobile friendly: one column on a phone, big tap targets, short labels.
- Not mentioned by the lead, kept: Salary (previous / expected) and References (two). Online CVs saved as Teacher.
  Level list also has M.Phil / PhD. Can be changed if the lead says.
- Old online answers already saved keep showing on the CV as before.

## Round 88 — Hiring: see the CV quickly, mark it and shortlist it with fewer clicks (lead, 21 Dec 2026, voice note) — BUILT (lead "Ok kr do", 21 Dec 2026; ships in v73)
Lead: from Hiring home → a vacancy, the Matching CVs list opens only when the name itself is clicked; the CV cannot be
seen from the list. A CV's own page still has the old layout; the new "Check new CVs" layout (CV on half the page,
details on the other half) should be used there. Seeing a CV, marking it relevant or not and shortlisting it should be
easy. "Add a CV" is fine for now (later).
- R88-1. Vacancy → Matching CVs: the **whole row** opens the CV (today only the name does). Ticking Shortlist still
  works without opening it.
- R88-2. Matching CVs: a **"CV" button** on each row (after Relevant?). It opens the CV in a **pop-up** on the same
  page (a new tab if the CV is a PDF the browser cannot show), so the office can look and then tick Shortlist.
- R88-3. CV bank list: the same **"CV" button** (shows "No file" when nothing is attached); one click opens the CV in
  the pop-up.
- R88-4. The pop-up shows the CV on one side and the main details on the other, with buttons **Relevant / Keep for
  later / Not relevant** and, on a vacancy page, **Shortlist for this vacancy** — one press saves and closes.
- R88-5. A CV's own page (opened from any list): **CV on half the page, details on the other half**, like "Check new
  CVs one by one"; the rest of the page (CVs received, education, experience, vacancies, notes) tidied below, fewer
  boxes, the main actions on top.
- R88-6. Change details: the **Notes** box full width and taller.

## Round 89 — CV bank list: the "CV" button cut off on the right, rows too tall; Can teach filled from the CV (lead, 21 Dec 2026, screenshot of v73 + voice note) — BUILT (lead "ok sab kr do", 22 Dec 2026; ships in v74)
Screenshot: the CV bank table is wider than the screen, so the R88 "CV" button (last column) is cut off and needs
scrolling; the mobile number breaks over two lines; long Qualification / Address make each row very tall.
Proposal:
- R89-1. The "CV" button moves next to the name (before Mobile), so it is always on screen; same on Vacancy →
  Matching CVs.
- R89-2. Mobile number on one line (no break).
- R89-3. Qualification and Address shown short (one or two lines, "…"); the full text shows on hover and in the pop-up.
- R89-4. Narrower columns so the table fits a laptop screen without sideways scrolling (lead, voice note: "left se
  right slide na ho, poora nazar aaye").
- R89-5 (lead, voice note 21 Dec 2026). "Can teach" is often empty (e.g. a web developer's CV, or no experience
  listed), but the person looking at the CV can see what they could teach. In the CV pop-up and on the CV's page,
  **Can teach (subjects) and Level** can be filled right there: tick the subjects / levels and Save, without opening
  Change details. Once filled, the CV shows in Matching CVs of the vacancies with that subject and level, and can be
  shortlisted there.
- R89-6 (lead, screenshot 21 Dec 2026). The PDF CV shown beside the details (CV page, Check new CVs, pop-up) is wider
  than its box, so a sideways scrollbar shows under it. Open the PDF "fit to width" (#view=FitH / zoom=page-width) and
  make the box take the full width, so the whole page width shows with no side scroll.
- Lead: note only; build with the next installer when asked.

Built (22 Dec 2026): CV bank and Matching CVs tables fit a 1366 px laptop screen (CV button after the name, mobile on
one line, "Can teach · Level" one column, Qualification and Address cut to two lines with the full text on hover).
CV page and pop-up: "Add / Change Can teach / Level" ticks + Save; the message names the open vacancies the CV now
matches; in a vacancy's pop-up, Shortlist stays there. PDF CVs open with #view=FitH and the box does not scroll
sideways.

## Round 90 — Staff app: the day's attendance picture and sharing it on WhatsApp (lead, 22 Dec 2026, screenshots + voice notes) — BUILT (lead "theek kar dein", 22 Dec 2026; ships with the next installer)
Lead (screenshot of One · Pansy picture, and of WhatsApp): long names go onto two lines; the totals (how many
students, how many came, how many did not) do not show; "Share picture" sends a link on WhatsApp, not the picture.
Then: two buttons instead of three — **Share absent & leave** first, then **Share attendance**; no PDF.
- R90-1: the picture (phone page, R82): names stay on one line (longer names in smaller type; narrower SR, code and
  status columns); "Total · Present · Absent · Leave" under the date at the top; the page is tall enough for the
  totals row at the end (it was cut off when names took two lines). Present counts late students too.
- R90-2: "Share attendance" sends the picture itself when the page is not in the staff app 1.1/1.2 (which keep their
  own way): in a phone browser the phone's share menu gets the picture (WhatsApp sends it as a photo); on a computer
  the picture is copied (Ctrl+V in WhatsApp) and saved to Downloads, with an "Open WhatsApp" button. The very old
  app 1.0 can only send a link and now says to download the new staff app. "Send a link instead" stays.
- R90-3: after saving attendance: **Share absent & leave** = a WhatsApp message with class, date, total students,
  present, absent, leave and the names (computer code – name) of only the absent and leave students; **Share
  attendance** = the picture. No PDF button on this screen (the class test result keeps its PDF).
Not checked on a real phone yet.
- R90-4 (lead, 22 Dec 2026, after using v74): take the lines Total students / Present / Absent / Leave out of the
  "Share absent & leave" message; the rest stays (class, date, Absent (n) and Leave (n) lists, class teacher). Built
  after v74; ships with the next installer.
- R90-5 (lead, 22 Dec 2026): take out "Send a link instead" on the attendance screen; the attendance share never sends
  a link (the class test result keeps it). Old app 1.0, which cannot send a picture, shows "download the new staff
  app" instead. Links sent earlier still open for their 3 days.
- R90-6 (lead "kr do", 22 Dec 2026): the class test result share also has no "Send a link instead" and never sends a
  link; app 1.0 shows the same "download the new staff app" note (its PDF button still opens the PDF).

## Round 91 — Staff app: Payroll button in Me, month-by-month payslip, "salary final" notification (lead, 22 Dec 2026, voice note) — BUILT (lead "ok sab kr do", 22 Dec 2026; ships with the next installer)

Lead: no new tab. In the **Me** tab put a **Payroll** button; take the monthly salary line off the Me screen. Payroll
lists each month and the salary made. Salary is paid on the **16th**; when a month's salary is finalised (1st–2nd of the
next month) the staff member gets a notification that it is final, how much, with details (leaves, cuts).
Today: R49 "My salary" page (net + received only, from Me → At school and the ⋮ menu); payroll month = calendar month;
finalise makes locked payslips; R74 notices reach the phone through the app's 15-minute check (tap opens Today).
Proposal (mockups: project files tasems/payroll-design/):
1. Me → At school: remove "Monthly salary" row and the "My salary" button; one **Payroll** button. ⋮ menu: "Payroll".
2. Payroll page: monthly salary at the top; one row per finalised month, newest first: net salary, absent/leave and half
   days, badge "Paid 16 Dec" or "Pay on 16 Jan". Only finalised months, only the person's own.
3. Tap a month → payslip: days (in month, worked, absent / unpaid leave, half days) and salary lines (monthly salary,
   absence cut, bonus, GP Fund, EOBI, advance, security, other deduction / addition with reason, net), only lines that
   apply; payment (amount, date, Cash / Bank / Online, reference) once recorded. This reverses the 8 Dec R49 answer
   (net + received only) because the lead now asks for the detail.
4. On Finalise, TASEMS makes a StaffNotice (kind "salary") for each payslip: "December salary final: Rs …" with absent /
   leave, half days, cuts and "Payment on 16 Jan". Banner on Today with "Details" → that month. No new APK.
5. Optional: when the office records the payment, a second notice "December salary paid: Rs … by Bank transfer".
Open questions for the lead: "16" = pay day on the 16th (payroll month stays 1st–last day)? Send the "paid" notice too?
- Lead "ok sab kr do" (22 Dec 2026, after the mockups): read as pay day = 16th of the next month (payroll month stays
  the 1st to the last day) and the "salary paid" notice included.
- Built: Me → At school without the Monthly salary row, one **Payroll** button (⋮ menu "Payroll"); Payroll page
  (monthly salary at the top, months with net, absent / leave and half days, "Paid 16 Dec" or "Pay on 16 Jan");
  month payslip page (about/salary/<id>/: days, salary with each addition and cut, net, payment). Finalise →
  StaffNotice kind "salary_final" for each payslip (shown until the pay day); recording a payment → "salary_paid"
  (shown a week); reopening a month puts its unseen "final" notices away. StaffNotice.link (hr 0023) gives the Today
  banner a **Details** button; opening the month marks its notices seen. Code: apps/payroll/notices.py (PAY_DAY = 16).
  No new APK (the 15-minute check and Today banner from R74). Not checked on a real phone yet.

## Round 92 — Dashboard: total students, present, absent and leave today, not only the % (lead, 22 Dec 2026, voice notes) — BUILT (lead "kr do", 22 Dec 2026; ships with the next installer)
Lead: the dashboard shows registers by section today and "Attendance 71%", but not the student numbers. It should show
how many students in total, how many present, how many absent, and the registers.
Proposal (mockups in project files tasems/round92-design/, demo data):
1. A "Students today" card at the top of "Today at <branch>" and of "Across your N branches" (network/head office view),
   in place of the separate "Registers taken today" / "Attendance today" / "Absent students" / "On leave" boxes:
   **Total students** · **Present** · **Absent** · **On leave** · **Not marked yet** · **Registers taken X/Y** · **Attendance %**.
2. Total students = active students in the sections that have school today (sum of section strength, the same sections
   counted in "Registers X/Y"). Present = present + late. Absent and On leave from the saved registers.
3. Not marked yet = Total − (Present + Absent + On leave) = students in the registers not taken yet, with "N registers
   not taken". So Present + Absent + On leave is less than Total until every register is saved; a note under the card says so.
4. Attendance % stays as today: Present ÷ marked students only (e.g. "105 of 120 marked"), so it does not drop just
   because a register is late.
5. One bar under the figures: green present, red absent, blue leave, amber not marked yet. Each figure links to the
   Take registers / Absentees pages as now.
6. Network table (per branch): add "Present" and "Absent" columns next to "Attendance today". English + Urdu labels.
7. (Lead, 22 Dec, second voice note) "Classes today" is very long while the space beside it is empty, so everything
   below is pushed far down. Proposal: move "Classes today" to the END of the dashboard (after Admissions and Student
   records) and make it compact: small tiles in a grid (class, "28/30 present · 2 absent · 93%" or "Not taken" in amber),
   inside a box about 300 px high that scrolls on its own; order buttons "Not taken first" (default) / "Lowest % first" /
   "By class"; link "Open full register list" to Take registers. The 14-day attendance chart then takes the full width.
   Mockups: tasems/round92-design/3-dashboard-before.png and 4-dashboard-after.png (24 demo classes).
- Lead "kr do" (22 Dec 2026, after the before/after dashboard mockup); % stays on marked students only.
- Built: templates/dashboards/_students_today.html (branch "Today at" and network "Across your branches"),
  metrics.not_marked_today / students_today (not marked = active students in sections in school today with no saved
  register; Total = marked + not marked, so the figures always add up); network table Present / Absent columns;
  templates/dashboards/_classes_today.html as the last panel (tiles, 19rem box with its own scroll, order buttons in
  tasems.js; tiles open Take registers); 14-day chart full width. Urdu strings added. Tests: tests/test_round92.py.
  No database change, no new APK. CHANGELOG entry to be written with the next installer.

## Round 94 — Staff → Staff attendance (the day page): colours, smaller and smarter filters, "Get attendance now" at the top (lead, 22 Dec 2026, voice note) — BUILT (lead "kr do", 22 Dec 2026; ships with the next installer)
Lead's voice note was garbled; this is Claude's reading, to be confirmed with the mockup. Points marked (guess) are
not certain. Mockups (demo data): project files tasems/round94-design/ (1-before.png, 2-after.png, before-after).
1. Rows easier to read, with colour: status badges in their own colour (Present green, Late amber, Absent red,
   On leave blue, Nothing recorded grey); a coloured bar at the start of each row; Absent / Nothing recorded rows
   lightly tinted; "Early left" and "No Out punch" as small outlined tags next to the status.
2. Smarter filters (R38-1 rechecked): the five figure boxes become clickable status buttons (All staff · Present ·
   Late · Absent · On leave · Not marked) that filter the table, replacing the "Status of the day" drop-down; the
   other filters (search, Designation, Staff type, Campus when more than one) in one slim row, apply at once (no
   Show button), "Clear" when any is chosen. Counts: "Present" shown on its own (today's "In" box counts present +
   late together, which is confusing).
3. "Get attendance now" moved up to the right of the date bar, bigger, with "Last read from the machine: <time>".
4. New "Hours" column (Out − In, e.g. 6h 10m; "—" when a punch is missing). (guess: the end of the voice note may
   have been about "work hours")
5. "Work out again" (guess: the end of the voice note may have meant this button): remove it from the date bar;
   "Get attendance now" works the day out again after reading. People without machine rights keep a small
   "Work out again" link. Corrections stay as they are.
6. "Correct" as a small button in the last column (same form as now). Excel / PDF / Print unchanged and still follow
   the filters (R38-2). Same changes on the "Entered by hand" table (colours, Hours).
Built as above, with these details: the status buttons count the staff left by the other filters (so each says how
many it will show); Half day / Holiday / Off day buttons appear only when someone has that status; the Monthly sheet
uses the same slim filter row; "Last read from the machine" shows once a machine has been read; staff without the
machine right (or with no machine) keep a small "Work out again" button. Styles in static/css/staff-day.css.
Urdu for the new labels. Tests: tests/test_round94.py. No installer asked for yet.

## Round 93 — Hiring made simpler: CV Bank, CV pop-up, Can teach / Level, Vacancies, Add / Import (lead, 22 Dec 2026, voice notes while using v74) — BUILT (R93-1 "bana dein", R93-2 "kr do", R93-3..11 lead "kr do" 22 Dec 2026; ships with the next installer)
Lead (voice notes): the hiring procedure (Hiring home → Vacancies → CV bank → choose a CV) is still complicated; in CV
bank Excel and Print are at the top and "Download" on another line; opening a CV shows three scroll bars (the page
behind, and two in the pop-up) and "Add Can teach / Level" makes it longer; Can teach / Level, the saved state and the
CV column should look better; soft transitions when changing tabs; pick CVs by the subject they can teach; add
"Pre-school" and "Helping teacher"; Add a CV and Import CVs in one tab; Vacancies look and flow; a Relevant CV with the
subject should show in a new vacancy of that subject, with its earlier interview; where does an online CV arrive.
A hand cursor to drag the CV was discussed and left out (lead: fine without it).
- R93-1 (lead "bana dein") BUILT: on the hiring screens (CV bank, CV pop-up, CV page, Check new CVs, application,
  interviews, vacancy board) a Pakistani mobile number opens a WhatsApp chat with that person (03xx → wa.me/923xx, new
  tab); other numbers stay a phone link. Uses the existing includes_whatsapp.html / wa_link.
- R93-2 (lead "kr do") BUILT: an online CV arrives in CV bank "New (not checked)" and Hiring home "New CVs not checked
  yet" (already so for a new person). Now also when the same person (same mobile / CNIC) sends a new online CV: the CV
  goes back to Not checked yet, and the earlier mark is kept in the Reason ("Earlier: Keep for later. …").
Proposal (mockups in project files tasems/round93-design/, demo data):
- R93-3. Soft transitions: pages fade in (about 0.15 s, browser view transition), the tab underline slides, the CV
  pop-up fades and grows in; switched off when Windows "reduce motion" is on.
- R93-4. Hiring tabs from 8 to 5 + More: Hiring Home · CV Bank · Vacancies · Interviews · Add / Import CVs · More ▾
  (Hiring Report, Bin, Online form, Posts). Same items in the side menu.
- R93-5. One tab "Add / Import CVs": import (upload the file from Claude) at the top, "How to get the file from
  Claude" folded, the Add a CV form below it. Old addresses keep working.
- R93-6. CV bank: one search row = search box + **Can teach** + **Level** (no need to open More filters) + Search;
  "Can teach · Level" column can be sorted; "Check new CVs one by one" with the count; Excel · Print · CVs (ZIP) as one
  group on the right of the same line; the Shortlist box shows only after CVs are ticked (a bar at the bottom).
- R93-7. Two new Can teach choices: **Pre-school** and **Helping teacher** (not in the list today; Early Years stays a Level).
- R93-8. CV pop-up: the page behind does not scroll; inside, only the CV side scrolls; the right side fits a laptop
  screen: short details (WhatsApp mobile), Can teach / Level as small coloured chips with "Change"; changing = tap chips
  (ticked = filled), Save / Cancel; after Save a green line "Saved. This CV is now in Matching CVs of: …"; Relevant /
  Keep for later / Not relevant and Reason fixed at the bottom. The DEMO strip is not repeated inside the pop-up.
- R93-9. CV column: a "CV" button with a file icon (same in Matching CVs).
- R93-10. Vacancies: a card for each open vacancy with Matching CVs · Shortlisted · Interview / demo · Selected counts
  and Open ›; "Open a vacancy" as a button; closed and filled vacancies folded below.
- R93-11. A vacancy: steps strip (Matching → Shortlisted → Called → Interview / demo → Selected). Matching CVs: Relevant
  first, then Not checked / Keep for later. Today a CV that has the subject but no Level is left out when the vacancy
  names a level: it will show with a "Level not filled" tag. New column "Earlier interview": an interview or demo of
  this person for another vacancy (date, vacancy, marks, decision, link to the sheet). Not relevant and hired CVs stay out.

Built (22 Dec 2026): R93-3..11 as proposed. Section tabs: an item can sit under "More ▾" (context processor flag
`more`; filter `more_tabs`); /hiring/import/ without a file to check opens Add / Import CVs (the check-the-file
result page stays at /hiring/import/). CV bank: sort key `teach`; Shortlist bar = fixed bar shown by JS while boxes
are ticked. New subjects pre_school, helping_teacher (migration hiring 0009, choices only). services.matching():
Relevant first; with a vacancy level, CVs with the subject but no level are included; services.earlier_interviews().
Pop-up: html.peek-open locks the page behind; inside, only the CV side scrolls (head / body / foot layout).
Transitions: CSS view transitions (page change ~0.16 s), pop-up fade, off with reduce-motion. Urdu added for the new
words. Tests: tests/test_round93.py. Screens: project files tasems/round93-built/.

## Round 95 — Students and Staff lists: show how many match the filters, just below the filter box (lead, 23 Dec 2026, voice note + screenshot) — BUILT (lead "thk ha kr do sb", 23 Dec 2026)
Lead's screenshot: Students with Class Pre-Nine and Section Tulip chosen, but the heading still says
"1219 students found" (all active students of the branch).
1. Students list: the number of students that match the chosen filters (search, Class, Section, Campus, Status) is
   shown just below the filter box (next to the filter chips), e.g. "17 students found", and changes every time a
   filter is changed or removed. With no filter it shows the branch total, as now.
2. Staff list: the same, "N staff found" just below the filter box (search, Staff type, Status).
Cause found in the code: templates/people/student_list.html puts "{{ n }} students found" (page.paginator.count) in
the page header, outside <div id="live-results">. The view (apps/people/views.py student_list) does count only the
filtered students, but filters apply without reloading the page: static/js/tasems.js (data-live-search) fetches the
list and swaps in only #live-results, so the header keeps the number from when the page first opened. Fix: move the
count inside #live-results (first line, under the chips) so it is swapped with the rows; same text for Urdu.
Staff (templates/hr/index.html) already counts inside #live-results ("{{ n }} people", employees|length), so it does
follow the filters; change it to "N staff found" in the same style and place as Students. Add a test that the
filtered count appears in the live-search part of both pages.

## Round 96 — School fee module made simpler: Vouchers / Family vouchers columns, Edit from the list (fine can be removed, monthly fee locked), whole fee process reviewed (lead, 23 Dec 2026, voice note) — BUILT (lead "thk ha kr do sb", 23 Dec 2026)
Lead's words (voice note, summarised): the barcode / Voucher ID receive step is done. Go through the whole fee
process once and see how it can be minimal and simple. In Vouchers and Family vouchers, after the Voucher ID show
separate columns: Computer code, Student name, Father name, Class, then Month, Due date, Payable, then Print and
Receive. Add an Edit option in the same list: Edit can take off a late fine and change the other fees (Annual fee and
anything else), but the monthly fee can never be changed there.

R96-1. Finance → Vouchers list, columns in this order:
  Voucher ID · Computer code · Student name · Father name · Class · Month · Due date · Payable (Rs) · Print · Receive · Edit
  (today: Voucher · Student (code chip + name in one column) · Class · Months · Due · Payable · Status · "Print · Receive").
  Status (Paid / Not paid) is kept as a small badge after Payable (proposal; the lead did not mention it), so a paid
  row shows "Paid" in place of Receive and Edit. The Excel download already has these columns (views.vouchers).
R96-2. Finance → Family vouchers list: the same columns for each child. One family = the family Voucher ID on the
  first line, then one line per child (Computer code, Student name, Father name, Class, Month, Due date, child's
  Payable), and a family total line; Print and Receive are for the whole family voucher, Edit is per child (it edits
  that child's own voucher). Today: Voucher ID · Father (name, CNIC, phone) · Children (all in one cell) · Payable · Status.
R96-3. Edit from the list (a pop-up on the same page, or the voucher's page; it uses the same rules as the edit box
  that already sits on the Receive page, services.edit_voucher):
  - Monthly fee (Tuition, every-month heads): shown with a lock, cannot be changed or removed. Monthly fee changes
    stay where they are today (agreed fee / special discount with approval).
  - Late fine: a "Remove fine" button, with a short reason (required). NEW: today the late fine is locked
    ("The monthly fee and the late fine cannot be changed", LOCKED_KINDS = MONTHLY + FINE).
    Two cases in the code: (a) the fine is already added (a Charge with source "fine") → it is cancelled with the
    reason, as cancel_charge does; (b) the voucher is past due but the fine is not added yet (it is added only when
    the payment is saved, apply_late_fines) → the voucher is marked "fine taken off" so the fine is never added for it
    (e.g. voucher.late_fine set to 0 with the old amount and reason in the audit log). Both show in the audit log.
  - Every other fee (Annual, Admission, Registration, Summer vacation, AC, Generator, Other …): change the amount, or
    0 to take it off; "Add a fee" stays.
  - The Voucher ID stays the same; Payable is worked out again; the change is in the audit log (who, when, from → to).
  - Only an unpaid voucher, and only the student's newest voucher (rule already in edit_voucher), can be edited.
  - Who: the people who can receive fees today (fees.add_payment) can edit other fees; removing a fine maybe only
    Principal / Accountant (question for the lead).
  - Family voucher: when a child's voucher is edited, the family voucher amount must follow (today a family voucher is
    "changed" only when the set of children's vouchers changes, family.make, not when an amount changes).

R96-4. Whole fee process today (from the code) and how it can be simpler — PROPOSALS, for the lead to pick:
  Today: Setup fee heads + rates → Generate vouchers (month, classes, fees ticked, due date, preview, confirm) →
  Vouchers list → Print PDF → Family vouchers (a separate "Make" button) → Receive (4 ways: Find box on Fees page →
  Receive page; Barcode page; Family receive; Payments from a file for JazzCash) → Defaulters → Daily collection;
  plus Special discounts (approval), Royalty, Voucher list for JazzCash (Excel). The Fees page shows the same links 3
  times (sidebar, tabs and 10 tiles; UI/UX review issue 3).
  a. Fees page = one scan / search box at the top + 3 main buttons: Vouchers, Receive (Barcode), Defaulters. The rest
     (Daily collection, Special discounts, JazzCash file out / in, Royalty, Generate) under "More"; no repeated tiles.
  b. Family vouchers made automatically with the monthly vouchers (and made again when a child's voucher is edited or
     cancelled), so there is no separate "Make family vouchers" step; Print asks "children's own vouchers or family
     vouchers".
  c. Vouchers list: a line on top "32 vouchers · 11 paid · 21 not paid · Rs 90,300 not received", Paid / Not paid
     chips, filters apply without the Show button, Receive as a real button (UI/UX review issue 4). On a phone each
     row is a small card (Voucher ID, name, class, payable, Receive).
  d. One way to receive: the scan box (Fees page and Barcode page) opens the same short screen: student, months,
     Payable today (fine shown separately with "Remove fine"), Edit, one "Save full payment" button, then back to the
     scan box for the next voucher.
  e. Where the postponed data imports fit (not built, waiting the files):
     - Old unpaid balances (arrears) from the old software: one-time import before the first TASEMS vouchers, Excel
       with Computer code + amount (+ month), saved as an "Arrears / previous balance" fee on each student, so the
       first voucher shows it as Arrears. Place: Fees → More → "Import old balances".
     - Bank Alfalah and JazzCash paid files: the existing "Payments from a file" page (exchange.py, matches by
       Voucher ID; JazzCash already) gets a choice of bank; Bank Alfalah's file layout needs a sample file from the
       lead. Bank Alfalah API (as in the old software) needs Bank Alfalah's interface document.
R96-5. Vouchers tab: a search box (lead, 23 Dec, second voice note): find a voucher by the student's Computer code,
  Student name or Father name (and Voucher ID), together with the month and other filters; results change as you type
  (like Students). Today the Vouchers page has only Month, Class and Status (views._filtered_vouchers), no search.
R96-6. Vouchers tab: Class and Section as two filters (Class first, then its Sections). Today one "Class" list shows
  every section (e.g. "Pre-Nine Tulip"), so there is no way to pick a whole class or to choose the section separately.
  Same filters on Family vouchers (today only Month).
  The lead's message stopped at "month": a point about the Month filter may still come.
R96-7. Printed voucher (single and family), top left under "THE ARQAM SCHOOLS" (lead, 23 Dec, third voice note):
  do not write the school name again in the address line. Show only the address, e.g. "Sanora Colony, Samanabad,
  Faisalabad, Pakistan", then on the next line the phone numbers printed there today (the branch's contact numbers).
  Code: voucher_document.html and family_voucher_document.html print {{ branch.address }}; the branch address saved in
  Setup starts with "The Arqam Schools …", so the print will drop a leading "The Arqam Schools," / "The Arqam School,"
  from the address (or the branch address in Setup is corrected; both, to be safe). The closing line on the back
  ("The Arqam Schools, <address>") stays as it is unless the lead says otherwise.
R96-8. Printed voucher: take out the "Received by" box under the bank account (School copy and Student copy). The Bank
  copy keeps "Bank stamp & signature" (proposal; the lead spoke only of "Received by").
R96-9. Family voucher (printed, and the Family vouchers list on screen) (lead, 23 Dec, fourth voice note):
  - No CNIC. Today the print shows "CNIC: 33100-…" under Father, and the list shows the CNIC under the father's name.
    (CNIC is still used inside the system to find brothers and sisters; it is only not shown.)
  - Show: Father name, Mobile number, Children (each child's line as now).
  - Month names: every month the amount is for, by name. If a child owes November and December too, the line shows
    "October, November, December 2026" (or "Oct, Nov, Dec 2026"), not only the voucher's own month. Today the Months
    column prints only the voucher's first–last month (first_month – last_month), so unpaid earlier months are in the
    amount without their names. The months will come from the child's unpaid charges, as the child's own voucher
    already does (reports.voucher_table / owed_by_month). The child's own voucher already prints one row per unpaid
    month by name (e.g. Oct_2026, Nov_2026, Dec_2026; past the row limit the oldest months share one row "Aug_2026 –
    Sep_2026"), so it needs no change for this.
R96-10. Voucher back side removed: student voucher and family voucher print on ONE A4 page only (lead, 23 Dec, fifth
  voice note). Today (voucher_document.html) every student voucher gets a second page, "Fee Payment Options": the
  payment ways (Setup → Payment channels, English + Urdu steps, bank name / title / account number), "special
  instructions for online fee payment" (Urdu + English), the Urdu closing line, and "The Arqam Schools, <address>" with
  the receipt WhatsApp and phone numbers. It is printed when Setup → Fee settings → "Print the back side" is ticked
  (BranchFeeSettings.print_back_side, default on): the lead can untick it today without a new version. In the code,
  the family voucher (family_voucher_document.html) has no back page. Build: default "Print the back side" off for
  every branch (data migration), so nothing prints on the back; the setting stays in Setup in case it is wanted later
  (proposal). If a back page still comes with family vouchers, ask the lead for a picture of it.
R96-11. "Computer code", never "Admission number" (lead, 23 Dec, sixth voice note). Found with a search of the code:
  - Student voucher print: "Adm. No.:" (templates/fees/voucher_document.html) → "Computer code:".
  - Family voucher print: column "Adm. No." (templates/fees/family_voucher_document.html) → "Computer code".
  - Voucher list for JazzCash (Excel): column "Admission No" (apps/fees/exchange.py EXPORT_COLUMNS) → "Computer code".
    EXCEPTION until confirmed: this file goes to JazzCash, and its headings may be the layout JazzCash expects (the
    code has no JazzCash format document). Keep "Admission No" in this file unless the lead / JazzCash confirms the
    heading can change. Reading JazzCash's paid file back is by Voucher ID, so it is not affected either way.
  - Events → ticket report print: column "Adm. no." (templates/events/report.html) → "Computer code" (not a fee page,
    same fix).
  The Excel import of students keeps accepting old sheets with "Admission No" (apps/people/importer.py); not changed.
R96-12. WhatsApp button on every row of Vouchers and Family vouchers (lead, 23 Dec, seventh voice note): sends that
  voucher to the parent's primary contact number (the guardian marked "primary contact"; for a family voucher the
  phone already worked out in family.families()). No number / not a mobile → the button is greyed with "No mobile".
  How the voucher itself reaches the parent (a wa.me link can carry text, not a file):
  - The voucher as a PICTURE (JPG of the one page, made from the same PDF), shared the same way as R90's attendance
    picture (templates/staffapp/_share_buttons.html, data-app-share):
    * Phone (browser, or the staff app 1.2 bridge): the phone's share menu opens with the picture; pick WhatsApp; the
      chat to choose is the parent's (the phone share menu cannot pre-select a number).
    * Computer: the picture is copied and saved in Downloads, and WhatsApp Web opens straight on the parent's chat
      (https://web.whatsapp.com/send?phone=92…, with a short text); press Ctrl+V and Send.
  - Short text with it (English, proposal): "Assalamualaikum. Fee voucher of <name> (<class>), <months>: Voucher ID
    <number>, payable Rs <amount> by <due date>. The Arqam Schools." Family: father's name, children, total.
  - Fully automatic sending to the number (no clicks) needs the WhatsApp Business API (paid, Meta approval); not in
    this round.
  - Lead (23 Dec): picture only, never PDF; JPG or PNG left to us → JPG, sharp enough (about 200 dpi, high quality)
    that the barcode, Voucher ID and small text stay readable after WhatsApp compresses it. On a computer the
    clipboard copy is PNG (browsers copy pictures as PNG); the saved file is JPG.
R96-13. Lead's video of the OLD fee software (23 Dec, 3 min 34 s, sent without words; looked at frame by frame, the
  spoken Urdu was not transcribed). What it shows, and how TASEMS compares:
  Old software:
  - Student list: each row has View, Fee info, Advance fee, Voucher history.
  - Fee info → "Student monthly fee record" pop-up: one row per month with every fee (Admission, Re-admission, Reg.,
    Monthly, Annual, S.V., Generator, Others, Fine, Total) and Paid status ("Paid (voucher no. / Askari)", "Not paid");
    unpaid months have Edit · Voucher · Paid buttons.
  - Edit → "Update Student Fee": Admission, Re-admission, Registration, Examination, S.V. work, Generator, Others, Fine.
    NO monthly fee. In the video the Fine is set by hand (0 → 200) and Update.
  - Voucher → a date, then the voucher prints: School copy and Bank copy on one page; one row per unpaid month (e.g.
    Dec 2026 and Jan 2027), Surcharge and "Payable after due date"; a JazzCash line between copies.
  - Paid → "Enter Fee Voucher Information": paid date, Voucher ID, tick "Print receipt on thermal printer".
  - Advance fee → "Advance student fee record": choose a future month, enter the fees, Add.
  - Voucher history: per voucher Voucher number, due date, paid date, Paid status WITH how it was paid (Jazz payment /
    Askari bank / Cashier), amount; buttons Months, Reprint voucher, Online voucher payment, Thermal receipt.
  TASEMS already has: on the CHILD's printed voucher, one row per unpaid month with each fee (+ "Advance paid" line);
  the FAMILY voucher does not (one line per child with the voucher's own month only, see R96-9). Edit of other fees
  with the monthly fee locked, only on the Receive page, and the fine is locked too today (see R96-3); receive by Voucher ID / barcode with paid date and method; advance
  vouchers for future months (Make a voucher: first and last month); the student's fee page (Not paid yet, Vouchers,
  Payments with method, All charges); reprint any voucher.
  Missing in TASEMS, worth taking (proposal):
  a. Students list: a "Fee" button on each row that opens the student's month-by-month fee record as a pop-up
     (month rows × fees, Total, Paid / Not paid with the voucher and how paid), with Edit · Voucher · Receive on unpaid
     months. Today this is only on Fees → a student's page, as separate tables.
  b. Paid status shows HOW it was paid: "Paid · JazzCash / Askari Bank / Cash" in Vouchers and the student's record.
  c. Thermal printer receipt (small 80 mm slip) as a tick on Receive / Barcode, remembered per computer.
  d. Fine can also be ADDED by hand in Edit (the old software lets the Fine box be typed). Question for the lead:
     only remove the fine (as he said in R96-3), or also add / change it?
  e. "Online voucher payment" (pay by JazzCash / card from the screen) needs a JazzCash merchant account and API;
     not in this round.
R96-14. Defaulters (lead, 23 Dec): separate columns Computer code · Student name · Father name · Class · Parent mobile ·
  Months unpaid (count kept, lead likes it; month names added, e.g. "2 (Nov, Dec)") · Owed; search box and Section
  filter as in Vouchers; WhatsApp button sends the current voucher picture as a reminder (proposal). Today: Student
  (name + code in one cell) · Class · Parent mobile · Months unpaid · Since · Owed (the Excel already has the columns).
R96-15. Daily collection and Discounts (lead named them, nothing specific): keep as they are; add Computer code and
  Class columns to Daily collection; Discounts move under "More" (used rarely).

R96-16. DESIGN (lead, 23 Dec: "old system ki video dekhein, sab ko ek flow banayein, achha sa design bana ke dikhayein,
  phir implement karte hain"; not a copy of the old software, an improved flow with the fewest clicks). Mockups made on
  the real TASEMS pages with demo data: project files tasems/round96-design/ (0-flow, 1-receive, 2-vouchers, 3-edit,
  4-fee-record, 5-family, 6-defaulters, 7 and 8 = voucher prints before/after; before-*.png = today).
  - Fee tabs: Receive · Vouchers · Family vouchers · Defaulters · Daily collection · More ▾ (Generate vouchers,
    Discounts, Payments from a file, JazzCash list, Import old balances, Royalty). "Fees" + "Barcode" become one
    "Receive" page; the 10 tiles go.
  - Receive: scan → the voucher card shows on the same page (code, name, father, class, months, To pay today, Remove
    fine, Edit) → How paid (Cash / Askari Bank / Bank Alfalah / JazzCash), date, thermal receipt tick → Enter saves →
    box empty for the next scan. Today's totals under it.
  - Vouchers: R96-1/5/6 (Class column shows "Play Group – Tulip"; Section is a filter), chips All / Not paid / Paid with
    counts, summary line, icons Print · WhatsApp · Edit + Receive button; paid rows show "Paid · Cash" + date.
  - Edit pop-up: R96-3. Recommendation shown: only Principal and Accountant remove a fine; a fine is never typed by
    hand (only added by the system and removed with a reason).
  - Fee record pop-up (from the old "Student monthly fee record"): month rows × every fee, Total, status with how paid,
    Edit · Print · WhatsApp · Receive on unpaid months, "Make voucher" for a future month (= old Advance fee), receipt
    icon on paid months. Opens from a "Fee" button on Students rows and from names in Vouchers / Defaulters.
  - Family vouchers: R96-2/9, made by themselves with the monthly vouchers.
  - Prints: R96-7/8/10/11 (one A4, no Received by, Computer code; family without CNIC, with month names).
R96-17. Voucher print header (lead, 23 Dec, on the design; single and family voucher):
  - Address under THE ARQAM SCHOOLS: "Sanora Colony, Samanabad, Faisalabad" (no "Pakistan"), one line, a small space
    before it, about as wide as the name; phone numbers on ONE line below it, same width (even, symmetrical).
  - Bank box on the right: one box, no dividing line and no empty lower part; bank details centred in it. The
    "Bank stamp & signature" space on the Bank copy goes too (the bank stamps in the free space below).
  - "Computer code:" stays on one line (wider label column).
  Mockups updated: tasems/round96-design/7-voucher-print-before-after.png and 8-family-voucher-print-before-after.png.
Waiting: more points from the lead, his choice among R96-4 a–e, who may remove a fine, then "kar do".

### Round 95 + 96 — what was built (23 Dec 2026, after the lead's "thk ha kr do sb")
- R95: Students and Staff show "N students found" / "N staff found" just under the filter box, inside the live results, so
  the number follows every search and filter.
- Receive (fees home = old Fees + Barcode): scan or type the Voucher ID, the voucher card shows on the same page (months,
  fine, to pay today), Remove fine, Edit, Print; Received / Date / How paid (Cash or each bank as one button); Enter saves;
  "Print receipt on the thermal printer" (80 mm slip, remembered on that computer). Computer code or name still finds the
  student. Old /fees/barcode/ opens Receive. Tiles removed; Generate vouchers, Discounts and Payments from a file are under
  "More" in the tabs (still in the side menu).
- Vouchers list: Voucher ID, Computer code, Student name, Father name, Class, Month, Due date, Payable; Print, WhatsApp,
  Edit (newest voucher only), Receive; paid rows show "Paid · Cash/bank · date". Search, Month, Class, Section, chips
  All / Not paid / Paid, all filter as you type.
- Edit voucher (pop-up): monthly fee locked; other fees changed (0 removes) or added; the late fine is never typed.
- Remove fine: permission fees.remove_fine (migration fees 0015) for Accountant and Principal (and branch owner / admin
  roles that have every fee right). Reason required; kept in the audit log. A fine not yet added is recorded as added and
  cancelled, so it is never added for that voucher. The Principal still has no other fee pages (23 Oct 2026 rule): the
  Principal removes a fine from Defaulters.
- Fee record (pop-up from student name in Vouchers / Family / Defaulters and the new "Fee" button in Students): one row
  per month, only the fees ever billed, total, status with how and when paid; brothers/sisters linked.
- Family vouchers: made by themselves after Generate vouchers, Make voucher, Edit and Cancel; one line per child under the
  family Voucher ID; father name + mobile, no CNIC; months by name; Print / WhatsApp / Receive per family, Edit per child.
- WhatsApp: the voucher (and family voucher) goes as a JPG picture (STUDENT COPY only). Phone: share menu with the
  picture. Computer: the picture is copied and saved, WhatsApp Web opens on the parent's chat with a short text; press
  Ctrl+V, Send. Not tested on a real phone or real WhatsApp.
- Defaulters: Computer code, Student name, Father name, Class, Parent mobile, Months unpaid "1 (Dec 2026)", Owed,
  WhatsApp, Receive, Remove fine; search box. Daily collection: Computer code and Class columns.
- Prints: address under the name without the school name and without "Pakistan"; address and phones each on one line;
  one bank box without "Received by" and without the dividing line; "Computer code"; no back side (one A4; migration sets
  print_back_side off for every branch); family voucher without CNIC and with all unpaid months by name.
- Kept: JazzCash Excel heading "Admission No" (until the lead confirms). Not built: old balances import, Bank Alfalah file
  (needs a sample file).
- Tests: tests/test_round96.py (12); fee, family, menu, students, staff and other related tests pass.


## Round 97 — Staff app: Class tests and Notes taken off the Today tab (lead, 23 Dec 2026, voice note) — BUILT
R97-1. Staff app → Today no longer shows the "Class tests" and "Notes" strip (added to Today in v66 / R81 when the
  lead could not find them). They stay on the Classes tab, which every staff member who has the Today tab also has
  (same bottom tab bar, no role check), with the same two links plus "Add note" / "New test" on each class.
  Nothing else on Today changes. Test: tests/test_round80_81.py (Today has no strip, Classes still has it).

### Round 96 fixes after installer v76 (lead, 23 Dec 2026, screenshots of voucher 1001546)
- R96-18. Remove fine did not change "Payable by Due Date" when the fine was from an earlier month (billed on the newer
  voucher): the table showed 8,000 but the box 8,200 / 8,400. Now a removed fine comes off the Payable of the voucher
  that billed it and of every later voucher, and the voucher the fine was for no longer shows the surcharge. Family
  vouchers are made again. Migration fees 0016 puts right the fines already removed with v76.
- R96-19. Voucher header: the plain mobile number (not on WhatsApp) is left off; only the phones and the WhatsApp number
  show, on one line, never under the barcode. The number stays in Setup → Branch details.
- R96-20. WhatsApp button on a computer: the parent's chat opens in WhatsApp Desktop (whatsapp://); the picture is only
  copied (Ctrl+V, Send); it is saved in Downloads only if the browser will not copy (e.g. TASEMS opened on a plain
  http:// address other than localhost). WhatsApp Web opens only if the desktop app does not answer. Attendance share
  on a computer also copies without saving. A website cannot attach or send the picture by itself.
- R96-21 (lead, 23 Dec 2026). Remove fine asks no reason: one press of "Remove fine" (Receive, Edit pop-up,
  Defaulters). The audit log still keeps who removed it, when and how much.
- R96-22 (lead, 23 Dec 2026). Receive lists every unpaid month on its own line with its amount (fines in their month);
  the cashier ticks how many to take now, always the oldest first (ticking January ticks November and December;
  the server refuses a skip). Received = the ticked months' total. The months left stay owed (voucher stays Not paid,
  Defaulters, Fee record). A late fine is still added when the payment comes after the due date, even for part of the
  months (as before). Bank / JazzCash files still pay the whole amount. Months not billed yet (advance) are not listed.
- R96-23 (lead, 23 Dec 2026). The month calendar (Generate vouchers, Vouchers and every month box) now goes to 2027 and
  later: pressing ‹ › closed the calendar before (the pressed button was redrawn and counted as a click outside).
- R96-24 (lead, 23 Dec 2026). The "Royalty ›" link is taken off the Receive page. Royalty itself is kept: head office
  opens it from the Home page figure "Royalty due this month" (or /fees/royalty/).

## Round 98 — Fees: annual increment asked when January vouchers are generated (lead, 23 Dec 2026, voice note) — BUILT (23 Dec 2026, all points agreed by the lead)
- R98-1. Generate vouchers for **January** first asks: "Raise the monthly fee by Rs ___ for every class" or "No increment
  this year". Asked once a year per branch; generating January again (or class by class) does not ask again.
- R98-2. Preview before anything is saved: students who get it, monthly total now and from January, fee now / new per class.
- R98-3. Who gets it (lead's decision): everyone whose fee is not 0, including new admissions, students with a discount
  and with an agreed fee. Students whose fee is 0 (free) stay at 0.
- R98-4. Done as new class fee amounts in Setup from 1 January (the old amounts stay for earlier months), so November and
  December arrears stay at the old fee and new admissions pay the new fee. Agreed fees are raised by the same amount.
- R98-5. Undo (Fees → Annual increment) until the first January payment is received.
- Sibling fee goes up by the same amount automatically, no separate question (lead, 23 Dec 2026).
- Unpaid January (or later) monthly fees already billed are priced again with the new fee; a month already paid,
  even in part, stays as it is and the increment starts from the next month (lead, 23 Dec 2026).
- Built: apps/fees/increment.py, views_r98.py, model AnnualIncrement (migration fees 0017), Fees → Annual increment
  page with Undo, step on Generate vouchers. Percentage discounts are taken from the new fee. Tests tests/test_round98.py.
- Mockup: project files tasems/round98-design/annual-increment-mockup.png.
- R96-25 (lead, 23 Dec 2026, after v77). WhatsApp on a computer sends the picture only: no text in the chat box; the
  copy starts inside the click (picture handed over as a promise) so the browser cannot refuse it for taking long;
  a big green note "Voucher picture copied. Press Ctrl+V, then Enter" (English + Urdu) shows before WhatsApp opens
  and stays until closed; a failed copy shows a red note and the picture is saved in Downloads. Phone text names every
  unpaid month and, after the due date, says "payable now Rs ..." with the late fine.
- R96-26 (lead, 23 Dec 2026). Vouchers has no month picker: it lists each student's latest voucher (newest month
  generated; a student without one there shows with their own latest; students who left only while unpaid). The
  Month column names every month still owed on it. Counts, search, Class, Section, Print, Excel and the JazzCash list
  (all unpaid vouchers) follow this list; ?month= in the address still lists one month. Generate goes back to this
  list. Family vouchers opens on the newest month generated, without a picker.
- R96-27 (lead, 23 Dec 2026, voice note + video). Family vouchers: father's CNIC on the list (under name and mobile)
  and on the printed family voucher. A family voucher that changes keeps its Voucher ID (brought up to date in place);
  an old number made before v78 scans to the current one.
- R96-28 (lead, 23 Dec 2026). Edit pop-up: a block per unpaid month like the voucher table (fees, that month's late
  fine with its own Remove fine, month total; fines already removed shown struck), then the total. Remove fine only
  marks that month's fine (Undo puts it back); Save changes saves everything. The pop-up stays open after saving and
  the list behind refreshes only its rows when it is closed (search, filters and place kept); closing with unsaved
  changes asks first. Bug fixed: one Remove fine took off every fine. Receive and Defaulters keep one button for all
  the student's fines, now labelled "Remove all fines (Rs ...)". Pop-ups now load the site script (it was missing).
- R98-6 (lead, 23 Dec 2026). January made before the increment was asked (live already has January 2027): Vouchers
  shows "January ... vouchers are made, but the annual increment is not decided yet", and Fees → Annual increment
  decides it with the same preview; unpaid January vouchers then get the new fee.

## Round 99 — Fees: one Receive screen with the voucher table; whole fee flow reviewed (lead, 23 Dec 2026, voice note) — BUILT (lead approved the design 23 Dec 2026; installer v79)
- R99-1. Receive shows the voucher's own table: a row per unpaid month (Monthly fee locked, Other fees, Late fine,
  Month total), a Take tick per month (oldest first), × on each fine (Undo), + Add a fee / change other fees, totals
  live. One "Save payment (Enter)" saves fine removals, fee changes and the payment together (one transaction) or not
  at all. Without the right to remove fines: a lock instead of ×.
- R99-2. Find by scan, computer code, name, father's name or mobile; a dropdown shows who owes what. A brother or
  sister owing too is named with "Take the family together"; a family voucher scan opens the same table, a block per
  child, one Save.
- R99-3. The same table (one template) in Edit, Fee record (read-only, paid months too) and family. Drop the separate
  "Remove all fines" buttons on Receive / Defaulters (the × in the table replaces them); Defaulters' Receive opens it.
- R99-4. Undo a mistake: "Reverse" right on the receipt slip line in Today's payments.
- Mockups: project files tasems/round99-design/.

## Round 100 — Generate vouchers simpler (lead, 23 Dec 2026, voice note) — BUILT (installer v79)
- R100-1. The month opens on the next one not generated (January made → February); it can be changed.
- R100-2. "Add these fees as well": each fee has an amount box beside it (from Setup when one amount for all classes;
  class-wise Setup amounts are used when left empty; a typed amount goes on every voucher of the run; Setup unchanged).
  The preview shows each fee's total before saving.
- R100-3. Short names on the voucher and tables: SVW, AC, GE, Other.
- R100-4. Annual increment: no page or menu item of its own; a tick with the amount on Generate vouchers (preview,
  once a year, Undo + history on the same page). January already made and the year undecided: the tick raises the unpaid
  January fees too (said plainly), with "Apply only the increment". Applied in v78: shown as done.

## Round 101 — Staff attendance: a holiday added later turns past Absent days into Holiday (lead, 28 Dec 2026, voice note) — BUILT (lead asked to implement 28 Dec 2026; R101-3/4 as proposed)
- Lead: when a date has already passed and a holiday is added for it afterwards in the holiday calendar, staff and
  teachers still show Absent for that date. The day should change to Holiday as soon as the holiday is added.
- Cause (code read, not run): staff days are stored rows (`hr.StaffDay`), worked out by `apps/hr/services.py
  rebuild_days()`, which does treat a holiday date as Holiday. But adding or removing a holiday
  (`apps/academics/views.py holidays()`, Academics → Holiday calendar) only saves `hr.Holiday` rows and never calls
  `rebuild_days()`, so past days keep the Absent written earlier. They change only when something else works that day
  out again (Get attendance now on that day's page, a punch import, a leave approval). Payroll reads the same rows
  (`hr.month_sheet`), so those Absent days are also cut from salary.
- R101-1. After a holiday is added (one day or a range), work out the staff days again for the past dates of the
  range (up to today): the branch's staff, or every branch's staff for a network-wide holiday. Only holidays with
  "Staff off" ticked count (a students-only holiday changes nothing for staff). Someone who punched in that day stays
  Present ("worked on holiday" note), as now.
- R101-2. Removing a holiday works those dates out again too (Holiday back to Present / Absent / Leave from punches).
- R101-3. Days a principal corrected by hand stay as corrected (current rule).
- R101-4. Payroll months already made final are not changed (their payslips keep their numbers); the change shows in
  a month not yet final.
- R101-5. The success message says how many staff days changed, e.g. "... 34 staff attendance days changed to
  Holiday."
- Student attendance not part of this round (lead asked about staff); not checked.
- Built: `apps/hr/services.py holiday_changed()` (works out the past days of the range again, up to today; all branches
  with staff for a network-wide holiday), called from `apps/academics/views.py holidays()` on add (Staff off ticked)
  and on remove. Tests: tests/test_hr.py test_r101_*.

## Round 102 — Fees → Vouchers list: centred columns (lead, 28 Dec 2026, voice note + photo) — BUILT (lead, 28 Dec 2026: "implement karein")
- R102-1. All column headings of the Vouchers table centred.
- R102-2. Values centred in Voucher ID, Computer code, Class, Due date and Payable (Rs). Student name, Father name and
  Month stay as they are (left).
- R102-3. Bank lines on the fee voucher (and the family voucher) as three labelled lines: "Bank Name: <bank>",
  "Account Title: <title>", "Account #: <number>" ("Account #" in place of "A/C #"). The bank, title and number stay as
  saved in Setup (not retyped).
- R102-4. BUG (lead, 28 Dec 2026, student 4453): after Edit (fines removed) the WhatsApp picture on the computer was
  still the old voucher with the fines; Print was right. Cause: the page keeps each voucher picture in memory once the
  mouse has been over the WhatsApp button (fetched early so the tap is quick), and the Edit pop-up refreshes the list
  without reloading the page, so the kept old picture is copied. Same for family vouchers and any change made without
  a page reload (fees added, payments). Fix: forget the kept pictures whenever something is saved in the pop-up / the
  list refreshes, and keep one at most a short time. Workaround until then: press F5 after Edit, then WhatsApp.
- R102-5. Vouchers list: a new column "No. of Month(s)" just before the month column, with how many months are unpaid
  (3, 4 …); the "Month" heading becomes "Month(s)".
- R102-6. Vouchers list: after Receive, a "Fee record" (history) column that opens the student's Fee record in the
  pop-up, the same one Receive opens.
- R102-7. Fee receipt straight to the thermal printer, no print window (lead, 28 Dec 2026). Now: with "Print receipt on
  the thermal printer" ticked, Receive opens the 80 mm slip in the browser and calls the browser's print (Chrome shows
  its print window, office printer chosen). Event tickets already print straight: they send the slip to the branch's
  receipt printer by its network address (Setup → Receipt printer, ESC/POS, port 9100). Fix: the fee receipt goes the
  same way when a receipt printer is set (message if it does not answer, browser print as the fallback), also from
  "Reprint" on the receipt and for the family payment.
- R102-8. Check (lead's screenshot, 28 Dec): 4569 showed Payable 12,600 on the Vouchers list at 11:39; receipt R-3 for
  4,000 shows "Balance now" 8,500 (12,600 − 4,000 = 8,600). In the code the list shows the voucher's saved Payable,
  while "Balance now" is worked out live when the slip is opened (all fees owed minus all payments), so a change in
  between (a fine taken off, a fee changed, the increment) shows only on the slip. To confirm from the student's Fee
  record on the school PC; if nothing changed in between, find the Rs 100.
  CLOSED, not a bug (Edit screenshot, 28 Dec): Nov and Dec fines (200 + 200) taken off and SVW 300 added after 11:39:
  12,600 − 400 + 300 = 12,500; − 4,000 received = 8,500 (Dec 4,000 + Jan 4,200 + SVW 300).
- Built (28 Dec 2026): R102-1/2 `templates/fees/vouchers.html`; R102-3 voucher + family voucher prints; R102-4
  `static/js/tasems.js` (kept pictures forgotten on every pop-up save / list refresh, and after 20 s); R102-5/6
  `apps/fees/views.py` (months_count) + vouchers.html; R102-7 `apps/core/escpos.py fee_receipt()` +
  `apps/fees/views_r96.py _print_on_receipt_printer()` (Receive with "thermal" ticked; browser slip only when no
  receipt printer is set or it does not answer). Reprint and the family payment still use the browser slip.

## Round 103 — Fee record = the whole fee of one student on one page (lead, 28 Dec 2026, voice note) — BUILT
- R103-1. Fee record shows a month table: each unpaid month has a tick; paid months cannot be ticked. Months are taken
  oldest first (money always pays the oldest month), so a later month can't be ticked while an older one is unpaid.
- R103-2. "Add a month (advance fee)" adds the next month(s) not billed yet (priced like Generate); "One month less".
- R103-3. Voucher ID in its own column; paid months show "Paid · Cash · 28 Dec 2026" (with the year).
- R103-4. Edit (pencil) per month opens only that month with every fee (annual, SVW, AC, GE, Other, late fine) in a
  box; the monthly fee is locked; 0 or empty takes a fee off; a fine taken off can be put back (fine box only for the
  Principal / Accountant). Replaces "Add a fee" on Receive, Edit voucher and the family table. Save returns to the page.
- R103-5. "Make voucher" for the ticked months (advance months become a new voucher that carries the earlier unpaid
  months), "Receive" opens Receive with those months ticked, Print + WhatsApp on the page.
- Built: `apps/fees/views_r103.py`, `apps/fees/month_edit.py`, `templates/fees/record.html`, `edit_month.html`;
  tests `tests/test_round103.py` (10).

## Round 104 — Staff app pictures: in a big class not every student comes in the shared picture (lead, 28 Dec 2026, voice note) — BUILT (lead chose A "two columns, one picture", 28 Dec 2026; ships with the next installer)
Lead: the attendance picture and the class test marks picture, shared from the staff app: when the class strength is
high, all students do not come in one picture. Either bring all students into one picture, or send two pictures.
Cause (checked on v80 code with demo data): the picture is only the first page of the narrow phone PDF (R82). Its
height is worked out from the class size assuming each row is one line. On the class test result, long names
("Muhammad Abdul Rehman Siddiqui") take two lines, rows grow, and the last students go onto a second page that is
never put in the picture: with many long names this starts at about 30 students; with a 50-student class the last
2–4 were missing. The attendance picture already keeps names on one line (R90) and fitted up to 80 in the check, but
it uses the same estimate, so a slightly different layout could cut it too.
Proposal (examples, demo data: project files tasems/round104-design/):
- R104-1. Nothing is ever cut: names on one line on the class test picture too (long names in smaller type, as R90),
  and the picture is made from the whole content (all pages joined / page as tall as needed), never only page 1.
- R104-2. Big classes (more than 35 students): two columns side by side in the ONE picture (1–30 left, 31–60
  right), the heading and the totals once. It stays readable after WhatsApp shrinks it, and needs no new staff app.
  Alternatives: (a) two separate pictures sent together — needs staff app 1.3 for everyone, as the app can hand
  WhatsApp only one file today; (b) one long picture — simplest, but WhatsApp shrinks a very long picture and the
  text of a 60-student class gets small.
- Lead (28 Dec 2026, card + "nahi 2 pictures, ek hi picture mein 2 lines"): A, two columns in one picture.
- Built: apps/exams/class_tests.py phone_fit (two columns from 36 students, page 250 mm wide), columns(), phone_jpg()
  (makes the page longer and tries again when rows spill onto a second page, then crops the blank bottom), used by
  the class test and attendance pictures; both templates draw one or two tables side by side (SR runs on), names on
  one line with smaller type for long names (class test too). The A4 PDF keeps one column. Tests:
  tests/test_round104.py. Examples (demo data): project files tasems/round104-built/. No new APK.
- R104-3 (lead, 29 Dec 2026, picture of Seven · Daisy, 26 students, only 23 shown): that picture was made by the
  version before v81 (heading "COMP. CODE"; v81 says "CODE"). v81 shows all students (a class of 26 is one column;
  two columns start at 36). Checked with 23 and 26 long names on v81: nothing cut, but the longest names ended in
  "…". Fixed after v81: on the class test picture names get smaller type sooner (3 sizes) and the marks / % columns
  are a little narrower, so whole names show. Ships with the next installer.

## Round 105 — Fee record fixes after v80 (lead, 28 Dec 2026) — BUILT (faults in approved work)
- R105-1. A paid month / paid voucher is locked: no pencil on paid months of the Fee record (a lock shows), no Edit on
  paid vouchers in the Vouchers list and family vouchers, and the server refuses it too (edit month, edit voucher).
  A part-paid month can still be changed, because it still owes.
- R105-2. Two Voucher IDs on one month. Cause: a late fine (billed on the next voucher, as always) or a fee added later
  with Edit (it went on the newest voucher) sat on a different voucher than the month's monthly fee, and the Fee
  record listed every voucher of the month. Now the Fee record shows one ID per month (the voucher its monthly fee is
  on), and a fee added with Edit goes on that same voucher (the newest voucher still carries it). Months that already
  showed two IDs now show one; no data changed.


## Round 106 — One full fee page per student (lead, 28 Dec 2026, voice note) — BUILT (lead approved the picture, 28 Dec)
- R106-1. Fee from the student search opens a full page of its own (no pop-up).
- R106-2. Top: student, brothers/sisters (what each owes), and a Family fee voucher button to the family voucher.
- R106-3. "Months to pay": pending months in voucher columns (Monthly fee locked, Annual, SVW, AC, GE, Other, Fine, Month
  total) with a tick per month; the pencil opens that month's boxes inside the same table row (no pop-up, no new
  window), Save saves there. Add advance month, Print voucher, WhatsApp on this card.
- R106-4. Below: the total of ticked months (unticking takes a month off), Paid on, How paid, Thermal receipt, Make
  voucher and Receive on the same page.
- R106-5. Bottom: paid voucher history, newest first (Voucher ID, month(s), no. of months, amount, paid on, how paid,
  receipt, Paid + lock, Reprint). Paid ones locked.
- Lead chose (28 Dec 2026): ticks stay oldest month first. Design picture: project files tasems/round106-design/.
- Lead's rules (28 Dec 2026): no month skipped (December, then January, then February); no part payment of a voucher;
  a paid voucher cannot be edited or paid again.
- Built: `apps/fees/views_r103.py record` (page of its own; old pop-up links redirect to it), `templates/fees/record.html`.
  Receive on the page (whole amount of the ticked months). PaymentForm refuses any amount other than the whole amount
  (also on Receive and the old payment page; the "Allow part payments" setting is no longer used). Payments from a
  file: a paid voucher is refused, and an amount that is not the voucher's whole amount (before or after the due date,
  or owed on the day) is refused. A month part paid before this round shows "Part paid · X left" and is taken for
  what is left. Tests: tests/test_round103.py (R106 part).


## Round 107 — Automatic Absent (no In by first bell + 30 min) on Saturday too (lead, 29 Dec 2026, "kr do") — BUILT (installer v81)
- Lead asked whether the "Absent if no In" check (R74) is still on; it is (Setup → Staff duty times → "Absent if no
  In", 30 minutes after the first bell). It did not run on Saturday, because no bell rings on Saturday (R62) and the
  cut-off is worked out from the first bell. Lead: "kr do" — run it on Saturday too.
- R107-1. Saturday uses the Monday–Thursday first bell (R60: Saturday follows Mon–Thu), + the same minutes. Teachers:
  their own bell times; other staff: the campus's earliest bell. E.g. bell 8:30 → Absent at 9:00 if no In.
- R107-2. Only when Saturday is a working day of the branch's staff (HR settings working days, Monday–Saturday by
  default). Staff off on Saturday are not marked. Sunday never. Leave and holidays as before; an In that comes later
  turns it into Late; machine must have been read after the cut-off (as R74).
- Not possible yet: a Saturday off for one campus or one staff type only (working days are per branch). Past Saturdays
  without a punch were already Absent the next day on a working Saturday; this only adds the same-day check.
- Built: `apps/hr/services.py absent_cutoff`. Test: tests/test_round74_75.py test_r107_*.

## Round 108 — Staff app class test result: Marks, % and Grade in a centred line (lead, 29 Dec 2026, voice note) — BUILT (v82)
Lead: in the app, the marks, percentage and grade next to the student name are not in a central line; they should be.
Today (staff app → Class tests → result screen, templates/staffapp/test_result.html): Marks and % are right-aligned,
Grade is left-aligned, and "Absent" starts at the left of the three cells, so the three columns do not line up. The
WhatsApp picture already has Marks and % centred.
Proposal: on that screen the headings and values of Marks, % and Grade centred in their columns (fixed equal widths),
"Absent" centred across the three, the name column takes the rest. Marks entry screen unchanged.
- R106 fix (29 Dec 2026, lead's screenshot, 4497): the paid list showed the Voucher ID the money was taken on (the
  newest voucher, which carries the earlier months), e.g. Nov 2026 with January's 1004687. The money was right (it paid
  November). Now the paid list, the receipt (screen, slip and thermal) show the month's own voucher (`Payment.voucher_ids`,
  display only; no saved record changed). Daily Collection keeps the voucher the money was taken on.

## Round 109 — Fee page after the v81 test (lead, 29 Dec 2026, voice note + screenshot) — BUILT
- R109-1. BUG: Print voucher printed the open voucher (e.g. 4497: Nov, Dec, Jan, with November already paid after the
  voucher was made). BUG: with fewer months ticked, Make voucher said "already on the voucher". Now Make voucher makes
  a voucher for exactly the ticked months (always the oldest; `Voucher.upto_month`, migration fees 0019): it asks only
  those months, its print shows only them, and the open voucher is replaced so nothing is asked twice. The page shows
  that voucher with Print and WhatsApp. When the open voucher already asks exactly those months it is used again.
- R109-2. Receive takes exactly the ticked months (oldest first, whole amount); when the open voucher does not hold
  them, their voucher is made first.
- R109-3. A replaced voucher paid from a bank / JazzCash file is refused when it is more than is owed now.
- R109-4. Newest month on top; Add advance month / One month less always in place; less text; the pay area keeps
  its place.
- R109-5. Header: computer code as big as the name, class and section under the name, then Father, Father CNIC,
  Parent mobile.
- Flow chosen: ticks with the total (lead's option B) — one total to check before paying, the two buttons always in
  the same place; a button on every month row would repeat 3 buttons × 6 rows.
- R109-6 (29 Dec 2026, lead): Thermal receipt tick next to Make voucher, ticked every time the page opens; spacing
  and alignment checked at 1366 px (with 3 advance months) and 390 px (no side scrolling). Installer v82.
- R109-7 (29 Dec 2026, lead after v82): "Leave site? Changes you made may not be saved" came on the fee page when a month's
  Edit (pencil) or another link was pressed after a tick, the receipt tick, the date or How paid had changed (the
  page treated every change as unsaved work). Now only amounts typed in a month's edit row and not saved ask; Cancel
  in that row does not ask. Nothing is saved by a tick, so Leave lost nothing; buttons that save (Make voucher,
  Receive, Save) never asked.
- R109-8 (29 Dec 2026, lead): the WhatsApp note on the computer ("Voucher picture copied … Ctrl+V, then Enter", and
  the not-copied one) in English only, no Urdu line. Same note for student and family vouchers.
- R109-9 (29 Dec 2026, lead): fee page receive row order Date paid, Transaction ID / slip number, How paid; the
  three labels on one line at the same height, fields lined up below.
- R109-10 (29 Dec 2026, lead): fee page Paid list: column headings "Print" and "Send"; Send = WhatsApp icon that
  sends the paid receipt as a picture (PAID stamp, Receipt no., each month's own Voucher ID), like the voucher.
- R109-11 (29 Dec 2026, lead): Student search list: Computer code, Class, Section, Parent mobile, Status, Parent
  Tree and Fee centred under centred headings; "Fee" heading; Fee is an icon (tooltip + accessible name).
- R109-12 (29 Dec 2026, lead): fee page back bar goes to the screen it was opened from (Student search with its
  search, Vouchers, Family vouchers, Defaulters), kept through Edit, Make voucher, Receive and siblings; else Receive.
- Round 110 (29 Dec 2026, lead, NOTED, design first): Family fee voucher page to work like the student fee page:
  months per child with edit in the row, ticks + total, Make voucher / Print / WhatsApp / Receive, family payment
  history with Print and Send, family voucher for chosen months only. Picture + flow before building.
  R110 proposed flow (picture tasems/round110-design/family-fee-page.png, demo family, waiting "kar do"):
  a. Rows = months (newest on top), one column per child, one tick per month for the whole family, oldest first
     (ticking December takes October and November too). A tick above a child's column leaves that child out.
  b. Children owe different months: each child takes only the months they owe up to the ticked month; a month a
     child already paid shows "Paid" (locked) and adds nothing.
  c. Make family voucher: each child gets its own voucher for exactly those months (like the student page), and one
     family voucher with one Voucher ID holds them. A newer family or child voucher for the same months replaces the
     older one, so only the newest can be paid; paying a child alone takes that child off the open family voucher.
  d. Receive: whole amount only, pays each child's months in full; one receipt (thermal + WhatsApp picture).
  e. Edit (pencil) opens that month for all children in the row; monthly fee locked, fines and other fees editable.
  f. History: all payments of the family's children newest first, locked, with Print and Send.
- R109-13 (29 Dec 2026, lead): receiving on the student fee page, Receive and the family voucher page: Date paid,
  then How paid (Cash or one of the branch's banks in one row, from Setup, so a new bank appears by itself), then an
  optional attachment shown only for a bank. No Transaction ID / slip number and no Note boxes (saved ones are kept;
  bank / JazzCash files still bring their own transaction ID and duplicate check).
  R110 picture updated: header Father name / Father CNIC / Phone number lines; same payment part; 2 of 3 months.

