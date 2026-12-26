"""
runner.py v2 - Local Playwright job application runner
Modes:
  visible : browser opens, user solves login/captcha/OTP, manual review (recommended)
  headless: no browser window. Only sensible for direct ATS forms (Greenhouse/Lever/Ashby).
            If login/captcha/OTP/validation appears, job is marked Needs Manual. No bypass.
  hybrid  : headless first for eligible direct ATS jobs, visible fallback if blocked.
            Login portals (LinkedIn/Naukri/Indeed/Workday) always run visible.

Setup: pip install playwright rapidfuzz && playwright install chromium
Run:   python runner.py        (queue.json must be in same folder)
"""
import csv, json, os, random, re, sys, time
from datetime import datetime
from urllib.parse import urlparse, urlunparse

SENSITIVE = ["password", "otp", "one-time", "captcha", "aadhaar", "aadhar",
             "pan card", "bank", "account number", "cvv", "date of birth"]
HEADLESS_OK = {"Greenhouse", "Lever", "Ashby", "Workable", "SmartRecruiters"}
VISIBLE_ONLY = {"LinkedIn", "Naukri", "Indeed", "Workday", "Foundit", "Shine",
                "Wellfound", "Instahyre"}

class NeedsManual(Exception):
    pass

def log(msg):
    line = f"[{datetime.now():%H:%M:%S}] {msg}"
    print(line, flush=True)
    try:
        with open("runner.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

def direct_apply_url(url):
    """Legitimate direct application-form URL for known ATS platforms."""
    u = (url or "").strip()
    if not u:
        return u
    p = urlparse(u)
    host, path = p.netloc.lower(), p.path.rstrip("/")
    if "lever.co" in host and not path.endswith("/apply"):
        path += "/apply"
    elif "ashbyhq.com" in host and not path.endswith("/application"):
        path += "/application"
    elif "workable.com" in host and "/j/" in path and not path.endswith("/apply"):
        path += "/apply"
    elif "greenhouse.io" in host:
        return urlunparse(p._replace(fragment="app"))
    return urlunparse(p._replace(path=path))

def headless_eligible(job):
    portal = job.get("portal", "")
    if portal in HEADLESS_OK:
        return True, f"{portal} direct form, usually no login"
    if portal in VISIBLE_ONLY:
        return False, f"{portal} needs your logged-in session"
    return False, "Unknown company site, visible is safer"

def sanitize(name):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(name))[:40].strip("_") or "job"

def build_rules(P, A):
    first = (P.get("full_name", "").split(" ") or [""])[0]
    last = " ".join(P.get("full_name", "").split(" ")[1:])
    return [
        (["first name", "given name"], first),
        (["last name", "surname", "family name"], last),
        (["full name", "your name", "candidate name", "name"], P.get("full_name", "")),
        (["email"], P.get("email", "")),
        (["phone", "mobile", "contact number", "whatsapp"], P.get("phone", "")),
        (["linkedin"], P.get("linkedin", "")),
        (["github"], P.get("github", "")),
        (["portfolio", "website", "personal site"], P.get("portfolio", "")),
        (["current company", "present employer", "employer"], P.get("current_company", "")),
        (["current role", "current title", "designation", "job title"], P.get("current_role", "")),
        (["years of experience", "total experience", "experience"], P.get("experience_years", "")),
        (["current ctc", "current salary", "present ctc"], P.get("current_ctc", "")),
        (["expected ctc", "expected salary"], P.get("expected_ctc", "")),
        (["notice period", "notice", "joining time"], P.get("notice_period", "")),
        (["current location", "location", "city"], P.get("location", "")),
        (["state"], P.get("state", "")), (["country"], P.get("country", "")),
        (["pincode", "pin code", "postal", "zip"], P.get("pincode", "")),
        (["education", "qualification", "degree"], P.get("highest_education", "")),
        (["work authorization", "authorised to work", "authorized to work"],
         P.get("work_authorization", "") or A.get("authorization_answer", "")),
        (["relocate", "relocation"], A.get("relocation_answer", "") or P.get("willing_relocate", "")),
        (["why do you want", "why us", "why company", "why join"], A.get("why_company", "")),
        (["why this role", "why role", "why are you interested"], A.get("why_role", "")),
        (["strength"], A.get("strengths", "")),
        (["weakness", "area of improvement"], A.get("weakness", "")),
        (["about yourself", "summary", "cover letter", "additional information"], A.get("about_me", "")),
    ]

def match_value(label, rules):
    lab = " " + (label or "").lower() + " "
    if any(s in lab for s in SENSITIVE):
        return None
    # longest keyword first so 'first name' beats 'name'
    best, best_len = None, 0
    for keys, val in rules:
        if not val:
            continue
        for k in keys:
            if k in lab and len(k) > best_len:
                best, best_len = val, len(k)
    return best

def element_label(el):
    try:
        return el.evaluate("""e => {
          const bits = [e.name, e.id, e.placeholder, e.title, e.type,
                        e.getAttribute('aria-label'), e.getAttribute('autocomplete')];
          if (e.id) { const l = document.querySelector(`label[for="${CSS.escape(e.id)}"]`);
                      if (l) bits.push(l.innerText); }
          const lb = e.getAttribute('aria-labelledby');
          if (lb) lb.split(' ').forEach(id => { const n = document.getElementById(id);
                                               if (n) bits.push(n.innerText); });
          const wrap = e.closest('label'); if (wrap) bits.push(wrap.innerText);
          const fs = e.closest('fieldset');
          if (fs) { const lg = fs.querySelector('legend'); if (lg) bits.push(lg.innerText); }
          return bits.filter(Boolean).join(' ').toLowerCase();
        }""")
    except Exception:
        try:
            return " ".join(str(el.get_attribute(a) or "") for a in
                            ["name", "id", "placeholder", "aria-label", "autocomplete", "type"]).lower()
        except Exception:
            return ""

def usable(el):
    try:
        return el.is_visible() and el.is_enabled()
    except Exception:
        return False

def numeric_only(v):
    m = re.search(r"[\d.]+", str(v).replace(",", ""))
    return m.group(0) if m else str(v)

def fill_element(el, value):
    typ = (el.get_attribute("type") or "").lower()
    if typ == "number":
        value = numeric_only(value)
    el.scroll_into_view_if_needed(timeout=3000)
    try:
        el.fill(str(value), timeout=4000)
    except Exception:
        el.click(timeout=3000)
        el.press_sequentially(str(value), delay=25)
    try:  # React/Angular controlled inputs need real events
        el.evaluate("""e => { e.dispatchEvent(new Event('input', {bubbles:true}));
                              e.dispatchEvent(new Event('change', {bubbles:true}));
                              e.dispatchEvent(new Event('blur', {bubbles:true})); }""")
    except Exception:
        pass

def option_match(options, value):
    v = str(value).strip().lower()
    for i, o in enumerate(options):
        if o.strip().lower() == v:
            return i
    for i, o in enumerate(options):
        if v and (v in o.strip().lower() or o.strip().lower() in v):
            return i
    return None

def fill_root(root, P, A, rules, stats):
    # text-like inputs + textareas (Playwright locators pierce shadow DOM)
    for el in root.locator("input, textarea").all():
        try:
            if not usable(el):
                continue
            typ = (el.get_attribute("type") or "text").lower()
            lab = element_label(el)
            if typ in ["hidden", "submit", "button", "image", "reset"]:
                continue
            if any(s in lab for s in SENSITIVE):
                continue
            if typ == "file":
                rp = P.get("resume_local_path", "")
                if rp and os.path.exists(rp):
                    el.set_input_files(rp)
                    stats["resume"] += 1
                continue
            if typ in ["checkbox", "radio"]:
                handle_choice(el, lab, P, stats)
                continue
            if el.input_value(timeout=1000).strip():
                continue  # never overwrite prefilled data
            val = match_value(lab, rules)
            if val:
                fill_element(el, val)
                stats["filled"] += 1
        except Exception:
            stats["errors"] += 1
    # native dropdowns
    for sel in root.locator("select").all():
        try:
            if not usable(sel):
                continue
            val = match_value(element_label(sel), rules)
            if not val:
                continue
            opts = sel.evaluate("e => Array.from(e.options).map(o => o.text)")
            idx = option_match(opts, val)
            if idx is not None and idx > 0:
                sel.select_option(index=idx)
                stats["filled"] += 1
        except Exception:
            stats["errors"] += 1
    # custom dropdowns (conservative: combobox role only)
    for box in root.locator("[role='combobox']").all():
        try:
            if not usable(box):
                continue
            val = match_value(element_label(box), rules)
            if not val:
                continue
            box.click(timeout=3000)
            root.page.wait_for_timeout(700) if hasattr(root, "page") else None
            opts = root.locator("[role='option']").all()
            texts = [(o.inner_text(timeout=1000) if usable(o) else "") for o in opts]
            idx = option_match(texts, val)
            if idx is not None:
                opts[idx].click(timeout=3000)
                stats["filled"] += 1
            else:
                root.keyboard.press("Escape") if hasattr(root, "keyboard") else None
        except Exception:
            stats["errors"] += 1

def handle_choice(el, lab, P, stats):
    """Radio/checkbox rules. Demographic questions are always skipped."""
    if any(x in lab for x in ["gender", "race", "ethnicity", "veteran", "disability", "religion"]):
        return
    want = None
    if any(x in lab for x in ["agree", "consent", "privacy", "terms"]):
        want = "yes"
    elif "relocat" in lab:
        want = str(P.get("willing_relocate", "")).lower()
    elif any(x in lab for x in ["authorised", "authorized", "eligible to work", "work permit"]):
        want = str(P.get("authorized_to_work", "")).lower()
    elif "immediate" in lab:
        want = str(P.get("immediate_joiner", "")).lower()
    if want in ["yes", "true"] and "yes" in lab:
        el.check(timeout=3000); stats["filled"] += 1
    elif want in ["no", "false"] and re.search(r"\bno\b", lab):
        el.check(timeout=3000); stats["filled"] += 1
    elif want == "yes" and (el.get_attribute("type") or "") == "checkbox":
        el.check(timeout=3000); stats["filled"] += 1

def page_text(page):
    try:
        return page.inner_text("body", timeout=4000).lower()
    except Exception:
        return ""

def detect_blocker(page):
    """Returns 'captcha' / 'otp' / 'login' / None. Detection only, never bypass."""
    try:
        for fr in page.frames:
            u = (fr.url or "").lower()
            if any(x in u for x in ["recaptcha", "hcaptcha", "turnstile", "captcha"]):
                return "captcha"
    except Exception:
        pass
    txt = page_text(page)
    if any(x in txt for x in ["verify you are human", "i am not a robot",
                              "complete the captcha", "security check"]):
        return "captcha"
    try:
        if page.locator("input[autocomplete='one-time-code']").count() > 0:
            return "otp"
        pw = page.locator("input[type='password']")
        if pw.count() > 0 and pw.first.is_visible():
            return "login"
    except Exception:
        pass
    if any(x in txt for x in ["enter otp", "one-time password", "verification code sent"]):
        return "otp"
    if "/login" in page.url.lower() or "signin" in page.url.lower():
        return "login"
    return None

def handle_blocker(page, headless):
    b = detect_blocker(page)
    if not b:
        return
    if headless:
        raise NeedsManual(f"{b} needs a human, headless cannot continue")
    prompts = {"captcha": "CAPTCHA: solve it in the browser, then press Enter here...",
               "otp": "OTP: enter it in the browser, then press Enter here...",
               "login": "LOGIN: login in the browser, then press Enter here..."}
    input(f"\n>>> {prompts[b]}")

def click_by_text(page, texts, timeout=1200):
    for t in texts:
        for role in ["button", "link"]:
            try:
                loc = page.get_by_role(role, name=re.compile(rf"^{re.escape(t)}$", re.I)).first
                if loc.is_visible(timeout=timeout):
                    loc.click(timeout=4000)
                    return t
            except Exception:
                continue
    return None

def screenshot(page, name):
    os.makedirs("screenshots", exist_ok=True)
    path = f"screenshots/{sanitize(name)}.png"
    try:
        page.screenshot(path=path, full_page=True)
    except Exception:
        try:
            page.screenshot(path=path)
        except Exception:
            return ""
    return path

def process(page, ctx, job, P, A, S, headless):
    rules = build_rules(P, A)
    stats = {"filled": 0, "resume": 0, "errors": 0}
    url = job.get("apply_link") or direct_apply_url(job["link"])
    try:
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
    except Exception:
        page.goto(job["link"], timeout=60000, wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    handle_blocker(page, headless)
    # Apply button, with new-tab handling
    before = len(ctx.pages)
    if click_by_text(page, ["Apply Now", "Easy Apply", "Apply", "Start Application",
                            "Apply for this job"]):
        page.wait_for_timeout(2500)
        if len(ctx.pages) > before:
            page = ctx.pages[-1]
            page.wait_for_timeout(1500)
        handle_blocker(page, headless)
    # Multi-step fill loop
    for step in range(1, int(S.get("max_steps", 6)) + 1):
        for root in [page] + [f for f in page.frames if f != page.main_frame]:
            try:
                fill_root(root, P, A, rules, stats)
            except Exception:
                stats["errors"] += 1
        handle_blocker(page, headless)
        shot = screenshot(page, f"{job['company']}_{job['role']}_step{step}")
        log(f"  step {step}: filled={stats['filled']} resume={stats['resume']} "
            f"errors={stats['errors']} shot={shot}")
        nxt = None
        for t in ["Next", "Continue", "Save and Continue", "Save & Continue"]:
            try:
                loc = page.get_by_role("button", name=re.compile(rf"^{re.escape(t)}$", re.I)).first
                if loc.is_visible(timeout=700):
                    nxt = loc
                    break
            except Exception:
                continue
        if nxt is None:
            break
        if S.get("dry_run"):
            if headless:
                return "Filled", f"dry-run headless, stopped at step {step}, {stats}"
            input(">>> DRY RUN: filled, not submitting. Press Enter to finish this job...")
            return "Filled", f"dry-run visible, step {step}, {stats}"
        if not S.get("auto_next", True):
            break
        nxt.click(timeout=4000)
        page.wait_for_timeout(2500)
        handle_blocker(page, headless)
        if any(x in page_text(page) for x in ["is required", "please fill", "invalid"]):
            if headless:
                raise NeedsManual("validation error on multi-step form")
            input(">>> Validation message shown. Fix highlighted fields, then press Enter...")
    if S.get("dry_run"):
        if not headless:
            input(">>> DRY RUN: review filled form, then press Enter...")
        return "Filled", f"dry-run, {stats}"
    if S.get("manual_review", True):
        if headless:
            return "Filled", f"headless filled, manual review pending, {stats}"
        ans = input(">>> Review form. Type SUBMIT to auto-click submit, "
                    "or press Enter after submitting yourself: ")
        if ans.strip().upper() != "SUBMIT":
            return "Applied", f"manual submit confirmed by user, {stats}"
    if not S.get("submit_enabled"):
        if headless:
            return "Filled", f"submit disabled in settings, {stats}"
        input(">>> Auto-submit is OFF. Submit yourself if correct, then press Enter...")
        return "Applied", f"manual submit, {stats}"
    clicked = click_by_text(page, ["Submit Application", "Send Application",
                                   "Submit", "Apply"], timeout=1500)
    if not clicked:
        if headless:
            raise NeedsManual("submit button not found")
        input(">>> Submit button not found. Submit yourself, then press Enter...")
        return "Applied", f"manual submit, {stats}"
    page.wait_for_timeout(3500)
    handle_blocker(page, headless)
    txt = page_text(page)
    if any(x in txt for x in ["application submitted", "thank you for applying",
                              "successfully applied", "application received",
                              "we have received your application"]):
        return "Applied", f"success message detected, {stats}"
    if any(x in txt for x in ["is required", "please fill", "invalid", "error"]):
        if headless:
            raise NeedsManual("validation error after submit click")
        input(">>> Possible validation error. Fix and submit, then press Enter...")
        return "Applied", f"user confirmed after validation, {stats}"
    return "Applied", f"submit clicked, no success text found, verify manually, {stats}"

def attempt(pw, job, P, A, S, headless):
    ctx = pw.chromium.launch_persistent_context(
        "browser_profile", headless=headless, slow_mo=0 if headless else 100,
        viewport={"width": 1366, "height": 900})
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        return process(page, ctx, job, P, A, S, headless)
    finally:
        try:
            ctx.close()
        except Exception:
            pass

def save_results(results):
    if not results:
        return
    with open("results.csv.tmp", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader(); w.writerows(results)
    os.replace("results.csv.tmp", "results.csv")

def main():
    if not os.path.exists("queue.json"):
        print("ERROR: queue.json not found. Download it from Streamlit Screen 4 "
              "and keep it in this same folder.")
        sys.exit(1)
    Q = json.load(open("queue.json", encoding="utf-8"))
    P, A, S = Q.get("profile", {}), Q.get("answers", {}), Q.get("settings", {})
    jobs = Q.get("jobs", [])
    mode = str(S.get("browser_mode", "visible")).lower()
    if mode not in ["visible", "headless", "hybrid"]:
        mode = "visible"
    if not P.get("full_name") or not P.get("email"):
        print("ERROR: profile name/email missing in queue.json. Fill Screen 2 first.")
        sys.exit(1)
    rp = P.get("resume_local_path", "")
    if rp and not os.path.exists(rp):
        print(f"WARNING: resume not found at '{rp}'. Forms will fill without resume upload.")
        if mode == "visible":
            input("Press Enter to continue anyway, or Ctrl+C to stop and fix path...")
    daily = int(S.get("daily_limit", 20))
    jobs = jobs[:daily]
    log(f"Mode={mode} jobs={len(jobs)} dry_run={S.get('dry_run')} "
        f"manual_review={S.get('manual_review')} submit={S.get('submit_enabled')}")
    if mode == "headless" and S.get("manual_review", True):
        log("NOTE: headless + manual review ON means fill only, no submit. "
            "Use hybrid, or turn manual review OFF for trusted direct ATS jobs.")
    from playwright.sync_api import sync_playwright
    results = []
    with sync_playwright() as pw:
        for i, job in enumerate(jobs, 1):
            ok, reason = headless_eligible(job)
            log(f"[{i}/{len(jobs)}] {job.get('company')} - {job.get('role')} "
                f"({job.get('portal')}) headless_ok={ok} ({reason})")
            status, detail = "Skipped", ""
            try:
                if mode == "visible":
                    status, detail = attempt(pw, job, P, A, S, headless=False)
                elif mode == "headless":
                    if not ok:
                        status, detail = "Needs Manual", f"visible only: {reason}"
                    else:
                        status, detail = attempt(pw, job, P, A, S, headless=True)
                else:  # hybrid
                    if ok:
                        try:
                            status, detail = attempt(pw, job, P, A, S, headless=True)
                            if status == "Filled" and not S.get("dry_run"):
                                log("  headless filled, opening visible for review/submit...")
                                status, detail = attempt(pw, job, P, A, S, headless=False)
                        except NeedsManual as e:
                            log(f"  headless blocked ({e}), opening visible...")
                            status, detail = attempt(pw, job, P, A, S, headless=False)
                    else:
                        status, detail = attempt(pw, job, P, A, S, headless=False)
            except NeedsManual as e:
                status, detail = "Needs Manual", str(e)
            except KeyboardInterrupt:
                log("Stopped by user. Saving results so far.")
                results.append({"link": job["link"], "company": job.get("company", ""),
                                "role": job.get("role", ""), "status": "Skipped",
                                "detail": "stopped by user",
                                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
                save_results(results)
                return
            except Exception as e:
                status, detail = "Skipped", f"error: {e}"
            log(f"  -> {status}: {detail}")
            results.append({"link": job["link"], "company": job.get("company", ""),
                            "role": job.get("role", ""), "status": status,
                            "detail": detail,
                            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            save_results(results)
            if i < len(jobs):
                time.sleep(random.uniform(float(S.get("delay_min", 15)),
                                          float(S.get("delay_max", 40))))
    log("Done. Import results.csv in Streamlit Screen 4.")

if __name__ == "__main__":
    main()
