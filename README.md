# 💼 Job Application Management System v3

### Apply fast. Track smart. Follow up with confidence.

75 features · 13 screens · 30 configurations · 20 Excel reports · Browser local storage · Duplicate section · Password Vault

## What changed in v3

- Advanced dashboard with charts, graphs, confidence gauge, reminders and Smart Assist
- Exportable Excel reports: 20 report types plus all-in-one workbook
- Browser local storage persistence: data returns when you open again in same browser, until you manually delete
- Accumulating uploads: 10 + 10 + 10 = 30 jobs
- Duplicate section: same Excel again moves duplicates there; move back or delete manually
- Temporary session login helper: credentials kept only for session, cleared on Exit, never saved to local storage
- Separate Password Vault: template export/import, manual add/delete, local-only storage
- Guided Match & Tailor with step cards
- Advanced Apply in Browser with open link, login helper, copy fields, mark applied with remarks/reminder/category
- Advanced Tracker with editable status, category, remarks, reminder, applied date-time, bulk actions and Kanban
- Analytics: date-wise, month-wise, company-wise, category-wise, portal-wise, status-wise
- Animated decorative UI, loaders, cards, tagline and help cards
- 30 configurations for theme, animation, storage, runner, tracker and exports

## Screens

| Screen | Purpose |
|---|---|
| 0 Dashboard | Charts, progress, reminders, Smart Assist, quick Excel |
| 1 Upload & Duplicates | Accumulating Excel upload and duplicate review |
| 2 Profile Vault | Identity, career, eligibility, resume, answer bank |
| 3 Match & Tailor | Guided ATS score, missing skills, cover letter, email |
| 4 Queue & Runner | queue.json and local Playwright runner |
| 4B Apply in Browser | Open links, login manually, mark applied |
| 5 Advanced Tracker | Edit, bulk action, Kanban, reminders |
| 6 Analytics & Reports | Filters and charts |
| 7 Export Center | 20 Excel reports, backup, deploy pack |
| 8 Headless Analysis | Headless, visible, hybrid decision |
| 9 Password Vault | Local-only login vault with template |
| 10 Settings | 30 configurations and local storage control |
| 11 Help Cards | Feature guide and configuration list |

## Local storage truth

- Data is saved in **this browser on this device**.
- Same browser again: jobs/profile/tracker/settings return.
- Different person/device/browser: separate local storage.
- Manual delete: Settings → Delete browser local storage.
- Session login helper is **not** saved to local storage.
- Password Vault is local-only, but browser local storage is not encrypted. Delete manually and avoid banking/main-email passwords.

## Login truth

When you open Naukri/LinkedIn/company link, login in that opened tab. Browser security does not allow this Streamlit app to type password into another website. Use copy-paste helper, apply there, return here and mark Applied with remarks/reminder.

## Deploy

Upload to GitHub repo root:

```text
app.py
requirements.txt
README.md
runner.py
sample_jobs.xlsx
password_vault_template.xlsx
```

Streamlit Cloud main file path:

```text
app.py
```

Local runner:

```bash
pip install playwright rapidfuzz
playwright install chromium
python runner.py
```

## Safety

Captcha, OTP and login are never bypassed. Manual review is recommended. Keep profile and remarks truthful.
