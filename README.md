<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=0,2,5,12,20&height=230&section=header&text=Job%20Application%20Management%20System&fontSize=42&fontAlignY=36&desc=Apply%20fast.%20Track%20smart.%20Follow%20up%20with%20confidence.&descAlignY=58&descSize=20&animation=twinkling" width="100%" alt="Animated wave header"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=24&pause=900&color=0F766E&center=true&vCenter=true&width=980&height=55&lines=Excel+to+Dashboard+to+Apply+to+Track;10+%2B+10+%2B+10+%3D+30+Jobs+Accumulate;Duplicates+Go+to+Review+Section;Login+Manually.+Captcha+Never+Bypassed.;20+Excel+Reports+Ready+to+Send" alt="Animated typing lines"/>

<br/>

[Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
[Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
[GitHub](https://img.shields.io/badge/GitHub-Deployable-181717?style=for-the-badge&logo=github&logoColor=white)
[Features](https://img.shields.io/badge/Features-75-0F766E?style=for-the-badge)
[Screens](https://img.shields.io/badge/Screens-13-2563EB?style=for-the-badge)
[Configs](https://img.shields.io/badge/Configurations-30-9333EA?style=for-the-badge)
[Reports](https://img.shields.io/badge/Excel%20Reports-20-F97316?style=for-the-badge)
[Storage](https://img.shields.io/badge/Storage-Browser%20Local-16A34A?style=for-the-badge)
[Database](https://img.shields.io/badge/Database-None-334155?style=for-the-badge)

### 💼 One system for job links, profile, matching, applying, tracking, reminders, analytics and reports.

**75 features · 13 screens · 30 configurations · 20 Excel reports · Duplicate section · Password Vault · Local storage**

</div>

---

## 🧭 Quick Navigation

| Area | Jump |
|---|---|
| 🌈 Start | [What is this](#01--what-is-this-system) · [Why built](#02--why-this-system-was-built) · [System glance](#06--system-at-a-glance) |
| 📊 Control | [Dashboard](#10--advanced-dashboard) · [Smart Assist](#12--smart-assist) · [Reminders](#13--reminder-centre) |
| 📥 Jobs | [Upload](#14--upload-concept) · [Accumulate](#15--accumulating-uploads-10--10--10) · [Duplicates](#17--duplicate-section) |
| 👤 Profile | [Profile Vault](#19--profile-vault) · [Resume](#21--resume-extraction) · [Answer Bank](#23--answer-bank) |
| 🎯 Match | [Match & Tailor](#24--match--tailor-concept) · [ATS](#25--ats-score-meaning) · [Cover Letter](#27--tailored-cover-letter) |
| 🤖 Apply | [Queue](#29--queue-concept) · [Runner](#30--local-runner-concept) · [Apply Browser](#35--apply-in-browser) |
| 🗃 Track | [Tracker](#40--advanced-tracker-concept) · [Remarks](#42--remarks-system) · [Kanban](#45--kanban-board) |
| 📈 Report | [Analytics](#47--analytics-concept) · [20 Reports](#54--twenty-excel-reports) · [Export](#55--all-in-one-workbook) |
| 🔐 Safety | [Password Vault](#56--password-vault) · [Local Storage](#59--browser-local-storage-concept) · [Captcha Truth](#39--captcha-otp-and-login-truth) |
| ⚙ Setup | [30 Configs](#64--thirty-configurations) · [Deploy](#79--github-deployment) · [Troubleshooting](#85--troubleshooting-upload) |

> **Animated README note:** GitHub removes normal CSS animation from README files. So this README uses animated SVG wave header, animated typing lines, badges, Mermaid flowcharts, collapsible sections, tables and icons. These actually render on GitHub.

---

## 01 · 🌟 What Is This System?

This is a **Job Application Management System** built for a person who collects job links in Excel and wants one clean place to manage the full journey.

| Without system | With system |
|---|---|
| Job links scattered in Excel, WhatsApp, browser tabs | All jobs in one dashboard |
| Forget which company applied | Applied date, time, remarks and status saved |
| Same job uploaded again | Duplicate moves to review section |
| Login portals confuse | Apply in Browser guides step by step |
| Report asked by someone | Export Excel report in one click |
| Follow-up missed | Reminder centre shows due items |

**Core idea:** Excel is input. Dashboard is control room. Tracker is memory. Reports are proof.

## 02 · 🎯 Why This System Was Built

Job applying is not only clicking Apply. Real work includes collecting links, checking deadline, matching resume, login, captcha, OTP, remarks, follow-up, interview stage and reporting.

This system was built to reduce manual confusion and make daily applying feel like a proper workflow, not random tab opening.

## 03 · 👥 Who Should Use It?

| User | Benefit |
|---|---|
| Fresher | Clear next job and profile checklist |
| Accountant / finance job seeker | Category, GST/TDS/accounting skills, company-wise tracking |
| Freelancer | Separate category and remarks tracking |
| Experienced candidate | Priority, ATS, follow-up and interview pipeline |
| Mentor / family reviewer | Excel report can be sent for review |

## 04 · 💎 Core Promise

| Promise | Meaning |
|---|---|
| Apply fast | Next best job, direct apply link, copy-ready fields |
| Track smart | Status, remarks, reminder, category, applied date-time |
| Follow up with confidence | Reminder centre, follow-up date, analytics |
| Stay honest | No captcha bypass, no OTP bypass, no fake auto-login claim |
| Stay local | Browser local storage, no database |

## 05 · 🏷 Tagline Meaning

### **Apply fast. Track smart. Follow up with confidence.**

- **Apply fast** means less searching inside tabs and more applying.
- **Track smart** means every job has status, category, remarks and date-time.
- **Follow up with confidence** means reminders and reports show what is pending.

## 06 · 🧩 System At A Glance

| Item | Count / Type |
|---|---:|
| Features | 75 |
| Screens | 13 |
| Configurations | 30 |
| Excel reports | 20 |
| Statuses | 9 |
| Job categories | 13 |
| Storage | Browser local storage |
| Database | None |
| Deployment | GitHub + Streamlit |
| Local automation | Playwright runner |

## 07 · 🏗 Architecture Diagram

```mermaid
flowchart LR
    A[📥 Excel / CSV Job Links] --> B[🧹 Clean + Map Columns]
    B --> C{Duplicate?}
    C -->|No| D[💼 Main Jobs]
    C -->|Yes| E[🧩 Duplicate Section]
    D --> F[📊 Dashboard]
    D --> G[🎯 Match & Tailor]
    D --> H[📋 Queue]
    H --> I[🤖 Local Runner]
    D --> J[🌐 Apply in Browser]
    I --> K[🗃 Tracker]
    J --> K
    K --> L[📈 Analytics]
    K --> M[📤 20 Excel Reports]
    F --> N[💾 Browser Local Storage]
    K --> N
```

## 08 · 🔄 Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant E as Excel
    participant A as Streamlit App
    participant B as Browser Local Storage
    participant P as Job Portal
    participant R as Report
    U->>E: Collect job links
    U->>A: Upload Excel
    A->>A: Clean, detect portal/category, check duplicates
    A->>B: Auto-save jobs/profile/tracker
    U->>P: Open link and login manually
    U->>A: Mark applied with remarks/reminder
    A->>R: Export Excel report
```

## 09 · 🗺 Screen Map

| Screen | Name | Main Work |
|---:|---|---|
| 0 | Dashboard | Charts, progress, reminders, Smart Assist |
| 1 | Upload & Duplicates | Accumulating upload and duplicate review |
| 2 | Profile Vault | Identity, career, eligibility, resume, answers |
| 3 | Match & Tailor | ATS, missing skills, cover letter, email |
| 4 | Queue & Runner | queue.json and local Playwright runner |
| 4B | Apply in Browser | Open link, login helper, mark applied |
| 5 | Advanced Tracker | Edit, bulk action, Kanban, reminders |
| 6 | Analytics & Reports | Filters and charts |
| 7 | Export Center | 20 Excel reports and backup |
| 8 | Headless Analysis | Headless, visible, hybrid decision |
| 9 | Password Vault | Local-only login vault |
| 10 | Settings | 30 configurations |
| 11 | Help Cards | Feature guide |

## 10 · 📊 Advanced Dashboard

Dashboard is the control room. It answers five questions quickly:

1. How many jobs total?
2. How many applied?
3. How many pending?
4. Which reminders are due?
5. What should I do next?

## 11 · 📈 Dashboard Charts

| Chart | What it shows |
|---|---|
| Status funnel | Pending, Applied, Interview, Offer movement |
| Portal donut | LinkedIn, Naukri, Greenhouse, Lever share |
| Category bar | Accounting, Tax, Audit, FP&A load |
| Applied timeline | Month-wise applying trend |
| Priority chart | High, Medium, Low job load |
| ATS histogram | Resume-JD match distribution |
| Confidence gauge | Overall apply confidence |
| Profile gauge | Profile completeness |

## 12 · 🤖 Smart Assist

Smart Assist is built-in rule-based help. It does not need API key.

- Suggests next best pending job
- Warns urgent deadlines
- Shows due reminders
- Counts Needs Manual jobs
- Shows applied progress
- Warns missing profile fields

## 13 · 🔔 Reminder Centre

Reminder centre collects jobs where reminder date is today or overdue.

| Reminder Type | Example |
|---|---|
| HR follow-up | Call HR after 3 days |
| Portal check | Check Naukri application status |
| Document ready | Keep PAN, Aadhaar, resume ready |
| Interview prep | Revise GST and TDS questions |

---

## 14 · 📥 Upload Concept

Upload screen accepts Excel and CSV job files. The file can contain company, role, link, location, salary, deadline, JD, recruiter email, priority, category, status, remarks and reminder fields.

| Upload Input | System Action |
|---|---|
| Company | Saved as company name |
| Role | Saved as job title |
| Link | Cleaned and validated |
| JD | Used for ATS and category detection |
| Deadline | Converted to urgency |
| Category | Used or auto-detected |
| Remarks | Saved in tracker |
| Reminder | Shown in reminder centre |

## 15 · ➕ Accumulating Uploads: 10 + 10 + 10

This is a main v3 concept.

```text
Day 1 upload 10 jobs  -> Total 10
Day 2 upload 10 jobs  -> Total 20
Day 3 upload 10 jobs  -> Total 30
```

New Excel does **not** replace old jobs. It accumulates.

| Action | Result |
|---|---|
| Upload first 10 | 10 main jobs |
| Upload separate 10 | 20 main jobs |
| Upload separate 10 | 30 main jobs |
| Upload same 10 again | 0 added, 10 duplicates |

## 16 · 🧹 Column Auto-Mapping

Excel column names need not be perfect. System maps similar names.

| Your Excel Column | System Field |
|---|---|
| Company Name | company |
| Job Title | role |
| Job URL | link |
| Apply By | deadline |
| Job Description | jd |
| HR Email | recruiter_email |
| Job Category | category |
| My Remarks | remarks |
| Remind On | reminder_date |

Fuzzy mapping also helps when column name is slightly different.

## 17 · 🧩 Duplicate Section

Duplicate job does not enter main Jobs again. It goes to **Duplicate Section**.

Duplicate is detected by:

- Same job link
- Same company + role + location when link is weak
- Duplicate inside same uploaded file
- Blacklisted company

## 18 · ⚖ Duplicate Decision Table

| Situation | System Decision | User Action |
|---|---|---|
| Same Excel uploaded again | Move to Duplicate Section | Delete duplicates |
| Same job from another source | Move to Duplicate Section | Check and delete |
| Actually different role but same link pattern | Duplicate review | Move back to Jobs |
| Blacklisted company | Duplicate section with reason | Delete or remove blacklist |
| Duplicate inside file | Keep first, duplicate rest | Review |

Duplicate section buttons:

- Move selected to Jobs
- Delete selected duplicates
- Delete all duplicates
- Download duplicates Excel

## 19 · 👤 Profile Vault

Profile Vault stores the person details used for applying.

| Tab | Fields |
|---|---|
| Identity | Name, email, phone, location, LinkedIn, GitHub, portfolio |
| Career | Current company, role, experience, CTC, notice period, education |
| Eligibility | Work authorization, relocation, immediate joiner, work mode |
| Resume | Resume upload, extracted text, document list |
| Answer Bank | Why company, strengths, weakness, about me |
| Import/Export | Profile JSON backup |

## 20 · ✅ Profile Completeness

Profile completeness shows how ready the profile is for auto-fill and manual applying.

Required fields include name, email, phone, location, LinkedIn, current role, experience, expected CTC, notice period and resume path.

| Completeness | Meaning |
|---:|---|
| 0-40% | Profile weak, fill basic fields |
| 41-70% | Usable but missing important fields |
| 71-90% | Good for most applications |
| 91-100% | Strong profile readiness |

## 21 · 📄 Resume Extraction

Resume PDF, DOCX or TXT can be uploaded. System extracts text and detects skills.

Supported skill examples:

`Excel`, `GST`, `TDS`, `Tally`, `SAP`, `NetSuite`, `Power BI`, `SQL`, `Python`, `Audit`, `Reconciliation`, `Accounts Payable`, `Accounts Receivable`, `Payroll`, `Budgeting`, `Forecasting`

## 22 · 🧠 Skill Extraction

Skill extraction compares resume text with known skill keywords.

| Source | Skill Use |
|---|---|
| Resume | My skills |
| JD | Required skills |
| Matched | Strength area |
| Missing | Improvement area |

## 23 · 🗣 Answer Bank

Answer Bank stores repeated answers so user does not type again and again.

- Why this company?
- Why this role?
- Strengths
- Weakness
- About me
- Relocation answer
- Work authorization answer

## 24 · 🎯 Match & Tailor Concept

Match & Tailor is guided in four steps.

```mermaid
flowchart LR
    A[Step 1<br/>Select Job] --> B[Step 2<br/>See ATS Score]
    B --> C[Step 3<br/>Check Missing Skills]
    C --> D[Step 4<br/>Copy Tailored Text]
    D --> E[Apply]
```

| Word | Simple Meaning |
|---|---|
| Match | Does resume contain JD keywords? |
| Tailor | Prepare cover letter, summary and email for that job |
| ATS Score | Keyword match percentage |
| Missing Skills | JD skills not found in resume |

## 25 · 📐 ATS Score Meaning

ATS score is not selection guarantee. It is a keyword fit signal.

| ATS Score | Meaning | Action |
|---:|---|---|
| 80-100% | Strong keyword match | Apply confidently |
| 60-79% | Good match | Apply with tailored summary |
| 35-59% | Medium match | Add only true skills |
| 0-34% | Low match or JD missing | Check JD and resume |

## 26 · 🧩 Missing Skills

Missing skills list shows what JD asks but resume does not show.

Good use:

- Add skill only if truly known
- Learn repeated missing skill
- Prepare interview explanation
- Avoid fake keyword stuffing

## 27 · ✉ Tailored Cover Letter

Cover letter is generated per job using company, role, location, experience, skills, why-company answer, notice period and contact details.

User can copy or download TXT.

## 28 · 📌 Summary And Recruiter Email

| Output | Use |
|---|---|
| Tailored summary | Portal profile summary, application summary |
| Recruiter email | Send to HR email when available |
| Why-company draft | Application question answer |
| Salary/notice format | Copy-ready CTC and notice details |

---

## 29 · 📋 Queue Concept

Queue means selected pending jobs ready for runner or manual applying.

Queue builder sorts jobs by confidence and applies daily limit.

| Queue Setting | Meaning |
|---|---|
| Daily limit | Maximum jobs in queue |
| Dry-run | Fill only, no submit |
| Manual review | Pause before submit |
| Browser mode | Hybrid, visible or headless |
| Delay | Gap between jobs |

## 30 · 🤖 Local Runner Concept

Streamlit Cloud cannot control your local browser. So runner runs on your own computer using Playwright.

```text
Streamlit app -> queue.json -> runner.py -> browser form fill -> results.csv -> tracker import
```

Runner can fill common fields, upload resume, handle dropdown/radio/checkbox heuristics, click Next, take screenshot and pause for manual gate.

## 31 · 🔀 Hybrid Mode

Hybrid mode is recommended.

| Job Type | Hybrid Behaviour |
|---|---|
| Greenhouse / Lever / Ashby / Workable | Try headless first |
| Login portal | Visible browser |
| Captcha appears | Needs Manual or visible fallback |
| Unknown company site | Visible safer |

## 32 · 👻 Headless Mode

Headless means browser window hidden.

Good for direct ATS forms. Not good for LinkedIn, Naukri, Indeed, Workday and login-heavy portals.

## 33 · 👀 Visible Mode

Visible means browser opens in front of user.

Best when:

- Login needed
- OTP needed
- Captcha appears
- Multi-step form
- User wants manual review

## 34 · 🔗 Direct ATS Apply Links

System builds direct application links for known ATS platforms.

| Portal | Direct Link Logic |
|---|---|
| Lever | Add `/apply` |
| Ashby | Add `/application` |
| Workable | Add `/apply` |
| Greenhouse | Add `#app` |
| Others | Use original link |

## 35 · 🌐 Apply In Browser

Apply in Browser is for manual portal applying with full tracking.

Features:

- Select next job
- Open job link
- Open direct apply link
- Next pending job button
- Temporary session login helper
- Copy-ready profile fields
- Mark applied with remarks, reminder and category

## 36 · 🔐 Login Flow

```mermaid
sequenceDiagram
    participant A as App
    participant U as User
    participant P as Portal Tab
    A->>U: Open job link
    U->>P: Login manually
    P->>U: Captcha / OTP if asked
    U->>P: Complete and apply
    U->>A: Return and mark Applied
    A->>A: Save date, time, remarks, reminder
```

## 37 · 🧾 Temporary Session Login Helper

Session login helper keeps username/password only for current app session.

| Item | Behaviour |
|---|---|
| Saved to local storage? | No |
| Saved to database? | No |
| Copy-paste helper | Yes |
| Auto-clear timer | Yes, configurable |
| Exit clear button | Yes |

## 38 · 🚪 Exit And Clear Credentials

Click **Exit & clear session login** after applying.

This clears temporary session credentials from app session state.

## 39 · 🛡 Captcha, OTP And Login Truth

This system does **not** bypass:

- Captcha
- OTP
- Login security
- Account verification
- Portal protection

Browser security also does not allow Streamlit app to type password into another website automatically. User logs in on opened portal tab.

## 40 · 🗃 Advanced Tracker Concept

Tracker is the memory of job search.

It stores:

- Company and role
- Category and portal
- Status
- Priority and confidence
- Applied date and applied date-time
- Follow-up date
- Reminder date and note
- Remarks
- Location, deadline and link

## 41 · 🔄 Status Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Queued
    Queued --> Filled
    Filled --> Applied
    Pending --> NeedsManual
    NeedsManual --> Applied
    Applied --> Interview
    Interview --> Offer
    Applied --> Rejected
    Pending --> Skipped
```

| Status | Meaning |
|---|---|
| Pending | Not applied yet |
| Queued | Ready in queue |
| Filled | Form filled, submit pending |
| Needs Manual | Login/captcha/OTP/correction needed |
| Applied | Application submitted |
| Interview | Interview stage |
| Offer | Offer received |
| Rejected | Not selected |
| Skipped | User decided not to apply |

## 42 · 📝 Remarks System

Remarks are user memory.

Good remark examples:

| Situation | Remark |
|---|---|
| Applied through Naukri | Applied via Naukri, resume uploaded, expected HR call |
| Referral | Referred by friend, follow up after 3 days |
| Salary mismatch | CTC range low, still applied |
| Location issue | Bengaluru location, hybrid mentioned |
| Interview | HR called, interview scheduled Friday |

## 43 · ⏰ Reminder And Follow-Up

| Field | Use |
|---|---|
| Reminder date | When to check again |
| Reminder note | What to do |
| Follow-up date | Auto date after applied |
| Applied date-time | Exact proof of applying time |

## 44 · 🏷 Category System

Categories help finance and general job tracking.

| Category | Example Roles |
|---|---|
| Accounting | Accountant, Accounts Executive |
| Tax | GST Executive, TDS Executive |
| Audit | Internal Auditor, Audit Assistant |
| FP&A / MIS | MIS Executive, FP&A Analyst |
| Banking | Credit Officer, Banking Operations |
| Finance Operations | Billing, Payroll, Collections |
| ERP / Systems | SAP FICO, NetSuite, Tally |
| Data / BI | Power BI, SQL, Data Analyst |
| HR | Recruiter, HR Executive |
| Sales | Business Development |
| IT | Developer, Support Engineer |
| Operations | Operations Executive |
| Other | Unclassified |

## 45 · 🎴 Kanban Board

Kanban board shows jobs by status columns with search filter.

It is built with HTML, CSS and JavaScript inside Python.

## 46 · ⚡ Bulk Actions

Bulk actions save time.

- Mark selected as Queued
- Mark selected as Applied
- Mark selected as Interview
- Mark selected as Skipped
- Export filtered tracker Excel

---

## 47 · 📈 Analytics Concept

Analytics converts tracker data into decision view.

Questions analytics answers:

- Which month applied more?
- Which company repeated?
- Which category has more jobs?
- Which portal gives more interview?
- Which status is stuck?

## 48 · 📅 Date-Wise Analytics

Date-wise report groups applied jobs by applied date.

Useful for daily proof and mentor review.

## 49 · 🗓 Month-Wise Analytics

Month-wise report shows applying trend.

| Month | Jobs | Applied | Interview | Offer |
|---|---:|---:|---:|---:|
| 2026-12 | 30 | 18 | 3 | 0 |
| 2027-01 | 45 | 35 | 6 | 1 |

## 50 · 🏢 Company-Wise Analytics

Company-wise report shows repeated companies, applied count, interview count and pending count.

## 51 · 🏷 Category-Wise Analytics

Category-wise report shows whether job search is focused or scattered.

Example: Accounting 20, Tax 8, Audit 5, FP&A 4.

## 52 · 🌐 Portal-Wise Analytics

Portal-wise report compares LinkedIn, Naukri, Greenhouse, Lever, Ashby, Workable and company sites.

## 53 · 📤 Export Center Concept

Export Center creates formatted Excel files with filters, freeze panes, column width and header colour.

Reports can be sent to mentor, family, friend or reviewer.

## 54 · 📊 Twenty Excel Reports

| No | Report | Use |
|---:|---|---|
| 01 | All Jobs | Complete job list |
| 02 | Applied Only | Proof of applied jobs |
| 03 | Pending | Remaining work |
| 04 | Queued | Runner/manual queue |
| 05 | Needs Manual | Login/captcha pending |
| 06 | Interview Offer | Pipeline success |
| 07 | Rejected Skipped | Closed jobs |
| 08 | Date-wise Applied | Daily summary |
| 09 | Month-wise Applied | Monthly trend |
| 10 | Company-wise | Company summary |
| 11 | Category-wise | Category summary |
| 12 | Portal-wise | Portal summary |
| 13 | Status-wise | Funnel summary |
| 14 | Priority-wise | Priority load |
| 15 | Urgent Deadlines | Deadline action |
| 16 | Follow-up Due | Follow-up action |
| 17 | Reminder Report | Reminder list |
| 18 | Remarks Report | User notes |
| 19 | Duplicate Report | Duplicate review |
| 20 | Audit Log | Activity history |

## 55 · 📦 All-In-One Workbook

All-in-one workbook contains all 20 reports as separate sheets in one Excel file.

Best for sending complete progress to anyone.

## 56 · 🔑 Password Vault

Password Vault is a separate local-only section for job portal logins.

Features:

- Add manually
- Import filled template
- Export template
- Reveal selected password
- Copy username/password
- Open website
- Delete selected login
- Delete all logins
- Export filled vault Excel

## 57 · 📋 Password Template

Template columns:

| Company | Portal | Website | Username | Password | Notes |
|---|---|---|---|---|---|
| Naukri | Naukri | https://www.naukri.com | your@email.com | your-password | Job portal login |

User can export template, fill it, and import back.

## 58 · ⚠ Password Safety Truth

Password Vault is local-only, but browser local storage is **not encrypted**.

| Safe Use | Avoid |
|---|---|
| Job portal login convenience | Banking password |
| Own laptop/browser | Shared computer |
| Manual delete when needed | Main email password |
| Low-risk portal password | Same password everywhere |

For important passwords, use a proper password manager.

## 59 · 💾 Browser Local Storage Concept

Local storage means data saved inside the browser on the same device.

```text
Open app today -> jobs saved in browser
Close app
Open app tomorrow in same browser -> jobs return
Manual delete -> saved data removed
```

## 60 · 🧾 What Is Saved And Not Saved

| Saved in Local Storage | Not Saved |
|---|---|
| Jobs | Temporary session login password |
| Duplicates | OTP |
| Profile | Captcha answer |
| Answer bank | Portal session cookie |
| Tracker remarks/reminders | Bank password recommendation |
| Settings |  |
| Password Vault if remember ON |  |
| Audit log |  |

## 61 · 🗑 Manual Delete Local Storage

Path:

```text
Settings -> Local storage control -> Delete browser local storage
```

If auto-save is ON, current screen data may save again. Turn auto-save OFF first if data should stay deleted.

## 62 · 👤 Different Person Or Device

| Situation | Result |
|---|---|
| Same person, same browser | Data returns |
| Same person, different browser | Separate storage |
| Different person, same browser profile | Can see saved data |
| Different device | Separate storage |
| Incognito window | Storage may clear after close |

## 63 · 💿 Backup And Restore

Backup JSON protects against browser clear.

- Download full backup JSON
- Restore backup JSON later
- Use before changing laptop/browser
- Keep backup private because it may contain profile and vault data

---

## 64 · ⚙ Thirty Configurations

Settings screen contains exactly 30 configurations.

| No | Configuration | Purpose |
|---:|---|---|
| 1 | Theme | Overall colour theme |
| 2 | Accent colour | Accent colour |
| 3 | Animations ON | UI animation on/off |
| 4 | Animated loaders ON | Animated loader on/off |
| 5 | Compact cards | Compact card spacing |
| 6 | Show help cards | Help cards visible |
| 7 | Chart palette | Chart colours |
| 8 | Dashboard density | Dashboard spacing |
| 9 | Auto-save to browser local storage | Auto-save browser storage |
| 10 | Remember Password Vault on this device | Remember vault on device |
| 11 | Session credential auto-clear minutes | Session login auto-clear time |
| 12 | Daily application limit | Daily queue limit |
| 13 | Runner min delay seconds | Runner minimum delay |
| 14 | Runner max delay seconds | Runner maximum delay |
| 15 | Default browser mode | Hybrid/visible/headless default |
| 16 | Dry-run default ON | Fill only default |
| 17 | Manual review default ON | Review before submit |
| 18 | Allow auto-submit default | Allow auto-submit default |
| 19 | Max form steps | Multi-step form limit |
| 20 | Auto-click Next/Continue | Auto Next/Continue click |
| 21 | Duplicate handling | Duplicate behaviour |
| 22 | Tracker rows to show | Tracker rows shown |
| 23 | Default reminder after days | Default reminder gap |
| 24 | Follow-up after applied days | Follow-up gap after applied |
| 25 | Reports include remarks | Remarks in reports |
| 26 | Auto-detect job category | Auto category detection |
| 27 | Good ATS threshold % | Good ATS percentage |
| 28 | Deadline warning days | Deadline warning window |
| 29 | Confetti on Mark Applied | Celebration on applied |
| 30 | Smart Assist suggestions ON | Smart suggestions on/off |

## 65 · 🌈 Theme And Animation Configurations

Theme, accent, animation, loader, compact cards, help cards, chart palette and dashboard density control look and feel.

| Style Area | Options |
|---|---|
| Theme | Emerald Night, Royal Blue, Purple Pop, Sunset Warm |
| Accent | Teal, Blue, Purple, Orange, Green |
| Chart palette | Vivid, Ocean, Sunset, Forest |
| Density | Comfortable, Compact, Spacious |

## 66 · 🤖 Runner Configurations

Runner settings control safety and speed.

- Daily limit
- Minimum delay
- Maximum delay
- Browser mode
- Dry-run default
- Manual review default
- Auto-submit default
- Max form steps
- Auto Next/Continue

Recommended: Hybrid mode, dry-run first, manual review ON.

## 67 · 🗃 Tracker And Export Configurations

Tracker/export settings control daily management.

- Duplicate handling
- Tracker rows shown
- Reminder days
- Follow-up days
- Export include remarks
- Auto category
- ATS threshold
- Deadline warning days
- Confetti on applied
- Smart Assist

## 68 · 🧰 Feature Catalogue F01-F25

<details>
<summary><b>Click to expand F01-F25</b></summary>

| Feature | Name |
|---|---|
| F01 | Excel/CSV upload |
| F02 | Column auto-mapping |
| F03 | URL validation/normalisation |
| F04 | Duplicate removal |
| F05 | Portal detection |
| F06 | Deadline urgency |
| F07 | Priority scoring |
| F08 | Blacklist companies |
| F09 | Profile vault |
| F10 | Profile JSON import/export |
| F11 | Resume upload + text extraction |
| F12 | Skill extraction |
| F13 | Answer bank |
| F14 | Document vault list |
| F15 | Eligibility quick-check |
| F16 | Sensitive-field guard |
| F17 | ATS keyword score |
| F18 | Missing-skills list |
| F19 | Tailored cover letter |
| F20 | Tailored summary |
| F21 | Recruiter email draft |
| F22 | Why-company/role draft |
| F23 | Salary & notice formatter |
| F24 | Resume file naming |
| F25 | Queue builder |

</details>

## 69 · 🧰 Feature Catalogue F26-F50

<details>
<summary><b>Click to expand F26-F50</b></summary>

| Feature | Name |
|---|---|
| F26 | Dry-run mode |
| F27 | Fill-plan preview |
| F28 | Local runner generator |
| F29 | Auto-fill text fields (runner) |
| F30 | Dropdown/radio/checkbox heuristics (runner) |
| F31 | Resume upload to form (runner) |
| F32 | Screenshot before submit (runner) |
| F33 | Apply/Next/Submit click (runner) |
| F34 | Rate-limit + random delay |
| F35 | Captcha detection + pause |
| F36 | OTP detection + pause |
| F37 | Login-wall pause |
| F38 | Manual-review gate |
| F39 | Editable status tracker |
| F40 | HTML/CSS/JS Kanban board |
| F41 | Follow-up date (+7d) |
| F42 | Notes & interview stage |
| F43 | Funnel analytics |
| F44 | Portal analytics |
| F45 | Daily-limit counter |
| F46 | Runner results import |
| F47 | Formatted Excel export |
| F48 | Audit log |
| F49 | Full backup/restore |
| F50 | Deploy-pack ZIP generator |

</details>

## 70 · 🧰 Feature Catalogue F51-F75

<details>
<summary><b>Click to expand F51-F75</b></summary>

| Feature | Name |
|---|---|
| F51 | Fuzzy column mapping (RapidFuzz) |
| F52 | Direct ATS apply-link builder |
| F53 | Profile completeness gate |
| F54 | Iframe + shadow-DOM form filling |
| F55 | Label/autocomplete field mapping |
| F56 | Custom dropdown handling |
| F57 | Radio/checkbox answer rules |
| F58 | Multi-step Next/Continue loop |
| F59 | Popup new-tab handling |
| F60 | Headless/Hybrid mode + success detection + health check |
| F61 | Advanced dashboard with charts and confidence gauge |
| F62 | Browser localStorage persistence with manual delete |
| F63 | Accumulating uploads: 10 + 10 + 10 jobs |
| F64 | Duplicate review section: move back or delete |
| F65 | Temporary session login helper, cleared on exit |
| F66 | Separate local Password Vault with template import/export |
| F67 | Guided Match & Tailor with step cards |
| F68 | Advanced Apply in Browser with next-job flow |
| F69 | Advanced tracker: remarks, reminder, category, applied date-time |
| F70 | Twenty Excel report types + all-in-one workbook |
| F71 | Date-wise, month-wise, company-wise and category-wise analytics |
| F72 | Smart Assist next-best-job and follow-up suggestions |
| F73 | Thirty user configurations |
| F74 | Animated decorative UI, loaders, cards and tagline |
| F75 | Reminder centre, progress confidence and one-click status actions |

</details>

## 71 · ✨ Fifteen New V3 Features

| Feature | Why It Matters |
|---|---|
| F61 Advanced dashboard | See full progress in one screen |
| F62 Local storage | Data returns in same browser |
| F63 Accumulating uploads | 10 + 10 + 10 jobs |
| F64 Duplicate section | Same job controlled safely |
| F65 Session login helper | Temporary copy-paste login |
| F66 Password Vault | Separate local login section |
| F67 Guided Match & Tailor | Easy understanding |
| F68 Advanced Apply Browser | Manual applying with tracking |
| F69 Advanced tracker fields | Remarks, reminder, category, date-time |
| F70 Twenty Excel reports | Send progress to anyone |
| F71 Wise analytics | Date/month/company/category view |
| F72 Smart Assist | Next action suggestion |
| F73 Thirty configurations | User control |
| F74 Animated decorative UI | Enjoyable interface |
| F75 Reminder centre | Follow-up discipline |

## 72 · 🌅 Daily Workflow

```text
Open Dashboard
-> Check reminders due
-> Check urgent deadlines
-> Apply next best jobs
-> Mark applied with remarks
-> Export applied report if needed
-> Exit and clear session login
```

## 73 · 📆 Weekly Workflow

| Day Work | Action |
|---|---|
| Collect | Add new job Excel |
| Clean | Delete duplicates |
| Apply | Queue and browser applying |
| Follow-up | Reminder centre action |
| Review | Analytics and report export |
| Improve | Missing skills learning |

## 74 · ⚡ Fast Apply Workflow

1. Upload jobs.
2. Open Dashboard Smart Assist.
3. Select next best job.
4. Check Match & Tailor.
5. Open direct apply link.
6. Fill or runner-fill.
7. Mark Applied with remarks.

## 75 · 🌐 Manual Portal Workflow

For Naukri, LinkedIn, Indeed and Workday:

1. Open Apply in Browser.
2. Select job.
3. Open link.
4. Login manually.
5. Complete captcha/OTP if asked.
6. Apply on portal.
7. Return and mark Applied.

## 76 · 🤖 Direct ATS Workflow

For Greenhouse, Lever, Ashby and Workable:

1. Build queue.
2. Download queue.json and runner.py.
3. Run runner locally.
4. Review filled form.
5. Submit only after checking.
6. Import results.csv.

## 77 · 🔁 Follow-Up Workflow

| Stage | Follow-Up |
|---|---|
| Applied | Reminder after 3 days |
| HR viewed | Check portal status |
| HR called | Update remarks and interview status |
| Interview done | Add interview remarks |
| No response | Follow-up email draft |
| Offer | Mark Offer and celebrate |

## 78 · 📨 Report Sharing Workflow

When someone asks progress:

1. Open Export Center.
2. Download Applied Only report for simple proof.
3. Download All Reports workbook for full proof.
4. Send Excel file.
5. Receiver filters date-wise, month-wise, company-wise or category-wise.

---

## 79 · 🐙 GitHub Deployment

Upload these files to GitHub repository root:

```text
app.py
requirements.txt
README.md
runner.py
sample_jobs.xlsx
password_vault_template.xlsx
```

README file name must be exactly:

```text
README.md
```

## 80 · ☁ Streamlit Deployment

Streamlit Cloud settings:

| Setting | Value |
|---|---|
| Repository | Your GitHub repo |
| Branch | main |
| Main file path | app.py |
| Python | 3.11 or above recommended |

After replacing files, commit and reboot app.

## 81 · 💻 Local Runner Setup

```bash
pip install playwright rapidfuzz
playwright install chromium
python runner.py
```

Keep `queue.json` and `runner.py` in same folder.

## 82 · 🗂 File Structure

```text
job-application-management-system/
├── app.py
├── requirements.txt
├── requirements_local.txt
├── README.md
├── runner.py
├── sample_jobs.xlsx
├── job_links_filled_10_real.xlsx
└── password_vault_template.xlsx
```

## 83 · 📋 Excel Template Columns

Recommended job Excel columns:

| Column | Required? | Example |
|---|---|---|
| Company | Yes | ABC Fintech |
| Role | Yes | Accountant |
| Link | Yes | https://boards.greenhouse.io/example/jobs/1 |
| Location | Optional | Bengaluru |
| Salary | Optional | Not disclosed |
| Deadline | Optional | 2026-12-31 |
| JD | Recommended | GST TDS Excel accounting |
| Recruiter Email | Optional | hr@example.com |
| Priority | Optional | High |
| Category | Optional | Accounting |
| Status | Optional | Not Applied |
| Remarks | Optional | Referral job |
| Reminder Date | Optional | 2027-01-03 |
| Reminder Note | Optional | Follow up HR |

## 84 · 🧪 Sample Upload Example

| Company | Role | Category | Priority |
|---|---|---|---|
| Greenhouse Demo Fintech | Accountant | Accounting | High |
| Lever Demo SaaS | Finance Executive | FP&A / MIS | Medium |
| Naukri Demo Company | GST Executive | Tax | High |

## 85 · 🛠 Troubleshooting Upload

| Problem | Solution |
|---|---|
| Jobs not added | Check Link column has valid URL |
| All duplicates | Same jobs already exist; check Duplicate Section |
| Category wrong | Edit category in Tracker |
| ATS score zero | Add JD column and resume text |
| Excel column not mapped | Rename column closer to template |
| Deadline urgency wrong | Use YYYY-MM-DD date format |

## 86 · 🛠 Troubleshooting Local Storage

| Problem | Solution |
|---|---|
| Data not returning | Use same browser and same app URL |
| Data disappeared | Browser cache/storage may be cleared |
| Another person sees data | Same browser profile shared |
| Delete not staying | Turn auto-save OFF, then delete |
| New laptop | Restore backup JSON |

## 87 · 🛠 Troubleshooting Login

| Problem | Truth / Solution |
|---|---|
| App not typing password on Naukri | Browser security blocks cross-site typing |
| Captcha appears | Solve manually |
| OTP appears | Enter OTP manually |
| Login expired | Login again on portal tab |
| Session helper cleared | Exit/auto-clear worked correctly |

## 88 · 🛠 Troubleshooting Runner

| Problem | Solution |
|---|---|
| Playwright not found | Install playwright and chromium |
| queue.json missing | Download from Queue screen |
| Form not filled | Use visible mode and manual review |
| Resume not uploaded | Check resume_local_path |
| Submit not clicked | Dry-run or manual review may be ON |
| Needs Manual | Login/captcha/OTP/validation appeared |

## 89 · 🛡 Safety And Honesty Rules

- Do not bypass captcha.
- Do not bypass OTP.
- Do not fake experience or skills.
- Review form before submit.
- Respect portal terms.
- Keep daily limit reasonable.
- Use truthful remarks.

## 90 · 🔒 Privacy Rules

| Data | Privacy Handling |
|---|---|
| Profile | Browser local storage |
| Jobs/tracker | Browser local storage |
| Password Vault | Local only, manual delete |
| Session login | Temporary only |
| Backup JSON | User responsibility |
| Excel report | Share only with trusted person |

## 91 · ⚠ Limitations

| Limitation | Reason |
|---|---|
| Streamlit cannot control local browser | Cloud security |
| App cannot type password into other site | Browser cross-site security |
| Captcha/OTP cannot bypass | Portal security |
| Local storage is device/browser specific | Browser design |
| ATS score depends on JD quality | Keyword method |
| Runner form filling varies by website | Every form design differs |

## 92 · 🌟 Best Practices

- Upload jobs with JD whenever possible.
- Keep profile complete.
- Apply high confidence and urgent jobs first.
- Write remarks immediately after applying.
- Set reminder before closing tab.
- Export weekly report.
- Backup JSON weekly.
- Delete duplicates weekly.
- Clear session login after work.

## 93 · ✅ Do And ❌ Do Not

| ✅ Do | ❌ Do Not |
|---|---|
| Login manually on portal | Expect captcha bypass |
| Add true skills | Fake ATS keywords |
| Track remarks | Apply and forget |
| Use duplicate section | Upload same file blindly |
| Backup data | Depend only on browser |
| Review before submit | Auto-submit unknown form |
| Delete vault when shared device | Store bank password |

## 94 · ❓ FAQ

<details>
<summary><b>Will data come again when I open app?</b></summary>

Yes, if same browser, same device and local storage not cleared.
</details>

<details>
<summary><b>If I upload 10 jobs again, total becomes 20?</b></summary>

No. Same 10 jobs go to Duplicate Section. Main total stays 10.
</details>

<details>
<summary><b>If I upload separate 10 jobs?</b></summary>

Yes. Total becomes 20. Another separate 10 becomes 30.
</details>

<details>
<summary><b>Can app login automatically to Naukri?</b></summary>

No. Open link and login manually on portal tab. Session helper only supports copy-paste.
</details>

<details>
<summary><b>Where are passwords saved?</b></summary>

Password Vault saves only in browser local storage if remember setting is ON. Session login helper is not saved to local storage.
</details>

<details>
<summary><b>Can I send report to anyone?</b></summary>

Yes. Export Applied Only or All Reports Excel and send.
</details>

<details>
<summary><b>Is database used?</b></summary>

No database. Browser local storage and Excel/JSON export are used.
</details>

## 95 · 🚀 Future Roadmap Ideas

- Interview preparation tracker
- Resume version manager
- Company research notes
- Salary negotiation tracker
- Referral tracker
- Email follow-up templates
- Skill learning plan from missing skills
- Calendar reminder export
- Offer comparison sheet

## 96 · 🏁 Final Checklist

- [ ] Profile complete
- [ ] Resume uploaded
- [ ] Job Excel uploaded
- [ ] Duplicates reviewed
- [ ] Dashboard checked
- [ ] Reminders cleared
- [ ] Next best job applied
- [ ] Remarks written
- [ ] Report exported
- [ ] Backup downloaded
- [ ] Session login cleared

---

<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=22&pause=900&color=9333EA&center=true&vCenter=true&width=900&height=50&lines=Apply+Fast.+Track+Smart.;Follow+Up+With+Confidence.;Your+Job+Search+Now+Has+a+System." alt="Animated closing typing"/>

### 💼 Job Application Management System v3

**Excel → Dashboard → Match → Queue → Apply → Track → Report**

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=0,2,5,12,20&height=150&section=footer&animation=twinkling" width="100%" alt="Animated wave footer"/>

</div>
