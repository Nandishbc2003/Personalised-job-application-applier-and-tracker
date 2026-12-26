"""
Job Application Management System v3 - Streamlit + GitHub deployable
Tagline: Apply fast. Track smart. Follow up with confidence.

Architecture:
  Excel -> Streamlit dashboard -> localStorage persistence in user's browser
        -> queue.json -> local Playwright runner -> results.csv -> tracker
        -> Apply in Browser for login portals + temporary session login helper

Safety:
  - No database. Local storage stays in this browser/device until manual delete.
  - Session login credentials are never saved to localStorage; clear on Exit.
  - Password Vault is local-only and manually deletable. Browser localStorage
    is not encrypted, so use only if you accept that device-level risk.
  - Captcha/OTP/login are never bypassed.
"""
import io, os, re, json, zipfile, hashlib, html as html_lib, tempfile, uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse, urlunparse
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from streamlit.components.v1 import html as st_html
try:
    from rapidfuzz import fuzz
except Exception:
    fuzz = None

st.set_page_config(page_title="Job Application Management System v3", page_icon="💼", layout="wide")

COLS = ["id","company","role","link","apply_link","location","salary","deadline","jd","recruiter_email",
        "priority","category","portal","urgency","priority_score","ats_score","confidence","status",
        "notes","remarks","reminder_date","reminder_note","follow_up","applied_on","applied_datetime",
        "source_file","added_on","last_action"]
DUP_COLS = COLS + ["duplicate_reason","duplicate_of","detected_on","source_batch"]
STATUSES = ["Pending","Queued","Filled","Needs Manual","Applied","Interview","Offer","Rejected","Skipped"]
CATEGORIES = ["Accounting","Tax","Audit","FP&A / MIS","Banking","Finance Operations","ERP / Systems",
              "Data / BI","HR","Sales","IT","Operations","Other"]
SKILLS = ["python","sql","excel","power bi","tableau","tally","gst","tds","income tax","audit",
"accounting","sap","netsuite","oracle","java","javascript","react","node","aws","azure","docker",
"kubernetes","machine learning","data analysis","communication","sales","marketing","hr","recruitment",
"month end","reconciliation","accounts payable","accounts receivable","payroll","budgeting","forecasting"]
SENSITIVE = ["password","otp","captcha","aadhaar","aadhar","pan card","bank","account number","cvv","pin"]
PROFILE_FIELDS = ["full_name","email","phone","location","state","country","pincode","linkedin","github",
"portfolio","current_company","current_role","experience_years","current_ctc","expected_ctc","notice_period",
"work_authorization","authorized_to_work","willing_relocate","immediate_joiner","work_mode",
"highest_education","resume_local_path"]
ANSWER_FIELDS = ["why_company","why_role","strengths","weakness","about_me","relocation_answer","authorization_answer"]

FEATURES = [
"F01 Excel/CSV upload","F02 Column auto-mapping","F03 URL validation/normalisation","F04 Duplicate removal",
"F05 Portal detection","F06 Deadline urgency","F07 Priority scoring","F08 Blacklist companies",
"F09 Profile vault","F10 Profile JSON import/export","F11 Resume upload + text extraction","F12 Skill extraction",
"F13 Answer bank","F14 Document vault list","F15 Eligibility quick-check","F16 Sensitive-field guard",
"F17 ATS keyword score","F18 Missing-skills list","F19 Tailored cover letter","F20 Tailored summary",
"F21 Recruiter email draft","F22 Why-company/role draft","F23 Salary & notice formatter","F24 Resume file naming",
"F25 Queue builder","F26 Dry-run mode","F27 Fill-plan preview","F28 Local runner generator",
"F29 Auto-fill text fields (runner)","F30 Dropdown/radio/checkbox heuristics (runner)","F31 Resume upload to form (runner)",
"F32 Screenshot before submit (runner)","F33 Apply/Next/Submit click (runner)","F34 Rate-limit + random delay",
"F35 Captcha detection + pause","F36 OTP detection + pause","F37 Login-wall pause","F38 Manual-review gate",
"F39 Editable status tracker","F40 HTML/CSS/JS Kanban board","F41 Follow-up date (+7d)","F42 Notes & interview stage",
"F43 Funnel analytics","F44 Portal analytics","F45 Daily-limit counter","F46 Runner results import",
"F47 Formatted Excel export","F48 Audit log","F49 Full backup/restore","F50 Deploy-pack ZIP generator",
"F51 Fuzzy column mapping (RapidFuzz)","F52 Direct ATS apply-link builder","F53 Profile completeness gate",
"F54 Iframe + shadow-DOM form filling","F55 Label/autocomplete field mapping","F56 Custom dropdown handling",
"F57 Radio/checkbox answer rules","F58 Multi-step Next/Continue loop","F59 Popup new-tab handling",
"F60 Headless/Hybrid mode + success detection + health check",
"F61 Advanced dashboard with charts and confidence gauge","F62 Browser localStorage persistence with manual delete",
"F63 Accumulating uploads: 10 + 10 + 10 jobs","F64 Duplicate review section: move back or delete",
"F65 Temporary session login helper, cleared on exit","F66 Separate local Password Vault with template import/export",
"F67 Guided Match & Tailor with step cards","F68 Advanced Apply in Browser with next-job flow",
"F69 Advanced tracker: remarks, reminder, category, applied date-time","F70 Twenty Excel report types + all-in-one workbook",
"F71 Date-wise, month-wise, company-wise and category-wise analytics","F72 Smart Assist next-best-job and follow-up suggestions",
"F73 Thirty user configurations","F74 Animated decorative UI, loaders, cards and tagline",
"F75 Reminder centre, progress confidence and one-click status actions"]

SETTINGS_META = [
("theme","Theme","select",["Emerald Night","Royal Blue","Purple Pop","Sunset Warm"]),
("accent","Accent colour","select",["Teal","Blue","Purple","Orange","Green"]),
("animations","Animations ON","bool",None),("loaders","Animated loaders ON","bool",None),
("compact_cards","Compact cards","bool",None),("show_help_cards","Show help cards","bool",None),
("chart_palette","Chart palette","select",["Vivid","Ocean","Sunset","Forest"]),
("dashboard_density","Dashboard density","select",["Comfortable","Compact","Spacious"]),
("auto_save_local","Auto-save to browser local storage","bool",None),
("remember_password_vault","Remember Password Vault on this device","bool",None),
("session_credential_minutes","Session credential auto-clear minutes","slider",(5,120,30)),
("daily_limit","Daily application limit","slider",(1,100,20)),
("delay_min","Runner min delay seconds","slider",(5,120,15)),
("delay_max","Runner max delay seconds","slider",(10,300,40)),
("browser_mode","Default browser mode","select",["hybrid","visible","headless"]),
("dry_run_default","Dry-run default ON","bool",None),("manual_review_default","Manual review default ON","bool",None),
("auto_submit_default","Allow auto-submit default","bool",None),
("max_form_steps","Max form steps","slider",(1,12,6)),("auto_next","Auto-click Next/Continue","bool",None),
("duplicate_handling","Duplicate handling","select",["Move to Duplicate Section","Keep first only","Ask by review section"]),
("tracker_page_size","Tracker rows to show","slider",(10,200,50)),
("reminder_days","Default reminder after days","slider",(1,30,3)),
("follow_up_days","Follow-up after applied days","slider",(1,30,7)),
("export_include_remarks","Reports include remarks","bool",None),
("auto_category","Auto-detect job category","bool",None),
("ats_threshold","Good ATS threshold %","slider",(10,100,60)),
("deadline_warning_days","Deadline warning days","slider",(1,30,7)),
("confetti_on_applied","Confetti on Mark Applied","bool",None),
("smart_assist","Smart Assist suggestions ON","bool",None)]
SETTING_DEFAULTS = {k:(v[2] if t=="slider" else v[0] if t=="select" else True) for k,_,t,v in SETTINGS_META}
SETTING_DEFAULTS.update({"auto_submit_default":False,"compact_cards":False})

# ---------- State ----------
def empty_jobs(): return pd.DataFrame(columns=COLS)
def empty_dups(): return pd.DataFrame(columns=DUP_COLS)
def ensure_df(df, cols):
    if df is None: df=pd.DataFrame(columns=cols)
    df=df.copy()
    for c in cols:
        if c not in df.columns: df[c]=""
    return df[cols].fillna("").astype(str)
def init_state():
    ss=st.session_state
    ss.setdefault("jobs",empty_jobs()); ss.jobs=ensure_df(ss.jobs,COLS)
    ss.setdefault("duplicates",empty_dups()); ss.duplicates=ensure_df(ss.duplicates,DUP_COLS)
    prof={k:"" for k in PROFILE_FIELDS}; prof.update(ss.get("profile_data") or ss.get("profile") or {})
    ss["profile_data"]={k:str(prof.get(k,"") or "") for k in PROFILE_FIELDS}
    ans={k:"" for k in ANSWER_FIELDS}; ans.update(ss.get("answers") or {})
    ss["answers"]={k:str(ans.get(k,"") or "") for k in ANSWER_FIELDS}
    settings=dict(SETTING_DEFAULTS); settings.update(ss.get("settings") or {}); ss["settings"]=settings
    ss.setdefault("resume_text",""); ss.setdefault("resume_name",""); ss.setdefault("documents",[])
    ss.setdefault("audit",[]); ss.setdefault("blacklist",""); ss.setdefault("import_report",{})
    ss.setdefault("password_vault",[]); ss.setdefault("session_credentials",{})
    ss.setdefault("storage_checked",False); ss.setdefault("storage_status","Checking browser local storage...")
    ss.setdefault("pending_storage",{"command":"load","payload":None,"request_id":"initial-load"})
    ss.setdefault("last_saved_hash",""); ss.setdefault("selected_job_id","")
    ss.setdefault("upload_counter",0)
def audit(action):
    st.session_state.audit.append({"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"action":str(action)})
def snapshot():
    ss=st.session_state
    return {"version":"3.0","saved_at":datetime.now().isoformat(timespec="seconds"),
      "jobs":ss.jobs.to_dict("records"),"duplicates":ss.duplicates.to_dict("records"),
      "profile":ss.profile_data,"answers":ss.answers,"settings":ss.settings,"audit":ss.audit[-500:],
      "blacklist":ss.blacklist,"resume_text":ss.resume_text,"resume_name":ss.resume_name,
      "documents":ss.documents,
      "password_vault":ss.password_vault if ss.settings.get("remember_password_vault") else []}
def snapshot_hash(snap=None):
    data=dict(snap or snapshot()); data.pop("saved_at",None)
    return hashlib.sha256(json.dumps(data,sort_keys=True,default=str).encode()).hexdigest()
def restore_snapshot(data):
    if not isinstance(data,dict): return False
    ss=st.session_state
    ss.jobs=ensure_df(pd.DataFrame(data.get("jobs",[])),COLS)
    ss.duplicates=ensure_df(pd.DataFrame(data.get("duplicates",[])),DUP_COLS)
    prof={k:"" for k in PROFILE_FIELDS}; prof.update(data.get("profile") or {})
    ss.profile_data={k:str(prof.get(k,"") or "") for k in PROFILE_FIELDS}
    ans={k:"" for k in ANSWER_FIELDS}; ans.update(data.get("answers") or {})
    ss.answers={k:str(ans.get(k,"") or "") for k in ANSWER_FIELDS}
    settings=dict(SETTING_DEFAULTS); settings.update(data.get("settings") or {}); ss.settings=settings
    ss.audit=data.get("audit",[]) or []; ss.blacklist=data.get("blacklist","") or ""
    ss.resume_text=data.get("resume_text","") or ""; ss.resume_name=data.get("resume_name","") or ""
    ss.documents=data.get("documents",[]) or []; ss.password_vault=data.get("password_vault",[]) or []
    for k,v in ss.profile_data.items(): ss["profile_field_"+k]=v
    for k,v in ss.answers.items(): ss["answer_"+k]=v
    for k,v in ss.settings.items(): ss["set_"+k]=v
    ss.last_saved_hash=snapshot_hash(); return True

_STORAGE_COMP=None
def storage_component():
    global _STORAGE_COMP
    if _STORAGE_COMP is not None: return _STORAGE_COMP
    folder=Path(tempfile.gettempdir())/"job_applier_v3_storage"; folder.mkdir(parents=True,exist_ok=True)
    index=folder/"index.html"
    html_text="""<!doctype html><html><body><script>
function send(type,data){window.parent.postMessage(Object.assign({isStreamlitMessage:true,type:type},data||{}),"*");}
function setValue(v){send("streamlit:setComponentValue",{value:v});}
window.addEventListener("message",function(e){
 if(!e.data || e.data.type!=="streamlit:render") return;
 var a=e.data.args||{}; var key="job_applier_v3_state";
 var result={action:a.command,request_id:a.request_id,time:new Date().toISOString()};
 try{
  if(a.command==="load"){var raw=localStorage.getItem(key); result.data=raw?JSON.parse(raw):null;}
  else if(a.command==="save"){localStorage.setItem(key,JSON.stringify(a.payload)); result.saved=true;}
  else if(a.command==="delete"){localStorage.removeItem(key); result.deleted=true;}
  else if(a.command==="status"){var v=localStorage.getItem(key); result.exists=!!v; result.size=v?v.length:0;}
 }catch(err){result.error=String(err);}
 setValue(result); send("streamlit:setFrameHeight",{height:0});
});
send("streamlit:componentReady",{apiVersion:1}); send("streamlit:setFrameHeight",{height:0});
</script></body></html>"""
    if (not index.exists()) or index.read_text(encoding="utf-8")!=html_text:
        index.write_text(html_text,encoding="utf-8")
    _STORAGE_COMP=components.declare_component("job_applier_v3_storage",path=str(folder))
    return _STORAGE_COMP
def process_storage():
    ss=st.session_state; pending=ss.get("pending_storage") or {"command":"idle","payload":None,"request_id":"idle"}
    try:
        val=storage_component()(command=pending.get("command","idle"),payload=pending.get("payload"),
            request_id=pending.get("request_id","idle"),key="local_storage_bridge",default=None)
    except Exception as e:
        ss.storage_checked=True; ss.storage_status=f"Local storage bridge unavailable: {e}"; ss.pending_storage=None; return
    if isinstance(val,dict) and val.get("request_id")==pending.get("request_id") and pending.get("command")!="idle":
        action=val.get("action")
        if val.get("error"):
            ss.storage_status="Local storage error: "+str(val.get("error"))
        elif action=="load":
            if val.get("data") and restore_snapshot(val.get("data")):
                ss.storage_status=f"Restored from this browser local storage · {len(ss.jobs)} jobs · {len(ss.duplicates)} duplicates"
            else:
                ss.storage_status="No saved local data yet. Auto-save will create it in this browser."
            ss.storage_checked=True
        elif action=="save":
            ss.last_saved_hash=pending.get("request_id",""); ss.storage_checked=True
            ss.storage_status="Saved in this browser local storage at "+datetime.now().strftime("%H:%M:%S")
        elif action=="delete":
            ss.last_saved_hash=""; ss.storage_checked=True; ss.storage_status="Browser local storage deleted manually."
        ss.pending_storage=None
def queue_storage(command,payload=None,request_id=None):
    st.session_state.pending_storage={"command":command,"payload":payload,
        "request_id":request_id or (command+"-"+uuid.uuid4().hex[:10])}
def maybe_autosave():
    ss=st.session_state
    if (not ss.storage_checked) or ss.get("pending_storage"): return
    if not ss.settings.get("auto_save_local"): return
    snap=snapshot(); h=snapshot_hash(snap)
    if h!=ss.last_saved_hash:
        queue_storage("save",snap,h); st.rerun()
def purge_expired_session_credentials():
    ss=st.session_state; minutes=int(ss.settings.get("session_credential_minutes",30)); now=datetime.now()
    for k in list(ss.session_credentials.keys()):
        try:
            created=datetime.fromisoformat(ss.session_credentials[k].get("created_at",""))
            if now-created>timedelta(minutes=minutes): del ss.session_credentials[k]
        except Exception: pass

# ---------- Job helpers ----------
def norm_url(u):
    u=str(u or "").strip()
    if not u or u.lower() in ["nan","none","nat"]: return ""
    if not u.startswith(("http://","https://")): u="https://"+u
    return u
def portal_of(u):
    h=urlparse(u).netloc.lower()
    for k,v in [("linkedin","LinkedIn"),("indeed","Indeed"),("naukri","Naukri"),("greenhouse","Greenhouse"),
      ("lever.co","Lever"),("workday","Workday"),("ashbyhq","Ashby"),("smartrecruiters","SmartRecruiters"),
      ("foundit","Foundit"),("shine","Shine"),("wellfound","Wellfound"),("instahyre","Instahyre"),("workable","Workable")]:
        if k in h: return v
    return "Company Site" if h else "Unknown"
def direct_apply_url(url):
    u=norm_url(url)
    if not u: return u
    p=urlparse(u); host,path=p.netloc.lower(),p.path.rstrip("/")
    if "lever.co" in host and not path.endswith("/apply"): path+="/apply"
    elif "ashbyhq.com" in host and not path.endswith("/application"): path+="/application"
    elif "workable.com" in host and "/j/" in path and not path.endswith("/apply"): path+="/apply"
    elif "greenhouse.io" in host: return urlunparse(p._replace(fragment="app"))
    return urlunparse(p._replace(path=path))
SYN={"company":["company","company name","organisation","organization","employer"],
"role":["role","title","job title","position","designation"],"link":["link","url","job link","job url","posting link","apply link"],
"apply_link":["direct apply link","direct link","application link"],"location":["location","city","place"],
"salary":["salary","ctc","package","pay"],"deadline":["deadline","last date","apply by","closing date"],
"jd":["jd","description","job description","details"],"recruiter_email":["recruiter email","hr email"],
"priority":["priority","preference"],"category":["category","job category","department","function"],
"status":["status","stage"],"notes":["notes","note"],"remarks":["remarks","remark","my remarks","comment","comments"],
"reminder_date":["reminder date","reminder","remind on"],"reminder_note":["reminder note","reminder remarks"],
"follow_up":["follow up","follow-up","followup date"],"applied_on":["applied on","applied date","application date"],
"applied_datetime":["applied datetime","applied date time","applied time"]}
def _norm_col(c): return re.sub(r"[^a-z0-9]+"," ",str(c).strip().lower()).strip()
def map_columns(df):
    if df is None or len(df.columns)==0: return pd.DataFrame(columns=COLS)
    out=pd.DataFrame(index=range(len(df))); used=set()
    targets=["apply_link","link"]+[c for c in COLS if c not in ["apply_link","link"]]
    for target in targets:
        syns=[_norm_col(s) for s in SYN.get(target,[target])]; exact=[]; fuzzy=[]
        for pos,col in enumerate(df.columns):
            if pos in used: continue
            nc=_norm_col(col)
            if nc in syns: exact.append(pos)
            elif fuzz is not None and max([fuzz.ratio(nc,s) for s in syns] or [0])>=92: fuzzy.append(pos)
        series=pd.Series([""]*len(df),dtype=object)
        for pos in (exact or fuzzy):
            vals=df.iloc[:,pos].fillna("").astype(str).str.strip().replace({"nan":"","None":"","NaT":""})
            series=series.where(series!="",vals.values); used.add(pos)
        out[target]=series.values
    return ensure_df(out,COLS)
def extract_skills(text):
    t=(text or "").lower(); return [s for s in SKILLS if s in t]
def ats_score(my_skills,jd):
    jd_skills=extract_skills(jd)
    if not jd_skills: return 0,[]
    hit=[s for s in jd_skills if s in my_skills]
    return round(100*len(hit)/len(jd_skills)),[s for s in jd_skills if s not in my_skills]
def detect_category(role,jd,existing=""):
    if existing and existing in CATEGORIES: return existing
    text=(str(role)+" "+str(jd)).lower()
    rules=[("Tax",["gst","tds","income tax","taxation","vat"]),("Audit",["audit","assurance","internal control"]),
      ("FP&A / MIS",["fp&a","mis","budget","forecast","financial planning","variance"]),
      ("Banking",["bank","credit","loan","kyc","treasury"]),("ERP / Systems",["sap","netsuite","oracle","erp","tally"]),
      ("Data / BI",["power bi","tableau","sql","data analyst","dashboard"]),
      ("Accounting",["accountant","accounting","ledger","payable","receivable","month end","reconciliation"]),
      ("Finance Operations",["finance executive","finance associate","billing","payroll","collections"]),
      ("HR",["human resource","recruiter","talent acquisition"]),("Sales",["sales","business development"]),
      ("IT",["developer","engineer","software","java","python"]),("Operations",["operations","supply chain","logistics"])]
    for cat,words in rules:
        if any(w in text for w in words): return cat
    return existing or "Other"
def normalize_status(s):
    x=str(s or "").strip().lower().replace("_"," ").replace("-"," ")
    mapping={"":"Pending","not applied":"Pending","pending":"Pending","queued":"Queued","filled":"Filled",
      "needs manual":"Needs Manual","manual":"Needs Manual","applied":"Applied","interview":"Interview",
      "offer":"Offer","rejected":"Rejected","skipped":"Skipped"}
    return mapping.get(x,str(s).title() if str(s).title() in STATUSES else "Pending")
def profile_completeness(p):
    required=["full_name","email","phone","location","linkedin","current_role","experience_years",
              "expected_ctc","notice_period","resume_local_path"]
    missing=[k for k in required if not str(p.get(k,"")).strip()]
    return round(100*(len(required)-len(missing))/len(required)),missing
def validate_profile(p):
    errors=[]
    if p.get("email") and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$",p["email"]): errors.append("Email format looks invalid")
    if p.get("phone") and len(re.sub(r"\D","",p["phone"]))<10: errors.append("Phone should have at least 10 digits")
    if p.get("linkedin") and "linkedin.com" not in p["linkedin"]: errors.append("LinkedIn field does not contain linkedin.com")
    return errors
def enrich(df,source_file=""):
    df=ensure_df(df,COLS)
    for c in COLS: df[c]=df[c].str.strip().replace({"nan":"","None":"","NaT":""})
    df["link"]=df["link"].apply(norm_url)
    df=df[df["link"].apply(lambda u:"." in urlparse(u).netloc)].copy()
    df["apply_link"]=[norm_url(a) if a else direct_apply_url(l) for a,l in zip(df["apply_link"],df["link"])]
    df["portal"]=df["link"].apply(portal_of)
    settings=st.session_state.get("settings",SETTING_DEFAULTS) if hasattr(st,"session_state") else SETTING_DEFAULTS
    warn=int(settings.get("deadline_warning_days",7))
    def urgency(d):
        try:
            days=(pd.to_datetime(d,dayfirst=True).date()-date.today()).days
            return "🔴 Overdue" if days<0 else "🟠 ≤3 days" if days<=3 else f"🟡 ≤{warn} days" if days<=warn else "🟢 Open"
        except Exception: return "⚪ No date"
    df["urgency"]=df["deadline"].apply(urgency)
    if settings.get("auto_category",True):
        df["category"]=[detect_category(r,j,c) for r,j,c in zip(df["role"],df["jd"],df["category"])]
    else:
        df["category"]=df["category"].replace("","Other")
    resume_text=st.session_state.get("resume_text","") if hasattr(st,"session_state") else ""
    skills=extract_skills(resume_text)
    df["ats_score"]=[str(ats_score(skills,j)[0] if j else 0) for j in df["jd"]]
    def pscore(r):
        s=35
        if "≤3" in r["urgency"] or "Overdue" in r["urgency"]: s+=25
        elif "≤" in r["urgency"]: s+=15
        if str(r["priority"]).lower() in ["high","1","p1"]: s+=25
        elif str(r["priority"]).lower() in ["medium","2","p2"]: s+=10
        if r["recruiter_email"]: s+=5
        s+=round(int(float(r["ats_score"] or 0))*0.10)
        return str(int(min(s,100)))
    df["priority_score"]=df.apply(pscore,axis=1) if len(df) else []
    pct,_=profile_completeness(st.session_state.get("profile_data",{})) if hasattr(st,"session_state") else (0,[])
    df["confidence"]=[str(int(min(100,round(int(float(a or 0))*0.45+int(float(p or 0))*0.35+pct*0.20))))
                      for a,p in zip(df["ats_score"],df["priority_score"])]
    df["status"]=df["status"].apply(normalize_status)
    df["priority"]=df["priority"].replace("","Medium")
    df["source_file"]=df["source_file"].replace("",source_file)
    df["added_on"]=df["added_on"].replace("",str(date.today()))
    df["id"]=[x if x else uuid.uuid4().hex[:12] for x in df["id"]]
    return df.reset_index(drop=True)
def job_key(row):
    link=norm_url(row.get("link","")).lower().rstrip("/")
    if link: return "link:"+link.split("#")[0]
    return "job:"+"|".join(re.sub(r"[^a-z0-9]","",str(row.get(k,"")).lower()) for k in ["company","role","location"])
def import_jobs(raw_df,source_file):
    ss=st.session_state; batch=enrich(map_columns(raw_df),source_file)
    existing={job_key(r):r for _,r in ss.jobs.iterrows()}; seen=set(); new_rows=[]; dup_rows=[]
    blacklist=[x.strip().lower() for x in ss.blacklist.split(",") if x.strip()]
    batch_id=datetime.now().strftime("%Y%m%d%H%M%S")
    for _,row in batch.iterrows():
        r=row.to_dict(); key=job_key(r)
        reason=""
        if r["company"].lower() in blacklist: reason="Blacklisted company"
        elif key in existing: reason="Already exists in Jobs"
        elif key in seen: reason="Duplicate inside uploaded file"
        if reason:
            d=dict(r); d.update({"duplicate_reason":reason,"duplicate_of":existing.get(key,{}).get("id","") if key in existing else "",
                "detected_on":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"source_batch":batch_id})
            dup_rows.append(d)
        else:
            new_rows.append(r); seen.add(key); existing[key]=r
    if new_rows: ss.jobs=pd.concat([ss.jobs,pd.DataFrame(new_rows)],ignore_index=True)
    if dup_rows and ss.settings.get("duplicate_handling")!="Keep first only":
        ss.duplicates=pd.concat([ss.duplicates,ensure_df(pd.DataFrame(dup_rows),DUP_COLS)],ignore_index=True)
    ss.jobs=ensure_df(ss.jobs,COLS); ss.duplicates=ensure_df(ss.duplicates,DUP_COLS)
    ss.import_report={"source":source_file,"rows":len(raw_df),"valid":len(batch),"added":len(new_rows),"duplicates":len(dup_rows)}
    audit(f"Imported {source_file}: added {len(new_rows)}, duplicates {len(dup_rows)}")
    return len(new_rows),len(dup_rows),len(batch)

# ---------- UI, charts, Excel ----------
def apply_ui():
    s=st.session_state.settings
    themes={"Emerald Night":("#0b2a42","#0f766e"),"Royal Blue":("#102a5c","#2563eb"),
            "Purple Pop":("#2e1065","#9333ea"),"Sunset Warm":("#431407","#ea580c")}
    accents={"Teal":"#14b8a6","Blue":"#3b82f6","Purple":"#a855f7","Orange":"#f97316","Green":"#22c55e"}
    bg,bg2=themes.get(s.get("theme"),themes["Emerald Night"]); accent=accents.get(s.get("accent"),"#14b8a6")
    anim="animation:heroMove 10s ease infinite alternate, fadeUp .6s ease both;" if s.get("animations") else ""
    loader="animation:loadSlide 2.2s ease-in-out infinite;" if s.get("loaders") else ""
    pad="10px" if s.get("compact_cards") else "16px"
    st.markdown(f"""
<style>
.block-container{{padding-top:1rem;max-width:1320px}}
.hero{{position:relative;overflow:hidden;background:linear-gradient(135deg,{bg},{bg2});background-size:180% 180%;
 color:white;padding:24px 28px;border-radius:20px;margin-bottom:14px;{anim}}}
.hero h1{{margin:0;font-size:32px}}.hero p{{opacity:.94;margin:6px 0 0;font-size:16px}}
.hero .tag{{font-weight:800;color:#fef08a}}.orb{{position:absolute;border-radius:50%;background:rgba(255,255,255,.16);
 width:150px;height:150px;right:-35px;top:-55px}}.orb2{{width:90px;height:90px;right:110px;top:70px}}
.loaderbar{{height:6px;background:rgba(255,255,255,.25);border-radius:99px;overflow:hidden;margin-top:16px}}
.loaderbar div{{height:100%;width:38%;background:{accent};border-radius:99px;{loader}}}
@keyframes heroMove{{from{{background-position:0% 50%}}to{{background-position:100% 50%}}}}
@keyframes loadSlide{{0%{{transform:translateX(-110%)}}55%{{transform:translateX(180%)}}100%{{transform:translateX(280%)}}}}
@keyframes fadeUp{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}
.card{{background:white;border:1px solid #e2e8f0;border-radius:16px;padding:{pad};margin:6px 0;
 box-shadow:0 6px 18px rgba(15,23,42,.06);transition:.25s}}.card:hover{{transform:translateY(-3px);
 box-shadow:0 12px 26px rgba(15,23,42,.12);border-color:{accent}}}
.card h3{{margin:0 0 6px}}.small{{color:#64748b;font-size:13px}}.pill{{display:inline-block;padding:4px 10px;
 border-radius:99px;background:#ecfeff;color:#155e75;font-weight:700;font-size:12px;margin:2px}}
div[data-testid="stMetric"]{{background:#f8fafc;border:1px solid #e2e8f0;padding:12px;border-radius:14px}}
.stButton button,.stDownloadButton button,.stLinkButton a{{border-radius:12px!important;font-weight:700!important}}
</style>
<div class="hero"><div class="orb"></div><div class="orb orb2"></div>
<h1>💼 Job Application Management System v3</h1>
<p><span class="tag">Apply fast. Track smart. Follow up with confidence.</span></p>
<p>📥 Excel → 🎯 Match → 📋 Queue → 🤖 Hybrid Apply → 🛡 Manual Gate → 📊 Track & Report</p>
<div class="loaderbar"><div></div></div></div>""",unsafe_allow_html=True)
def card(title,body,icon="✨"):
    st.markdown(f'<div class="card"><h3>{icon} {html_lib.escape(title)}</h3><div>{body}</div></div>',unsafe_allow_html=True)
def help_cards():
    if not st.session_state.settings.get("show_help_cards"): return
    c1,c2,c3=st.columns(3)
    with c1: card("What is useful?","Upload jobs once, keep adding Excel files, duplicates go to review section, tracker remembers remarks and reminders.","🧭")
    with c2: card("What should I do now?","Check Dashboard → clear reminders → apply next best job → mark applied with remarks → export report when anyone asks.","✅")
    with c3: card("Login portals","Open link, login in that tab, return here and mark applied. Session credentials clear on Exit.","🔐")
def palette():
    return {"Vivid":["#14b8a6","#3b82f6","#a855f7","#f97316","#22c55e","#eab308"],
      "Ocean":["#0ea5e9","#2563eb","#14b8a6","#06b6d4","#6366f1"],
      "Sunset":["#f97316","#ef4444","#eab308","#ec4899","#8b5cf6"],
      "Forest":["#16a34a","#65a30d","#0f766e","#84cc16","#ca8a04"]}.get(st.session_state.settings.get("chart_palette"),[])
def chart_bar(df,col,title):
    if df.empty or col not in df: st.info(f"No data for {title}"); return
    counts=df[col].replace("","Unknown").value_counts().reset_index(); counts.columns=[col,"Jobs"]
    try:
        import plotly.express as px
        fig=px.bar(counts,x=col,y="Jobs",color=col,color_discrete_sequence=palette(),title=title,text="Jobs")
        fig.update_layout(showlegend=False,height=340,margin=dict(l=10,r=10,t=45,b=10)); st.plotly_chart(fig,use_container_width=True)
    except Exception: st.bar_chart(counts.set_index(col))
def chart_donut(df,col,title):
    if df.empty or col not in df: st.info(f"No data for {title}"); return
    counts=df[col].replace("","Unknown").value_counts().reset_index(); counts.columns=[col,"Jobs"]
    try:
        import plotly.express as px
        fig=px.pie(counts,names=col,values="Jobs",hole=.48,color_discrete_sequence=palette(),title=title)
        fig.update_layout(height=340,margin=dict(l=10,r=10,t=45,b=10)); st.plotly_chart(fig,use_container_width=True)
    except Exception: st.dataframe(counts,use_container_width=True)
def chart_timeline(df):
    applied=df[df["applied_on"]!=""].copy()
    if applied.empty: st.info("No applied dates yet. Mark jobs applied to build timeline."); return
    applied["month"]=applied["applied_on"].str[:7]
    counts=applied.groupby("month").size().reset_index(name="Applied")
    try:
        import plotly.express as px
        fig=px.line(counts,x="month",y="Applied",markers=True,title="Applied month-wise trend")
        fig.update_traces(line_color=palette()[0],marker_size=10); fig.update_layout(height=330)
        st.plotly_chart(fig,use_container_width=True)
    except Exception: st.line_chart(counts.set_index("month"))
def gauge(value,title):
    try:
        import plotly.graph_objects as go
        fig=go.Figure(go.Indicator(mode="gauge+number",value=float(value),title={"text":title},
          gauge={"axis":{"range":[0,100]},"bar":{"color":palette()[0]},"steps":[
          {"range":[0,40],"color":"#fee2e2"},{"range":[40,70],"color":"#fef3c7"},{"range":[70,100],"color":"#dcfce7"}]}))
        fig.update_layout(height=300,margin=dict(l=20,r=20,t=45,b=10)); st.plotly_chart(fig,use_container_width=True)
    except Exception: st.metric(title,f"{value}%")
def excel_bytes(sheets,title="Job Application Report"):
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine="openpyxl") as writer:
        info=pd.DataFrame([{"Report":title,"Generated":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
          "Note":"Filter columns to view date-wise, month-wise, company-wise, category-wise and status-wise progress."}])
        info.to_excel(writer,index=False,sheet_name="README")
        for name,df in sheets.items():
            safe=re.sub(r"[^A-Za-z0-9 _-]","",str(name))[:31] or "Sheet"
            out=df.copy() if isinstance(df,pd.DataFrame) else pd.DataFrame(df)
            if out.empty: out=pd.DataFrame([{"Message":"No records"}])
            out.to_excel(writer,index=False,sheet_name=safe)
            ws=writer.book[safe]; ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
            for col in ws.columns:
                letter=col[0].column_letter; width=min(42,max(12,max(len(str(c.value or "")) for c in col)+2))
                ws.column_dimensions[letter].width=width
            try:
                from openpyxl.styles import Font,PatternFill,Alignment
                for cell in ws[1]:
                    cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="0F766E")
                    cell.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
            except Exception: pass
    return buf.getvalue()
def report_df(df):
    out=df.copy()
    if not st.session_state.settings.get("export_include_remarks"):
        out=out.drop(columns=[c for c in ["remarks","reminder_note"] if c in out.columns])
    return out
def summary_by(df,col):
    if df.empty: return pd.DataFrame(columns=[col,"Jobs","Applied","Interview","Offer"])
    rows=[]
    for value,g in df.groupby(df[col].replace("","Unknown")):
        rows.append({col:value,"Jobs":len(g),"Applied":int((g["status"]=="Applied").sum()),
          "Interview":int((g["status"]=="Interview").sum()),"Offer":int((g["status"]=="Offer").sum()),
          "Pending":int((g["status"]=="Pending").sum()),"Needs Manual":int((g["status"]=="Needs Manual").sum())})
    return pd.DataFrame(rows).sort_values("Jobs",ascending=False)
def all_reports():
    df=st.session_state.jobs.copy(); dup=st.session_state.duplicates.copy()
    df["applied_month"]=df["applied_on"].str[:7]; df["added_month"]=df["added_on"].str[:7]
    today=str(date.today())
    reports={
      "01 All Jobs":report_df(df),"02 Applied Only":report_df(df[df["status"]=="Applied"]),
      "03 Pending":report_df(df[df["status"]=="Pending"]),"04 Queued":report_df(df[df["status"]=="Queued"]),
      "05 Needs Manual":report_df(df[df["status"]=="Needs Manual"]),
      "06 Interview Offer":report_df(df[df["status"].isin(["Interview","Offer"])]),
      "07 Rejected Skipped":report_df(df[df["status"].isin(["Rejected","Skipped"])]),
      "08 Date-wise Applied":summary_by(df[df["applied_on"]!=""],"applied_on"),
      "09 Month-wise Applied":summary_by(df[df["applied_month"]!=""],"applied_month"),
      "10 Company-wise":summary_by(df,"company"),"11 Category-wise":summary_by(df,"category"),
      "12 Portal-wise":summary_by(df,"portal"),"13 Status-wise":summary_by(df,"status"),
      "14 Priority-wise":summary_by(df,"priority"),
      "15 Urgent Deadlines":report_df(df[df["urgency"].str.contains("Overdue|≤",na=False)]),
      "16 Follow-up Due":report_df(df[(df["follow_up"]!="")&(df["follow_up"]<=today)]),
      "17 Reminder Report":report_df(df[df["reminder_date"]!=""]),
      "18 Remarks Report":report_df(df[df["remarks"]!=""]),
      "19 Duplicate Report":dup,"20 Audit Log":pd.DataFrame(st.session_state.audit)}
    return reports
def smart_suggestions(df):
    tips=[]
    if df.empty: return ["Upload first Excel file or load demo jobs."]
    pending=df[df["status"]=="Pending"].copy()
    if len(pending):
        pending["score"]=pd.to_numeric(pending["confidence"],errors="coerce").fillna(0)
        top=pending.sort_values("score",ascending=False).iloc[0]
        tips.append(f"Next best job: {top['company']} · {top['role']} · confidence {top['confidence']}%")
    urgent=df[df["urgency"].str.contains("Overdue|≤3",na=False)]
    if len(urgent): tips.append(f"{len(urgent)} urgent deadline jobs need attention first.")
    due=df[(df["reminder_date"]!="")&(df["reminder_date"]<=str(date.today()))]
    if len(due): tips.append(f"{len(due)} reminders are due today or overdue.")
    manual=df[df["status"]=="Needs Manual"]
    if len(manual): tips.append(f"{len(manual)} jobs need manual login/captcha/OTP or correction.")
    applied=int((df["status"]=="Applied").sum()); tips.append(f"Progress: {applied}/{len(df)} jobs applied.")
    pct,missing=profile_completeness(st.session_state.profile_data)
    if missing: tips.append("Profile missing: "+", ".join(missing[:4]))
    return tips

# ---------- Content helpers ----------
def resume_text_from(upload):
    name=upload.name.lower(); data=upload.read()
    if name.endswith(".pdf"):
        try:
            try: from pypdf import PdfReader
            except Exception: from PyPDF2 import PdfReader
            return "\n".join((pg.extract_text() or "") for pg in PdfReader(io.BytesIO(data)).pages)
        except Exception as e: return f"[Could not extract PDF text: {e}]"
    if name.endswith(".docx"):
        try:
            import docx; return "\n".join(pg.text for pg in docx.Document(io.BytesIO(data)).paragraphs)
        except Exception as e: return f"[Could not extract DOCX text: {e}]"
    return data.decode("utf-8",errors="ignore")
def cover_letter(p,r):
    skills=", ".join(extract_skills(st.session_state.resume_text)[:6]) or "my core domain"
    return (f"Dear Hiring Team at {r['company']},\n\nI am applying for the {r['role']} role"
      f"{' in '+r['location'] if r['location'] else ''}. With {p['experience_years'] or 'relevant'} years of experience "
      f"as {p['current_role'] or 'a professional'}, I bring strengths in {skills}.\n\n"
      f"{st.session_state.answers.get('why_company') or 'Your organisation work aligns closely with my career goals.'}\n\n"
      f"I would welcome an interview. My notice period is {p['notice_period'] or 'negotiable'}.\n\n"
      f"Regards,\n{p['full_name']}\n{p['phone']} | {p['email']}\n{p['linkedin']}")
def fill_plan(p):
    rows=[("Full name",p["full_name"]),("Email",p["email"]),("Phone",p["phone"]),("Location",p["location"]),
      ("LinkedIn",p["linkedin"]),("GitHub",p["github"]),("Portfolio",p["portfolio"]),
      ("Current company",p["current_company"]),("Current role",p["current_role"]),
      ("Experience years",p["experience_years"]),("Current CTC",p["current_ctc"]),
      ("Expected CTC",p["expected_ctc"]),("Notice period",p["notice_period"]),
      ("Work authorization",p["work_authorization"]),("Education",p["highest_education"]),
      ("Resume file",p["resume_local_path"] or "Set local resume path"),
      ("Never auto-filled",", ".join(SENSITIVE))]
    return pd.DataFrame(rows,columns=["Form field","Value filled"])
def kanban_html(df):
    cards=""
    for _,r in df.iterrows():
        status=r["status"] if r["status"] in STATUSES else "Pending"
        cards+=(f'<div class="job" data-s="{html_lib.escape(status,quote=True)}" '
          f'data-t="{html_lib.escape((str(r["company"])+" "+str(r["role"])+" "+str(r["category"])).lower(),quote=True)}">'
          f'<b>{html_lib.escape(str(r["company"]))}</b><br>{html_lib.escape(str(r["role"]))}<br>'
          f'<span>{html_lib.escape(str(r["category"]))} · {html_lib.escape(str(r["portal"]))} · {html_lib.escape(str(r["urgency"]))}</span><br>'
          f'<span>Confidence {html_lib.escape(str(r["confidence"]))}% · {html_lib.escape(str(r["applied_datetime"] or "Not applied"))}</span><br>'
          f'<a href="{html_lib.escape(str(r["apply_link"] or r["link"]),quote=True)}" target="_blank">Open job ↗</a></div>')
    cols="".join(f'<div class="col"><h4>{s} (<span id="c-{s}">0</span>)</h4><div id="col-{s}"></div></div>' for s in STATUSES)
    st_html(f"""<style>body{{font-family:Arial}}input{{width:100%;padding:10px;border:1px solid #ccc;border-radius:8px}}
    .board{{display:flex;gap:10px;overflow-x:auto;margin-top:10px}}.col{{min-width:215px;background:#f4f7f6;border-radius:12px;padding:10px}}
    .job{{background:#fff;border:1px solid #dde5e1;border-radius:10px;padding:10px;margin:8px 0;font-size:13px}}
    .job span{{color:#667}}a{{color:#0b6e5d;font-weight:bold}}</style>
    <input id="q" placeholder="Search company, role or category..." oninput="filt()">
    <div class="board">{cols}</div><div id="pool" style="display:none">{cards}</div>
    <script>
    document.querySelectorAll('.job').forEach(j=>{{let t=document.getElementById('col-'+j.dataset.s)||document.getElementById('col-Pending');t.appendChild(j);}});
    function counts(){{["Pending","Queued","Filled","Needs Manual","Applied","Interview","Offer","Rejected","Skipped"].forEach(s=>{{
      document.getElementById('c-'+s).innerText=document.querySelectorAll('#col-'+s+' .job:not([style*="none"])').length;}});}}
    function filt(){{let q=document.getElementById('q').value.toLowerCase();
      document.querySelectorAll('.job').forEach(j=>j.style.display=j.dataset.t.includes(q)?'block':'none');counts();}}
    counts();</script>""",height=450,scrolling=True)
def demo_jobs():
    return pd.DataFrame([
      {"Company":"Greenhouse Demo Fintech","Role":"Accountant","Link":"https://boards.greenhouse.io/demo/jobs/123","Location":"Bengaluru","Deadline":str(date.today()+timedelta(days=3)),"JD":"GST TDS Excel accounting reconciliation month end","Priority":"High","Category":"Accounting"},
      {"Company":"Lever Demo SaaS","Role":"Finance Executive","Link":"https://jobs.lever.co/demo/abc","Location":"Remote","Deadline":str(date.today()+timedelta(days=6)),"JD":"Excel SQL Power BI budgeting forecasting","Priority":"Medium","Category":"FP&A / MIS"},
      {"Company":"Naukri Demo Company","Role":"GST Executive","Link":"https://www.naukri.com/job-listings-demo","Location":"Bengaluru","Deadline":str(date.today()+timedelta(days=2)),"JD":"GST TDS tally accounting","Priority":"High","Category":"Tax"}])
def job_label(r): return f"{r['company']} · {r['role']} · {r['status']} · {r['category']}"
def select_job(df,key,label="Select job"):
    if df.empty: return None
    options=list(df["id"]); labels={r["id"]:job_label(r) for _,r in df.iterrows()}
    current=st.session_state.get("selected_job_id","")
    index=options.index(current) if current in options else 0
    chosen=st.selectbox(label,options,index=index,format_func=lambda x:labels.get(x,x),key=key)
    st.session_state.selected_job_id=chosen
    return df[df["id"]==chosen].iloc[0]
def update_job(job_id,updates):
    df=st.session_state.jobs; mask=df["id"]==job_id
    if not mask.any(): return False
    for k,v in updates.items(): df.loc[mask,k]=str(v)
    df.loc[mask,"last_action"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.jobs=ensure_df(df,COLS); return True
def mark_applied(job_id,remarks="",reminder_date="",reminder_note="",category=""):
    now=datetime.now(); follow=now.date()+timedelta(days=int(st.session_state.settings.get("follow_up_days",7)))
    updates={"status":"Applied","applied_on":str(now.date()),"applied_datetime":now.strftime("%Y-%m-%d %H:%M:%S"),
      "follow_up":str(follow),"remarks":remarks,"reminder_date":reminder_date,"reminder_note":reminder_note}
    if category: updates["category"]=category
    ok=update_job(job_id,updates)
    if ok:
        audit(f"Marked applied {job_id} at {updates['applied_datetime']}")
        if st.session_state.settings.get("confetti_on_applied"): st.balloons()
    return ok
def bulk_update(ids,status):
    for job_id in ids:
        if status=="Applied": mark_applied(job_id)
        else: update_job(job_id,{"status":status})
    audit(f"Bulk update {len(ids)} jobs to {status}")
HEADLESS_OK={"Greenhouse","Lever","Ashby","Workable","SmartRecruiters"}
VISIBLE_ONLY={"LinkedIn","Naukri","Indeed","Workday","Foundit","Shine","Wellfound","Instahyre"}
def headless_row(r):
    if r["portal"] in HEADLESS_OK: mode,risk="Headless possible","Low-Medium"
    elif r["portal"] in VISIBLE_ONLY: mode,risk="Visible only","High"
    else: mode,risk="Hybrid try","Unknown"
    return {"Company":r["company"],"Role":r["role"],"Category":r["category"],"Portal":r["portal"],
      "Recommended mode":mode,"Blocker risk":risk,"Apply link":r["apply_link"]}

# ---------- Local runner generator ----------
def runner_code():  # v2 local agent, generated runner.py
    return (
        '"""\nrunner.py v2 - Local Playwright job application runner\nModes:\n  visible : browser open'
        's, user solves login/captcha/OTP, manual review (recommended)\n  headless: no browser windo'
        'w. Only sensible for direct ATS forms (Greenhouse/Lever/Ashby).\n            If login/captc'
        'ha/OTP/validation appears, job is marked Needs Manual. No bypass.\n  hybrid  : headless fir'
        'st for eligible direct ATS jobs, visible fallback if blocked.\n            Login portals (L'
        'inkedIn/Naukri/Indeed/Workday) always run visible.\n\nSetup: pip install playwright rapidfuz'
        'z && playwright install chromium\nRun:   python runner.py        (queue.json must be in sam'
        'e folder)\n"""\nimport csv, json, os, random, re, sys, time\nfrom datetime import datetime\nfr'
        'om urllib.parse import urlparse, urlunparse\n\nSENSITIVE = ["password", "otp", "one-time", "'
        'captcha", "aadhaar", "aadhar",\n             "pan card", "bank", "account number", "cvv", "'
        'date of birth"]\nHEADLESS_OK = {"Greenhouse", "Lever", "Ashby", "Workable", "SmartRecruiter'
        's"}\nVISIBLE_ONLY = {"LinkedIn", "Naukri", "Indeed", "Workday", "Foundit", "Shine",\n       '
        '         "Wellfound", "Instahyre"}\n\nclass NeedsManual(Exception):\n    pass\n\ndef log(msg):\n'
        '    line = f"[{datetime.now():%H:%M:%S}] {msg}"\n    print(line, flush=True)\n    try:\n     '
        '   with open("runner.log", "a", encoding="utf-8") as f:\n            f.write(line + "\\n")\n '
        '   except Exception:\n        pass\n\ndef direct_apply_url(url):\n    """Legitimate direct app'
        'lication-form URL for known ATS platforms."""\n    u = (url or "").strip()\n    if not u:\n  '
        '      return u\n    p = urlparse(u)\n    host, path = p.netloc.lower(), p.path.rstrip("/")\n '
        '   if "lever.co" in host and not path.endswith("/apply"):\n        path += "/apply"\n    eli'
        'f "ashbyhq.com" in host and not path.endswith("/application"):\n        path += "/applicati'
        'on"\n    elif "workable.com" in host and "/j/" in path and not path.endswith("/apply"):\n   '
        '     path += "/apply"\n    elif "greenhouse.io" in host:\n        return urlunparse(p._repla'
        'ce(fragment="app"))\n    return urlunparse(p._replace(path=path))\n\ndef headless_eligible(jo'
        'b):\n    portal = job.get("portal", "")\n    if portal in HEADLESS_OK:\n        return True, '
        'f"{portal} direct form, usually no login"\n    if portal in VISIBLE_ONLY:\n        return Fa'
        'lse, f"{portal} needs your logged-in session"\n    return False, "Unknown company site, vis'
        'ible is safer"\n\ndef sanitize(name):\n    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(name))['
        ':40].strip("_") or "job"\n\ndef build_rules(P, A):\n    first = (P.get("full_name", "").split'
        '(" ") or [""])[0]\n    last = " ".join(P.get("full_name", "").split(" ")[1:])\n    return [\n'
        '        (["first name", "given name"], first),\n        (["last name", "surname", "family n'
        'ame"], last),\n        (["full name", "your name", "candidate name", "name"], P.get("full_n'
        'ame", "")),\n        (["email"], P.get("email", "")),\n        (["phone", "mobile", "contact'
        ' number", "whatsapp"], P.get("phone", "")),\n        (["linkedin"], P.get("linkedin", "")),'
        '\n        (["github"], P.get("github", "")),\n        (["portfolio", "website", "personal si'
        'te"], P.get("portfolio", "")),\n        (["current company", "present employer", "employer"'
        '], P.get("current_company", "")),\n        (["current role", "current title", "designation"'
        ', "job title"], P.get("current_role", "")),\n        (["years of experience", "total experi'
        'ence", "experience"], P.get("experience_years", "")),\n        (["current ctc", "current sa'
        'lary", "present ctc"], P.get("current_ctc", "")),\n        (["expected ctc", "expected sala'
        'ry"], P.get("expected_ctc", "")),\n        (["notice period", "notice", "joining time"], P.'
        'get("notice_period", "")),\n        (["current location", "location", "city"], P.get("locat'
        'ion", "")),\n        (["state"], P.get("state", "")), (["country"], P.get("country", "")),\n'
        '        (["pincode", "pin code", "postal", "zip"], P.get("pincode", "")),\n        (["educa'
        'tion", "qualification", "degree"], P.get("highest_education", "")),\n        (["work author'
        'ization", "authorised to work", "authorized to work"],\n         P.get("work_authorization"'
        ', "") or A.get("authorization_answer", "")),\n        (["relocate", "relocation"], A.get("r'
        'elocation_answer", "") or P.get("willing_relocate", "")),\n        (["why do you want", "wh'
        'y us", "why company", "why join"], A.get("why_company", "")),\n        (["why this role", "'
        'why role", "why are you interested"], A.get("why_role", "")),\n        (["strength"], A.get'
        '("strengths", "")),\n        (["weakness", "area of improvement"], A.get("weakness", "")),\n'
        '        (["about yourself", "summary", "cover letter", "additional information"], A.get("a'
        'bout_me", "")),\n    ]\n\ndef match_value(label, rules):\n    lab = " " + (label or "").lower('
        ') + " "\n    if any(s in lab for s in SENSITIVE):\n        return None\n    # longest keyword'
        " first so 'first name' beats 'name'\n    best, best_len = None, 0\n    for keys, val in rule"
        's:\n        if not val:\n            continue\n        for k in keys:\n            if k in lab'
        ' and len(k) > best_len:\n                best, best_len = val, len(k)\n    return best\n\ndef '
        'element_label(el):\n    try:\n        return el.evaluate("""e => {\n          const bits = [e'
        ".name, e.id, e.placeholder, e.title, e.type,\n                        e.getAttribute('aria-"
        "label'), e.getAttribute('autocomplete')];\n          if (e.id) { const l = document.querySe"
        'lector(`label[for="${CSS.escape(e.id)}"]`);\n                      if (l) bits.push(l.inner'
        "Text); }\n          const lb = e.getAttribute('aria-labelledby');\n          if (lb) lb.spli"
        "t(' ').forEach(id => { const n = document.getElementById(id);\n                            "
        "                   if (n) bits.push(n.innerText); });\n          const wrap = e.closest('la"
        "bel'); if (wrap) bits.push(wrap.innerText);\n          const fs = e.closest('fieldset');\n  "
        "        if (fs) { const lg = fs.querySelector('legend'); if (lg) bits.push(lg.innerText); "
        '}\n          return bits.filter(Boolean).join(\' \').toLowerCase();\n        }""")\n    except '
        'Exception:\n        try:\n            return " ".join(str(el.get_attribute(a) or "") for a i'
        'n\n                            ["name", "id", "placeholder", "aria-label", "autocomplete", '
        '"type"]).lower()\n        except Exception:\n            return ""\n\ndef usable(el):\n    try:'
        '\n        return el.is_visible() and el.is_enabled()\n    except Exception:\n        return F'
        'alse\n\ndef numeric_only(v):\n    m = re.search(r"[\\d.]+", str(v).replace(",", ""))\n    retur'
        'n m.group(0) if m else str(v)\n\ndef fill_element(el, value):\n    typ = (el.get_attribute("t'
        'ype") or "").lower()\n    if typ == "number":\n        value = numeric_only(value)\n    el.sc'
        'roll_into_view_if_needed(timeout=3000)\n    try:\n        el.fill(str(value), timeout=4000)\n'
        '    except Exception:\n        el.click(timeout=3000)\n        el.press_sequentially(str(val'
        'ue), delay=25)\n    try:  # React/Angular controlled inputs need real events\n        el.eva'
        'luate("""e => { e.dispatchEvent(new Event(\'input\', {bubbles:true}));\n                     '
        "         e.dispatchEvent(new Event('change', {bubbles:true}));\n                           "
        '   e.dispatchEvent(new Event(\'blur\', {bubbles:true})); }""")\n    except Exception:\n       '
        ' pass\n\ndef option_match(options, value):\n    v = str(value).strip().lower()\n    for i, o i'
        'n enumerate(options):\n        if o.strip().lower() == v:\n            return i\n    for i, o'
        ' in enumerate(options):\n        if v and (v in o.strip().lower() or o.strip().lower() in v'
        '):\n            return i\n    return None\n\ndef fill_root(root, P, A, rules, stats):\n    # te'
        'xt-like inputs + textareas (Playwright locators pierce shadow DOM)\n    for el in root.loca'
        'tor("input, textarea").all():\n        try:\n            if not usable(el):\n                '
        'continue\n            typ = (el.get_attribute("type") or "text").lower()\n            lab = '
        'element_label(el)\n            if typ in ["hidden", "submit", "button", "image", "reset"]:\n'
        '                continue\n            if any(s in lab for s in SENSITIVE):\n                '
        'continue\n            if typ == "file":\n                rp = P.get("resume_local_path", "")'
        '\n                if rp and os.path.exists(rp):\n                    el.set_input_files(rp)\n'
        '                    stats["resume"] += 1\n                continue\n            if typ in ["'
        'checkbox", "radio"]:\n                handle_choice(el, lab, P, stats)\n                cont'
        'inue\n            if el.input_value(timeout=1000).strip():\n                continue  # neve'
        'r overwrite prefilled data\n            val = match_value(lab, rules)\n            if val:\n '
        '               fill_element(el, val)\n                stats["filled"] += 1\n        except E'
        'xception:\n            stats["errors"] += 1\n    # native dropdowns\n    for sel in root.loca'
        'tor("select").all():\n        try:\n            if not usable(sel):\n                continue'
        '\n            val = match_value(element_label(sel), rules)\n            if not val:\n        '
        '        continue\n            opts = sel.evaluate("e => Array.from(e.options).map(o => o.te'
        'xt)")\n            idx = option_match(opts, val)\n            if idx is not None and idx > 0'
        ':\n                sel.select_option(index=idx)\n                stats["filled"] += 1\n      '
        '  except Exception:\n            stats["errors"] += 1\n    # custom dropdowns (conservative:'
        ' combobox role only)\n    for box in root.locator("[role=\'combobox\']").all():\n        try:\n'
        '            if not usable(box):\n                continue\n            val = match_value(ele'
        'ment_label(box), rules)\n            if not val:\n                continue\n            box.c'
        'lick(timeout=3000)\n            root.page.wait_for_timeout(700) if hasattr(root, "page") el'
        'se None\n            opts = root.locator("[role=\'option\']").all()\n            texts = [(o.i'
        'nner_text(timeout=1000) if usable(o) else "") for o in opts]\n            idx = option_matc'
        'h(texts, val)\n            if idx is not None:\n                opts[idx].click(timeout=3000'
        ')\n                stats["filled"] += 1\n            else:\n                root.keyboard.pre'
        'ss("Escape") if hasattr(root, "keyboard") else None\n        except Exception:\n            '
        'stats["errors"] += 1\n\ndef handle_choice(el, lab, P, stats):\n    """Radio/checkbox rules. D'
        'emographic questions are always skipped."""\n    if any(x in lab for x in ["gender", "race"'
        ', "ethnicity", "veteran", "disability", "religion"]):\n        return\n    want = None\n    i'
        'f any(x in lab for x in ["agree", "consent", "privacy", "terms"]):\n        want = "yes"\n  '
        '  elif "relocat" in lab:\n        want = str(P.get("willing_relocate", "")).lower()\n    eli'
        'f any(x in lab for x in ["authorised", "authorized", "eligible to work", "work permit"]):\n'
        '        want = str(P.get("authorized_to_work", "")).lower()\n    elif "immediate" in lab:\n '
        '       want = str(P.get("immediate_joiner", "")).lower()\n    if want in ["yes", "true"] an'
        'd "yes" in lab:\n        el.check(timeout=3000); stats["filled"] += 1\n    elif want in ["no'
        '", "false"] and re.search(r"\\bno\\b", lab):\n        el.check(timeout=3000); stats["filled"]'
        ' += 1\n    elif want == "yes" and (el.get_attribute("type") or "") == "checkbox":\n        e'
        'l.check(timeout=3000); stats["filled"] += 1\n\ndef page_text(page):\n    try:\n        return '
        'page.inner_text("body", timeout=4000).lower()\n    except Exception:\n        return ""\n\ndef'
        ' detect_blocker(page):\n    """Returns \'captcha\' / \'otp\' / \'login\' / None. Detection only, '
        'never bypass."""\n    try:\n        for fr in page.frames:\n            u = (fr.url or "").lo'
        'wer()\n            if any(x in u for x in ["recaptcha", "hcaptcha", "turnstile", "captcha"]'
        '):\n                return "captcha"\n    except Exception:\n        pass\n    txt = page_text'
        '(page)\n    if any(x in txt for x in ["verify you are human", "i am not a robot",\n         '
        '                     "complete the captcha", "security check"]):\n        return "captcha"\n'
        '    try:\n        if page.locator("input[autocomplete=\'one-time-code\']").count() > 0:\n     '
        '       return "otp"\n        pw = page.locator("input[type=\'password\']")\n        if pw.coun'
        't() > 0 and pw.first.is_visible():\n            return "login"\n    except Exception:\n      '
        '  pass\n    if any(x in txt for x in ["enter otp", "one-time password", "verification code '
        'sent"]):\n        return "otp"\n    if "/login" in page.url.lower() or "signin" in page.url.'
        'lower():\n        return "login"\n    return None\n\ndef handle_blocker(page, headless):\n    b'
        ' = detect_blocker(page)\n    if not b:\n        return\n    if headless:\n        raise NeedsM'
        'anual(f"{b} needs a human, headless cannot continue")\n    prompts = {"captcha": "CAPTCHA: '
        'solve it in the browser, then press Enter here...",\n               "otp": "OTP: enter it i'
        'n the browser, then press Enter here...",\n               "login": "LOGIN: login in the bro'
        'wser, then press Enter here..."}\n    input(f"\\n>>> {prompts[b]}")\n\ndef click_by_text(page,'
        ' texts, timeout=1200):\n    for t in texts:\n        for role in ["button", "link"]:\n       '
        '     try:\n                loc = page.get_by_role(role, name=re.compile(rf"^{re.escape(t)}$'
        '", re.I)).first\n                if loc.is_visible(timeout=timeout):\n                    lo'
        'c.click(timeout=4000)\n                    return t\n            except Exception:\n         '
        '       continue\n    return None\n\ndef screenshot(page, name):\n    os.makedirs("screenshots"'
        ', exist_ok=True)\n    path = f"screenshots/{sanitize(name)}.png"\n    try:\n        page.scre'
        'enshot(path=path, full_page=True)\n    except Exception:\n        try:\n            page.scre'
        'enshot(path=path)\n        except Exception:\n            return ""\n    return path\n\ndef pro'
        'cess(page, ctx, job, P, A, S, headless):\n    rules = build_rules(P, A)\n    stats = {"fille'
        'd": 0, "resume": 0, "errors": 0}\n    url = job.get("apply_link") or direct_apply_url(job["'
        'link"])\n    try:\n        page.goto(url, timeout=60000, wait_until="domcontentloaded")\n    '
        'except Exception:\n        page.goto(job["link"], timeout=60000, wait_until="domcontentload'
        'ed")\n    page.wait_for_timeout(2500)\n    handle_blocker(page, headless)\n    # Apply button'
        ', with new-tab handling\n    before = len(ctx.pages)\n    if click_by_text(page, ["Apply Now'
        '", "Easy Apply", "Apply", "Start Application",\n                            "Apply for this'
        ' job"]):\n        page.wait_for_timeout(2500)\n        if len(ctx.pages) > before:\n         '
        '   page = ctx.pages[-1]\n            page.wait_for_timeout(1500)\n        handle_blocker(pag'
        'e, headless)\n    # Multi-step fill loop\n    for step in range(1, int(S.get("max_steps", 6)'
        ') + 1):\n        for root in [page] + [f for f in page.frames if f != page.main_frame]:\n   '
        '         try:\n                fill_root(root, P, A, rules, stats)\n            except Excep'
        'tion:\n                stats["errors"] += 1\n        handle_blocker(page, headless)\n        '
        'shot = screenshot(page, f"{job[\'company\']}_{job[\'role\']}_step{step}")\n        log(f"  step'
        ' {step}: filled={stats[\'filled\']} resume={stats[\'resume\']} "\n            f"errors={stats[\''
        'errors\']} shot={shot}")\n        nxt = None\n        for t in ["Next", "Continue", "Save and'
        ' Continue", "Save & Continue"]:\n            try:\n                loc = page.get_by_role("b'
        'utton", name=re.compile(rf"^{re.escape(t)}$", re.I)).first\n                if loc.is_visib'
        'le(timeout=700):\n                    nxt = loc\n                    break\n            excep'
        't Exception:\n                continue\n        if nxt is None:\n            break\n        if'
        ' S.get("dry_run"):\n            if headless:\n                return "Filled", f"dry-run hea'
        'dless, stopped at step {step}, {stats}"\n            input(">>> DRY RUN: filled, not submit'
        'ting. Press Enter to finish this job...")\n            return "Filled", f"dry-run visible, '
        'step {step}, {stats}"\n        if not S.get("auto_next", True):\n            break\n        n'
        'xt.click(timeout=4000)\n        page.wait_for_timeout(2500)\n        handle_blocker(page, he'
        'adless)\n        if any(x in page_text(page) for x in ["is required", "please fill", "inval'
        'id"]):\n            if headless:\n                raise NeedsManual("validation error on mul'
        'ti-step form")\n            input(">>> Validation message shown. Fix highlighted fields, th'
        'en press Enter...")\n    if S.get("dry_run"):\n        if not headless:\n            input(">'
        '>> DRY RUN: review filled form, then press Enter...")\n        return "Filled", f"dry-run, '
        '{stats}"\n    if S.get("manual_review", True):\n        if headless:\n            return "Fil'
        'led", f"headless filled, manual review pending, {stats}"\n        ans = input(">>> Review f'
        'orm. Type SUBMIT to auto-click submit, "\n                    "or press Enter after submitt'
        'ing yourself: ")\n        if ans.strip().upper() != "SUBMIT":\n            return "Applied",'
        ' f"manual submit confirmed by user, {stats}"\n    if not S.get("submit_enabled"):\n        i'
        'f headless:\n            return "Filled", f"submit disabled in settings, {stats}"\n        i'
        'nput(">>> Auto-submit is OFF. Submit yourself if correct, then press Enter...")\n        re'
        'turn "Applied", f"manual submit, {stats}"\n    clicked = click_by_text(page, ["Submit Appli'
        'cation", "Send Application",\n                                   "Submit", "Apply"], timeou'
        't=1500)\n    if not clicked:\n        if headless:\n            raise NeedsManual("submit but'
        'ton not found")\n        input(">>> Submit button not found. Submit yourself, then press En'
        'ter...")\n        return "Applied", f"manual submit, {stats}"\n    page.wait_for_timeout(350'
        '0)\n    handle_blocker(page, headless)\n    txt = page_text(page)\n    if any(x in txt for x '
        'in ["application submitted", "thank you for applying",\n                              "succ'
        'essfully applied", "application received",\n                              "we have received'
        ' your application"]):\n        return "Applied", f"success message detected, {stats}"\n    i'
        'f any(x in txt for x in ["is required", "please fill", "invalid", "error"]):\n        if he'
        'adless:\n            raise NeedsManual("validation error after submit click")\n        input'
        '(">>> Possible validation error. Fix and submit, then press Enter...")\n        return "App'
        'lied", f"user confirmed after validation, {stats}"\n    return "Applied", f"submit clicked,'
        ' no success text found, verify manually, {stats}"\n\ndef attempt(pw, job, P, A, S, headless)'
        ':\n    ctx = pw.chromium.launch_persistent_context(\n        "browser_profile", headless=hea'
        'dless, slow_mo=0 if headless else 100,\n        viewport={"width": 1366, "height": 900})\n  '
        '  try:\n        page = ctx.pages[0] if ctx.pages else ctx.new_page()\n        return process'
        '(page, ctx, job, P, A, S, headless)\n    finally:\n        try:\n            ctx.close()\n    '
        '    except Exception:\n            pass\n\ndef save_results(results):\n    if not results:\n   '
        '     return\n    with open("results.csv.tmp", "w", newline="", encoding="utf-8") as f:\n    '
        '    w = csv.DictWriter(f, fieldnames=list(results[0].keys()))\n        w.writeheader(); w.w'
        'riterows(results)\n    os.replace("results.csv.tmp", "results.csv")\n\ndef main():\n    if not'
        ' os.path.exists("queue.json"):\n        print("ERROR: queue.json not found. Download it fro'
        'm Streamlit Screen 4 "\n              "and keep it in this same folder.")\n        sys.exit('
        '1)\n    Q = json.load(open("queue.json", encoding="utf-8"))\n    P, A, S = Q.get("profile", '
        '{}), Q.get("answers", {}), Q.get("settings", {})\n    jobs = Q.get("jobs", [])\n    mode = s'
        'tr(S.get("browser_mode", "visible")).lower()\n    if mode not in ["visible", "headless", "h'
        'ybrid"]:\n        mode = "visible"\n    if not P.get("full_name") or not P.get("email"):\n   '
        '     print("ERROR: profile name/email missing in queue.json. Fill Screen 2 first.")\n      '
        '  sys.exit(1)\n    rp = P.get("resume_local_path", "")\n    if rp and not os.path.exists(rp)'
        ':\n        print(f"WARNING: resume not found at \'{rp}\'. Forms will fill without resume uplo'
        'ad.")\n        if mode == "visible":\n            input("Press Enter to continue anyway, or '
        'Ctrl+C to stop and fix path...")\n    daily = int(S.get("daily_limit", 20))\n    jobs = jobs'
        '[:daily]\n    log(f"Mode={mode} jobs={len(jobs)} dry_run={S.get(\'dry_run\')} "\n        f"man'
        'ual_review={S.get(\'manual_review\')} submit={S.get(\'submit_enabled\')}")\n    if mode == "hea'
        'dless" and S.get("manual_review", True):\n        log("NOTE: headless + manual review ON me'
        'ans fill only, no submit. "\n            "Use hybrid, or turn manual review OFF for trusted'
        ' direct ATS jobs.")\n    from playwright.sync_api import sync_playwright\n    results = []\n '
        '   with sync_playwright() as pw:\n        for i, job in enumerate(jobs, 1):\n            ok,'
        ' reason = headless_eligible(job)\n            log(f"[{i}/{len(jobs)}] {job.get(\'company\')} '
        '- {job.get(\'role\')} "\n                f"({job.get(\'portal\')}) headless_ok={ok} ({reason})"'
        ')\n            status, detail = "Skipped", ""\n            try:\n                if mode == "'
        'visible":\n                    status, detail = attempt(pw, job, P, A, S, headless=False)\n '
        '               elif mode == "headless":\n                    if not ok:\n                   '
        '     status, detail = "Needs Manual", f"visible only: {reason}"\n                    else:\n'
        '                        status, detail = attempt(pw, job, P, A, S, headless=True)\n        '
        '        else:  # hybrid\n                    if ok:\n                        try:\n          '
        '                  status, detail = attempt(pw, job, P, A, S, headless=True)\n              '
        '              if status == "Filled" and not S.get("dry_run"):\n                            '
        '    log("  headless filled, opening visible for review/submit...")\n                       '
        '         status, detail = attempt(pw, job, P, A, S, headless=False)\n                      '
        '  except NeedsManual as e:\n                            log(f"  headless blocked ({e}), ope'
        'ning visible...")\n                            status, detail = attempt(pw, job, P, A, S, h'
        'eadless=False)\n                    else:\n                        status, detail = attempt('
        'pw, job, P, A, S, headless=False)\n            except NeedsManual as e:\n                sta'
        'tus, detail = "Needs Manual", str(e)\n            except KeyboardInterrupt:\n               '
        ' log("Stopped by user. Saving results so far.")\n                results.append({"link": jo'
        'b["link"], "company": job.get("company", ""),\n                                "role": job.'
        'get("role", ""), "status": "Skipped",\n                                "detail": "stopped b'
        'y user",\n                                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%'
        'S")})\n                save_results(results)\n                return\n            except Exce'
        'ption as e:\n                status, detail = "Skipped", f"error: {e}"\n            log(f"  '
        '-> {status}: {detail}")\n            results.append({"link": job["link"], "company": job.ge'
        't("company", ""),\n                            "role": job.get("role", ""), "status": statu'
        's,\n                            "detail": detail,\n                            "time": datet'
        'ime.now().strftime("%Y-%m-%d %H:%M:%S")})\n            save_results(results)\n            if'
        ' i < len(jobs):\n                time.sleep(random.uniform(float(S.get("delay_min", 15)),\n '
        '                                         float(S.get("delay_max", 40))))\n    log("Done. Im'
        'port results.csv in Streamlit Screen 4.")\n\nif __name__ == "__main__":\n    main()\n'
    )


# ---------- Screens ----------
def screen_dashboard():
    st.header("📊 Advanced Dashboard"); help_cards(); df=st.session_state.jobs
    total=len(df); applied=int((df["status"]=="Applied").sum()) if total else 0
    interview=int((df["status"]=="Interview").sum()) if total else 0
    pending=int((df["status"]=="Pending").sum()) if total else 0
    manual=int((df["status"]=="Needs Manual").sum()) if total else 0
    due=int(((df["reminder_date"]!="")&(df["reminder_date"]<=str(date.today()))).sum()) if total else 0
    pct,missing=profile_completeness(st.session_state.profile_data)
    progress=round(100*applied/total) if total else 0
    cols=st.columns(6)
    for col,label,value,delta in zip(cols,["Total jobs","Applied","Pending","Interview","Needs manual","Reminders due"],
        [total,applied,pending,interview,manual,due],[f"{len(st.session_state.duplicates)} duplicates","Progress", "Next action","Pipeline","Login/gate","Today"]):
        col.metric(label,value,delta)
    st.progress(progress/100,text=f"Application progress: {applied}/{total} applied ({progress}%)")
    c1,c2,c3=st.columns(3)
    with c1: gauge(progress,"Applied progress %")
    with c2: gauge(pct,"Profile completeness %")
    with c3:
        avg_conf=round(pd.to_numeric(df["confidence"],errors="coerce").fillna(0).mean()) if total else 0
        gauge(avg_conf,"Average confidence %")
    if st.session_state.settings.get("smart_assist"):
        st.subheader("🤖 Smart Assist")
        for tip in smart_suggestions(df): st.info(tip)
    c1,c2=st.columns(2)
    with c1: chart_bar(df,"status","Status funnel")
    with c2: chart_donut(df,"portal","Portal-wise jobs")
    c1,c2=st.columns(2)
    with c1: chart_bar(df,"category","Category-wise jobs")
    with c2: chart_timeline(df)
    c1,c2=st.columns(2)
    with c1: chart_bar(df,"priority","Priority-wise jobs")
    with c2:
        if total:
            try:
                import plotly.express as px
                vals=pd.to_numeric(df["ats_score"],errors="coerce").fillna(0)
                fig=px.histogram(x=vals,nbins=10,title="ATS score distribution",color_discrete_sequence=palette())
                fig.update_layout(height=330,xaxis_title="ATS %",yaxis_title="Jobs"); st.plotly_chart(fig,use_container_width=True)
            except Exception: st.bar_chart(pd.to_numeric(df["ats_score"],errors="coerce").fillna(0))
        else: st.info("Upload jobs to see ATS distribution.")
    st.subheader("🔔 Reminder centre")
    reminders=df[(df["reminder_date"]!="")].sort_values("reminder_date") if total else df
    if len(reminders): st.dataframe(reminders[["company","role","category","status","reminder_date","reminder_note","remarks"]],use_container_width=True,hide_index=True)
    else: st.success("No reminders set.")
    st.subheader("⚡ Quick actions")
    c1,c2,c3,c4=st.columns(4)
    c1.download_button("⬇ Dashboard Excel",excel_bytes({"Dashboard Jobs":report_df(df),"Status Summary":summary_by(df,"status")},"Dashboard Report"),
      "dashboard_report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
    c2.download_button("⬇ Applied Report",excel_bytes({"Applied":all_reports()["02 Applied Only"]},"Applied Report"),
      "applied_report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
    if c3.button("💾 Save local now",use_container_width=True):
        snap=snapshot(); queue_storage("save",snap,snapshot_hash(snap)); st.rerun()
    if c4.button("🔐 Exit & clear session login",use_container_width=True):
        st.session_state.session_credentials={}; st.success("Temporary session credentials cleared.")
    if total:
        st.subheader("🕒 Recent jobs")
        st.dataframe(df.sort_values("added_on",ascending=False).head(10)[["company","role","category","portal","status","confidence","applied_datetime","remarks"]],
          use_container_width=True,hide_index=True)
def screen_upload():
    st.header("📥 Upload & Duplicates")
    card("Accumulating upload concept","Upload 10 jobs today, another 10 tomorrow, another 10 later. Total becomes 30. Same job again goes to Duplicate Section, not into main Jobs.","➕")
    st.session_state.blacklist=st.text_input("🚫 Blacklist companies (comma separated)",st.session_state.blacklist)
    c1,c2,c3=st.columns(3)
    template=pd.DataFrame([{"Company":"ABC Fintech","Role":"Accountant","Link":"https://boards.greenhouse.io/example/jobs/1",
      "Location":"Bengaluru","Salary":"Not disclosed","Deadline":str(date.today()+timedelta(days=7)),
      "JD":"GST TDS Excel accounting reconciliation","Recruiter Email":"","Priority":"High","Category":"Accounting",
      "Status":"Not Applied","Remarks":"","Reminder Date":"","Reminder Note":""}])
    c1.download_button("⬇ Job Excel template",excel_bytes({"Template":template},"Job Upload Template"),"job_links_template.xlsx",
      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
    if c2.button("🧪 Load demo jobs",use_container_width=True):
        added,dups,valid=import_jobs(demo_jobs(),"demo"); st.success(f"Demo imported: {added} added, {dups} duplicates."); st.rerun()
    if c3.button("🧹 Clear main jobs",use_container_width=True):
        st.session_state.jobs=empty_jobs(); audit("Cleared main jobs"); st.rerun()
    uploads=st.file_uploader("Upload Excel/CSV job files",type=["xlsx","xls","csv"],accept_multiple_files=True,
      key=f"job_upload_{st.session_state.upload_counter}")
    if uploads and st.button("📥 Import uploaded file(s) and accumulate",type="primary"):
        total_added=total_dup=0
        with st.spinner("Cleaning links, detecting portal/category and checking duplicates..."):
            for up in uploads:
                raw=pd.read_csv(up) if up.name.lower().endswith(".csv") else pd.read_excel(up)
                added,dups,valid=import_jobs(raw,up.name); total_added+=added; total_dup+=dups
        st.session_state.upload_counter+=1
        st.success(f"Import complete: {total_added} new jobs added, {total_dup} duplicates moved to Duplicate Section. Total jobs now {len(st.session_state.jobs)}.")
        st.rerun()
    if st.session_state.import_report: st.info(f"Last import: {st.session_state.import_report}")
    st.subheader(f"💼 Main Jobs ({len(st.session_state.jobs)})")
    if len(st.session_state.jobs):
        st.dataframe(st.session_state.jobs[["company","role","category","portal","location","deadline","urgency","priority","ats_score","confidence","status","source_file","link"]],
          use_container_width=True,hide_index=True)
    else: st.info("No jobs yet. Upload Excel or load demo.")
    st.subheader(f"🧩 Duplicate Section ({len(st.session_state.duplicates)})")
    dup=st.session_state.duplicates
    if dup.empty: st.success("No duplicates waiting.")
    else:
        st.dataframe(dup[["company","role","category","portal","duplicate_reason","detected_on","source_file","link"]],
          use_container_width=True,hide_index=True)
        labels={r["id"]:f"{r['company']} · {r['role']} · {r['duplicate_reason']}" for _,r in dup.iterrows()}
        chosen=st.multiselect("Select duplicates",list(dup["id"]),format_func=lambda x:labels.get(x,x),key="dup_select")
        c1,c2,c3,c4=st.columns(4)
        if c1.button("↩ Move selected to Jobs",disabled=not chosen):
            move=dup[dup["id"].isin(chosen)].copy()
            for idx in move.index: move.loc[idx,"id"]=uuid.uuid4().hex[:12]
            st.session_state.jobs=pd.concat([st.session_state.jobs,ensure_df(move,COLS)],ignore_index=True)
            st.session_state.duplicates=dup[~dup["id"].isin(chosen)].reset_index(drop=True)
            audit(f"Moved {len(chosen)} duplicates back to Jobs"); st.rerun()
        if c2.button("🗑 Delete selected duplicates",disabled=not chosen):
            st.session_state.duplicates=dup[~dup["id"].isin(chosen)].reset_index(drop=True)
            audit(f"Deleted {len(chosen)} duplicates"); st.rerun()
        if c3.button("🗑 Delete all duplicates"):
            st.session_state.duplicates=empty_dups(); audit("Deleted all duplicates"); st.rerun()
        c4.download_button("⬇ Duplicates Excel",excel_bytes({"Duplicates":dup},"Duplicate Report"),"duplicates.xlsx",
          "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
def screen_profile():
    st.header("👤 Profile Vault")
    pct,missing=profile_completeness(st.session_state.profile_data)
    st.progress(pct/100,text=f"Profile completeness {pct}%")
    if missing: st.warning("Missing for auto-fill: "+", ".join(missing))
    errors=validate_profile(st.session_state.profile_data)
    for e in errors: st.error(e)
    p=dict(st.session_state.profile_data)
    tabs=st.tabs(["🪪 Identity","💼 Career","✅ Eligibility","📄 Resume & Documents","🧠 Answer Bank","📦 Import/Export"])
    groups=[["full_name","email","phone","location","state","country","pincode","linkedin","github","portfolio"],
      ["current_company","current_role","experience_years","current_ctc","expected_ctc","notice_period","highest_education"],
      ["work_authorization","authorized_to_work","willing_relocate","immediate_joiner","work_mode","resume_local_path"]]
    for tab,fields in zip(tabs[:3],groups):
        with tab:
            with st.form("profile_form_"+fields[0]):
                cols=st.columns(2)
                for i,k in enumerate(fields):
                    p[k]=cols[i%2].text_input(k.replace("_"," ").title(),str(p.get(k,"") or ""),key="profile_field_"+k)
                if st.form_submit_button("💾 Save profile section",type="primary"):
                    st.session_state.profile_data.update(p); audit("Profile saved"); st.success("Profile saved locally."); st.rerun()
    with tabs[3]:
        up=st.file_uploader("Upload resume PDF/DOCX/TXT",type=["pdf","docx","txt"],key="resume_upload")
        if up and st.button("📄 Extract resume text"):
            st.session_state.resume_text=resume_text_from(up); st.session_state.resume_name=up.name
            if len(st.session_state.jobs): st.session_state.jobs=enrich(st.session_state.jobs)
            audit("Resume extracted "+up.name); st.rerun()
        st.write("Resume:",st.session_state.resume_name or "Not uploaded")
        st.write("Detected skills:",", ".join(extract_skills(st.session_state.resume_text)) or "None yet")
        if st.session_state.resume_text: st.text_area("Resume text preview",st.session_state.resume_text[:6000],height=220)
        docs=st.file_uploader("Document names list",accept_multiple_files=True,key="doc_upload")
        if docs and st.button("🗂 Save document names"):
            st.session_state.documents=[d.name for d in docs]; st.rerun()
        st.write(st.session_state.documents)
    with tabs[4]:
        with st.form("answer_bank_form"):
            answers=dict(st.session_state.answers)
            for k in ANSWER_FIELDS:
                answers[k]=st.text_area(k.replace("_"," ").title(),str(answers.get(k,"") or ""),height=90,key="answer_"+k)
            if st.form_submit_button("💾 Save Answer Bank",type="primary"):
                st.session_state.answers=answers; audit("Answer bank saved"); st.success("Answers saved."); st.rerun()
    with tabs[5]:
        data=json.dumps({"profile":st.session_state.profile_data,"answers":st.session_state.answers},indent=2)
        st.download_button("⬇ Export profile JSON",data,"profile.json","application/json")
        up=st.file_uploader("Import profile JSON",type=["json"],key="profile_import")
        if up and st.button("📥 Import profile"):
            obj=json.loads(up.read().decode("utf-8"))
            prof={k:"" for k in PROFILE_FIELDS}; prof.update(obj.get("profile",obj))
            st.session_state.profile_data={k:str(prof.get(k,"") or "") for k in PROFILE_FIELDS}
            ans={k:"" for k in ANSWER_FIELDS}; ans.update(obj.get("answers",{}))
            st.session_state.answers={k:str(ans.get(k,"") or "") for k in ANSWER_FIELDS}; st.rerun()
    st.subheader("👀 Fill-plan preview"); st.dataframe(fill_plan(st.session_state.profile_data),use_container_width=True,hide_index=True)

def screen_match():
    st.header("🎯 Match & Tailor — Guided")
    card("Simple meaning","Match = does your resume contain JD keywords? Tailor = prepare cover letter, summary and email for that one job. It does not guarantee selection; it helps you apply with better fit and confidence.","🧭")
    c1,c2,c3,c4=st.columns(4)
    c1.info("**Step 1**\nSelect job"); c2.info("**Step 2**\nSee ATS score")
    c3.info("**Step 3**\nCheck missing skills"); c4.info("**Step 4**\nCopy tailored text")
    df=st.session_state.jobs
    if df.empty: st.info("Upload jobs first."); return
    r=select_job(df,"match_job")
    skills=extract_skills(st.session_state.resume_text); score,missing=ats_score(skills,r["jd"])
    jd_skills=extract_skills(r["jd"]); matched=[s for s in jd_skills if s in skills]
    c1,c2,c3,c4=st.columns(4)
    c1.metric("ATS score",f"{score}%"); c2.metric("Confidence",f"{r['confidence']}%")
    c3.metric("Matched skills",len(matched)); c4.metric("Missing skills",len(missing))
    threshold=int(st.session_state.settings.get("ats_threshold",60))
    if score>=threshold: st.success("Good match. Apply with tailored summary and keep remarks ready.")
    elif score>=35: st.warning("Medium match. Add only true missing skills to resume/profile before applying.")
    else: st.error("Low match or JD missing. Check JD text and resume skills before spending time.")
    st.write("**Matched:**",", ".join(matched) or "None")
    st.write("**Missing:**",", ".join(missing) or "None")
    st.write("**JD:**",r["jd"] or "No JD in Excel. Add JD column for better score.")
    p=st.session_state.profile_data; letter=cover_letter(p,r)
    summary=(f"{p['current_role'] or 'Professional'} with {p['experience_years'] or 'relevant'} years experience, "
      f"skills in {', '.join(matched or skills[:6]) or 'core domain'}, applying for {r['role']} at {r['company']}.")
    email=(f"Subject: Application for {r['role']} - {p['full_name']}\n\nDear Hiring Team,\n\n{summary}\n"
      f"Notice period: {p['notice_period']}. Expected CTC: {p['expected_ctc']}.\n\nRegards,\n{p['full_name']}\n{p['phone']} | {p['email']}")
    tabs=st.tabs(["✉ Cover Letter","📌 Tailored Summary","📧 Recruiter Email","🧠 Answers","✅ Next Action"])
    with tabs[0]:
        st.text_area("Copy cover letter",letter,height=280,key="cover_text")
        st.download_button("⬇ Cover letter TXT",letter,"cover_letter.txt","text/plain")
    with tabs[1]: st.text_area("Copy summary",summary,height=140,key="summary_text")
    with tabs[2]:
        st.write("Recruiter email:",r["recruiter_email"] or "Not available")
        st.text_area("Copy email draft",email,height=240,key="email_text")
    with tabs[3]:
        for k in ANSWER_FIELDS: st.text_area(k.replace("_"," ").title(),st.session_state.answers.get(k,""),height=80,key="match_answer_"+k)
    with tabs[4]:
        st.link_button("↗ Open job link",r["link"]); st.link_button("↗ Open direct apply link",r["apply_link"] or r["link"])
        remarks=st.text_input("Remarks after applying",r["remarks"],key="match_remarks")
        if st.button("✅ Mark this job Applied",type="primary"):
            mark_applied(r["id"],remarks=remarks,category=r["category"]); st.success("Marked applied with date and time."); st.rerun()
def screen_queue():
    st.header("📋 Queue & Local Runner")
    df=st.session_state.jobs; pct,missing=profile_completeness(st.session_state.profile_data)
    if missing: st.warning("Profile missing: "+", ".join(missing))
    c1,c2,c3=st.columns(3)
    mode=c1.selectbox("Browser mode",["hybrid","visible","headless"],
      index=["hybrid","visible","headless"].index(st.session_state.settings.get("browser_mode","hybrid")))
    dry=c2.toggle("Dry-run: fill only, no submit",value=bool(st.session_state.settings.get("dry_run_default",True)))
    review=c3.toggle("Manual review before submit",value=bool(st.session_state.settings.get("manual_review_default",True)))
    c1,c2,c3=st.columns(3)
    limit=c1.slider("Queue limit",1,100,int(st.session_state.settings.get("daily_limit",20)))
    delay_min=c2.slider("Min delay sec",5,120,int(st.session_state.settings.get("delay_min",15)))
    delay_max=c3.slider("Max delay sec",10,300,max(int(st.session_state.settings.get("delay_max",40)),delay_min))
    pending=df[df["status"].isin(["Pending","Queued","Needs Manual"])].copy()
    if len(pending):
        pending["sort_score"]=pd.to_numeric(pending["confidence"],errors="coerce").fillna(0)
        pending=pending.sort_values("sort_score",ascending=False).head(limit)
    st.subheader(f"Queue preview ({len(pending)})")
    if len(pending): st.dataframe(pending[["company","role","category","portal","confidence","status","apply_link"]],use_container_width=True,hide_index=True)
    queue={"profile":st.session_state.profile_data,"answers":st.session_state.answers,
      "settings":{"mode":mode,"dry_run":dry,"manual_review":review,"auto_submit":bool(st.session_state.settings.get("auto_submit_default")),
        "daily_limit":limit,"delay_min":delay_min,"delay_max":delay_max,"max_steps":int(st.session_state.settings.get("max_form_steps",6))},
      "jobs":pending.to_dict("records")}
    c1,c2,c3=st.columns(3)
    c1.download_button("⬇ queue.json",json.dumps(queue,indent=2),"queue.json","application/json",disabled=bool(missing),use_container_width=True)
    c2.download_button("⬇ runner.py",runner_code(),"runner.py","text/x-python",use_container_width=True)
    if c3.button("📌 Mark preview as Queued",disabled=pending.empty,use_container_width=True):
        bulk_update(list(pending["id"]),"Queued"); st.rerun()
    st.code("pip install playwright rapidfuzz\nplaywright install chromium\npython runner.py",language="bash")
    st.subheader("📤 Import runner results.csv")
    up=st.file_uploader("Upload results.csv",type=["csv"],key="results_upload")
    if up and st.button("Import results"):
        res=pd.read_csv(up).fillna("").astype(str); updated=0
        for _,row in res.iterrows():
            link=norm_url(row.get("link","")); status=normalize_status(row.get("status",""))
            match=st.session_state.jobs[st.session_state.jobs["link"]==link]
            if len(match):
                job_id=match.iloc[0]["id"]
                if status=="Applied": mark_applied(job_id,remarks=row.get("detail","Runner applied"))
                else: update_job(job_id,{"status":status,"remarks":row.get("detail","")})
                updated+=1
        audit(f"Imported runner results: {updated} updated"); st.success(f"Updated {updated} jobs."); st.rerun()
def screen_apply_browser():
    st.header("🌐 Apply in Browser — Advanced")
    card("How login works","Click Open Job. Browser opens portal in new tab. If login is asked, login there manually. This app cannot type password into another website because browser security blocks it. Use temporary session helper for copy-paste, then Exit clears it.","🔐")
    df=st.session_state.jobs
    if df.empty: st.info("Upload jobs first."); return
    status_filter=st.multiselect("Show statuses",["Pending","Queued","Needs Manual","Filled","Applied"],default=["Pending","Queued","Needs Manual"])
    view=df[df["status"].isin(status_filter)] if status_filter else df
    if view.empty: st.success("No jobs in selected statuses."); view=df
    r=select_job(view,"browser_job","Select next job")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Category",r["category"]); c2.metric("Portal",r["portal"])
    c3.metric("Confidence",f"{r['confidence']}%"); c4.metric("Status",r["status"])
    st.write(f"**{r['company']} · {r['role']} · {r['location']} · {r['urgency']}**")
    c1,c2,c3=st.columns(3)
    c1.link_button("↗ Open Job Link",r["link"],use_container_width=True)
    c2.link_button("↗ Open Direct Apply Link",r["apply_link"] or r["link"],use_container_width=True)
    if c3.button("⏭ Next pending job",use_container_width=True):
        pending=df[df["status"]=="Pending"]
        later=pending[pending["id"]!=r["id"]]
        if len(later): st.session_state.selected_job_id=later.iloc[0]["id"]
        st.rerun()
    with st.expander("🔐 Temporary session login helper (not saved in local storage)",expanded=True):
        key=r["portal"]+"|"+r["company"]; saved=st.session_state.session_credentials.get(key,{})
        c1,c2=st.columns(2)
        username=c1.text_input("Username / Email for this session",saved.get("username",""),key="session_username")
        password=c2.text_input("Password for this session",saved.get("password",""),type="password",key="session_password")
        c1,c2,c3=st.columns(3)
        if c1.button("💾 Keep only for this session"):
            st.session_state.session_credentials[key]={"username":username,"password":password,
              "created_at":datetime.now().isoformat(timespec="seconds")}
            st.success("Kept in session only. It will not go to local storage.")
        if c2.button("🧹 Clear this login"):
            st.session_state.session_credentials.pop(key,None); st.rerun()
        if c3.button("🚪 Exit & clear all session logins"):
            st.session_state.session_credentials={}; st.success("All temporary session credentials cleared.")
        if saved:
            st.caption("Copy-paste helper:")
            st.code(saved.get("username",""),language="text"); st.code(saved.get("password",""),language="text")
        st.caption(f"Auto-clear after {st.session_state.settings.get('session_credential_minutes')} minutes in this app session.")
    st.subheader("✍ Copy-ready profile fields")
    p=st.session_state.profile_data
    cols=st.columns(3)
    for i,(label,value) in enumerate([("Full name",p["full_name"]),("Email",p["email"]),("Phone",p["phone"]),
      ("LinkedIn",p["linkedin"]),("Current CTC",p["current_ctc"]),("Expected CTC",p["expected_ctc"]),
      ("Notice period",p["notice_period"]),("Location",p["location"]),("Resume path",p["resume_local_path"])]):
        with cols[i%3]: st.text_input(label,value,key="copy_"+label)
    st.subheader("✅ After applying, mark here")
    with st.form("mark_applied_browser"):
        c1,c2,c3=st.columns(3)
        category=c1.selectbox("Job category",CATEGORIES,index=CATEGORIES.index(r["category"]) if r["category"] in CATEGORIES else len(CATEGORIES)-1)
        reminder=c2.date_input("Reminder date",value=date.today()+timedelta(days=int(st.session_state.settings.get("reminder_days",3))))
        status=c3.selectbox("Final status",["Applied","Needs Manual","Filled","Interview","Skipped","Rejected"])
        remarks=st.text_area("My remarks",r["remarks"],placeholder="Example: Applied through Naukri, resume uploaded, HR name, expected call...")
        reminder_note=st.text_input("Reminder note",r["reminder_note"],placeholder="Example: Follow up with HR")
        if st.form_submit_button("✅ Save status with date & time",type="primary"):
            if status=="Applied":
                mark_applied(r["id"],remarks=remarks,reminder_date=str(reminder),reminder_note=reminder_note,category=category)
            else:
                update_job(r["id"],{"status":status,"remarks":remarks,"reminder_date":str(reminder),
                  "reminder_note":reminder_note,"category":category})
            st.success("Saved. Tracker and reports updated."); st.rerun()

def filtered_jobs(df,prefix):
    c1,c2,c3,c4=st.columns(4)
    search=c1.text_input("Search company/role/remarks",key=prefix+"_search")
    statuses=c2.multiselect("Status",STATUSES,key=prefix+"_status")
    categories=c3.multiselect("Category",sorted(df["category"].unique()) if len(df) else [],key=prefix+"_category")
    portals=c4.multiselect("Portal",sorted(df["portal"].unique()) if len(df) else [],key=prefix+"_portal")
    out=df.copy()
    if search:
        mask=out.apply(lambda r:search.lower() in " ".join(str(r[k]) for k in ["company","role","remarks","notes","category"]).lower(),axis=1)
        out=out[mask]
    if statuses: out=out[out["status"].isin(statuses)]
    if categories: out=out[out["category"].isin(categories)]
    if portals: out=out[out["portal"].isin(portals)]
    return out
def screen_tracker():
    st.header("🗃 Advanced Tracker")
    df=st.session_state.jobs
    if df.empty: st.info("Upload jobs first."); return
    view=filtered_jobs(df,"tracker")
    st.caption(f"Showing {len(view)} of {len(df)} jobs")
    cols=["id","company","role","category","portal","status","priority","confidence","applied_on","applied_datetime",
          "follow_up","reminder_date","reminder_note","remarks","location","deadline","link"]
    edited=st.data_editor(view[cols].head(int(st.session_state.settings.get("tracker_page_size",50))),
      use_container_width=True,hide_index=True,disabled=["id","company","role","portal","confidence","link"],
      column_config={"status":st.column_config.SelectboxColumn("Status",options=STATUSES),
        "category":st.column_config.SelectboxColumn("Category",options=CATEGORIES),
        "link":st.column_config.LinkColumn("Job Link")},key="tracker_editor")
    if st.button("💾 Save tracker edits",type="primary"):
        for _,row in edited.iterrows():
            updates={k:row[k] for k in ["category","status","priority","applied_on","applied_datetime","follow_up",
              "reminder_date","reminder_note","remarks","location","deadline"]}
            if row["status"]=="Applied" and not row["applied_datetime"]:
                mark_applied(row["id"],remarks=row["remarks"],reminder_date=row["reminder_date"],
                  reminder_note=row["reminder_note"],category=row["category"])
            else: update_job(row["id"],updates)
        audit("Tracker edits saved"); st.success("Tracker saved."); st.rerun()
    st.subheader("⚡ Bulk actions")
    labels={r["id"]:job_label(r) for _,r in view.iterrows()}
    chosen=st.multiselect("Select jobs",list(view["id"]),format_func=lambda x:labels.get(x,x),key="bulk_jobs")
    c1,c2,c3,c4,c5=st.columns(5)
    for col,status in zip([c1,c2,c3,c4],["Queued","Applied","Interview","Skipped"]):
        if col.button(f"Mark {status}",disabled=not chosen,use_container_width=True):
            bulk_update(chosen,status); st.rerun()
    c5.download_button("⬇ Filtered Excel",excel_bytes({"Filtered Tracker":report_df(view)},"Filtered Tracker"),
      "filtered_tracker.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      use_container_width=True)
    st.subheader("🎴 Kanban board"); kanban_html(view)
    st.subheader("🔔 Reminders and follow-ups")
    rem=view[(view["reminder_date"]!="")|(view["follow_up"]!="")]
    if len(rem): st.dataframe(rem[["company","role","status","reminder_date","reminder_note","follow_up","remarks"]],use_container_width=True,hide_index=True)
    else: st.success("No reminders or follow-ups in filtered view.")
def screen_analytics():
    st.header("📈 Analytics & Reports")
    df=st.session_state.jobs
    if df.empty: st.info("Upload jobs first."); return
    c1,c2,c3,c4=st.columns(4)
    months=sorted([m for m in df["applied_on"].str[:7].unique() if m])
    month=c1.selectbox("Applied month",["All"]+months)
    company=c2.selectbox("Company",["All"]+sorted(df["company"].unique()))
    category=c3.selectbox("Category",["All"]+sorted(df["category"].unique()))
    status=c4.selectbox("Status",["All"]+STATUSES)
    view=df.copy()
    if month!="All": view=view[view["applied_on"].str[:7]==month]
    if company!="All": view=view[view["company"]==company]
    if category!="All": view=view[view["category"]==category]
    if status!="All": view=view[view["status"]==status]
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Filtered jobs",len(view)); c2.metric("Applied",int((view["status"]=="Applied").sum()))
    c3.metric("Interview",int((view["status"]=="Interview").sum())); c4.metric("Offer",int((view["status"]=="Offer").sum()))
    c1,c2=st.columns(2)
    with c1: chart_bar(view,"status","Status-wise")
    with c2: chart_donut(view,"category","Category-wise")
    c1,c2=st.columns(2)
    with c1: chart_bar(view,"company","Company-wise")
    with c2: chart_timeline(view)
    st.subheader("📅 Date-wise applied summary")
    st.dataframe(summary_by(view[view["applied_on"]!=""],"applied_on"),use_container_width=True,hide_index=True)
    st.subheader("🗓 Month-wise applied summary")
    month_df=view.copy(); month_df["applied_month"]=month_df["applied_on"].str[:7]
    st.dataframe(summary_by(month_df[month_df["applied_month"]!=""],"applied_month"),use_container_width=True,hide_index=True)
    st.download_button("⬇ Download filtered analytics Excel",
      excel_bytes({"Filtered Jobs":report_df(view),"Company Summary":summary_by(view,"company"),
        "Category Summary":summary_by(view,"category"),"Status Summary":summary_by(view,"status")},"Analytics Report"),
      "analytics_report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
def screen_export():
    st.header("📤 Export Center — 20 Excel Reports")
    card("Send to anyone","Export Applied Report or All-in-One Workbook. Receiver can filter date-wise, month-wise, company-wise, category-wise, portal-wise and status-wise.","📊")
    reports=all_reports(); names=list(reports.keys())
    for i in range(0,len(names),4):
        cols=st.columns(4)
        for col,name in zip(cols,names[i:i+4]):
            with col:
                st.markdown(f"**{name}**")
                st.caption(f"{len(reports[name])} rows")
                st.download_button("⬇ Excel",excel_bytes({name:reports[name]},name),
                  re.sub(r"[^A-Za-z0-9]+","_",name).lower()+".xlsx",
                  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",key="dl_"+name,use_container_width=True)
    st.download_button("📦 Download ALL 20 reports in one Excel workbook",excel_bytes(reports,"All Job Reports"),
      "job_application_all_reports.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",type="primary")
    st.subheader("💾 Backup / Restore")
    snap=snapshot()
    st.download_button("⬇ Full backup JSON",json.dumps(snap,indent=2),"job_applier_backup.json","application/json")
    up=st.file_uploader("Restore backup JSON",type=["json"],key="backup_restore")
    if up and st.button("Restore backup"):
        restore_snapshot(json.loads(up.read().decode("utf-8"))); audit("Backup restored"); st.rerun()
    st.subheader("📦 Deploy pack")
    if st.button("Build deploy ZIP"):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
            try: z.writestr("app.py",Path(__file__).read_text(encoding="utf-8"))
            except Exception: z.writestr("app.py","# app.py source unavailable in this runtime")
            z.writestr("requirements.txt","streamlit>=1.40\npandas>=2.2\nopenpyxl>=3.1\npypdf>=4.2\npython-docx>=1.1\nrapidfuzz>=3.9\nplotly>=5.22\n")
            z.writestr("requirements_local.txt","playwright>=1.45\nrapidfuzz>=3.9\n")
            z.writestr("runner.py",runner_code())
            z.writestr("README.md","# Job Application Management System v3\n\nApply fast. Track smart. Follow up with confidence.\n")
        st.download_button("⬇ job_applier_v3_deploy_pack.zip",buf.getvalue(),"job_applier_v3_deploy_pack.zip","application/zip")
def screen_headless():
    st.header("🤖 Headless Analysis")
    df=st.session_state.jobs
    card("Mode meaning","Headless = browser hidden, direct ATS only. Visible = browser open for login/captcha/OTP. Hybrid = headless first, visible fallback. No bypass.","🧠")
    if df.empty: st.info("Upload jobs first."); return
    rows=pd.DataFrame([headless_row(r) for _,r in df.iterrows()])
    st.dataframe(rows,use_container_width=True,hide_index=True)
    chart_bar(rows,"Recommended mode","Recommended mode count")
    st.download_button("⬇ Headless analysis Excel",excel_bytes({"Headless Analysis":rows},"Headless Analysis"),
      "headless_analysis.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

def screen_password_vault():
    st.header("🔑 Password Vault — Local Only")
    st.warning("Stored only in this browser local storage if Remember Password Vault is ON. No database, no server save. "
      "Browser local storage is not encrypted; anyone using this browser profile may access it. Delete manually anytime. "
      "For banking/main email, use a proper password manager instead.")
    template=pd.DataFrame([{"Company":"Naukri","Portal":"Naukri","Website":"https://www.naukri.com",
      "Username":"your@email.com","Password":"your-password","Notes":"Job portal login"}])
    c1,c2,c3=st.columns(3)
    c1.download_button("⬇ Password template Excel",excel_bytes({"Password Template":template},"Password Template"),
      "password_vault_template.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
    up=c2.file_uploader("Import filled template",type=["xlsx","csv"],key="password_import")
    if up and c3.button("📥 Import passwords",use_container_width=True):
        raw=pd.read_csv(up) if up.name.lower().endswith(".csv") else pd.read_excel(up)
        raw=raw.fillna("").astype(str); added=0
        for _,row in raw.iterrows():
            item={k:str(row.get(k,"") or "") for k in ["Company","Portal","Website","Username","Password","Notes"]}
            if item["Company"] or item["Username"]:
                item["id"]=uuid.uuid4().hex[:12]; st.session_state.password_vault.append(item); added+=1
        audit(f"Imported {added} password vault rows"); st.success(f"Imported {added} rows."); st.rerun()
    with st.form("password_add_form"):
        c1,c2,c3=st.columns(3)
        company=c1.text_input("Company / Portal name"); portal=c2.text_input("Portal")
        website=c3.text_input("Website")
        c1,c2,c3=st.columns(3)
        username=c1.text_input("Username / Email"); password=c2.text_input("Password",type="password"); notes=c3.text_input("Notes")
        if st.form_submit_button("➕ Add to local Password Vault",type="primary"):
            st.session_state.password_vault.append({"id":uuid.uuid4().hex[:12],"Company":company,"Portal":portal,
              "Website":website,"Username":username,"Password":password,"Notes":notes})
            audit("Password vault row added"); st.success("Added locally."); st.rerun()
    vault=st.session_state.password_vault
    st.subheader(f"Saved local logins ({len(vault)})")
    if not vault: st.info("No saved logins.")
    else:
        masked=pd.DataFrame([{**{k:v.get(k,"") for k in ["Company","Portal","Website","Username","Notes"]},"Password":"••••••••"} for v in vault])
        st.dataframe(masked,use_container_width=True,hide_index=True)
        labels={v["id"]:f"{v.get('Company','')} · {v.get('Username','')}" for v in vault}
        chosen=st.selectbox("Select login",list(labels.keys()),format_func=lambda x:labels[x],key="vault_select")
        item=next(v for v in vault if v["id"]==chosen)
        reveal=st.toggle("Reveal selected password",value=False)
        st.caption("Copy-paste fields:")
        st.code(item.get("Username",""),language="text")
        st.code(item.get("Password","") if reveal else "••••••••",language="text")
        c1,c2,c3=st.columns(3)
        if item.get("Website"): c1.link_button("↗ Open website",norm_url(item["Website"]),use_container_width=True)
        if c2.button("🗑 Delete selected login",use_container_width=True):
            st.session_state.password_vault=[v for v in vault if v["id"]!=chosen]; audit("Password vault row deleted"); st.rerun()
        if c3.button("🧹 Delete all vault logins",use_container_width=True):
            st.session_state.password_vault=[]; audit("Password vault cleared"); st.rerun()
        st.download_button("⬇ Export filled Password Vault Excel (sensitive)",
          excel_bytes({"Password Vault":pd.DataFrame(vault)},"Password Vault Export"),"password_vault_export.xlsx",
          "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
def screen_settings():
    st.header("⚙ Settings & 30 Configurations")
    st.caption("These settings save in browser local storage with your jobs/profile.")
    settings=dict(st.session_state.settings)
    for i in range(0,len(SETTINGS_META),3):
        cols=st.columns(3)
        for col,(key,label,kind,options) in zip(cols,SETTINGS_META[i:i+3]):
            with col:
                if kind=="bool": settings[key]=st.toggle(label,value=bool(settings.get(key)),key="set_"+key)
                elif kind=="select":
                    settings[key]=st.selectbox(label,options,index=options.index(settings.get(key)) if settings.get(key) in options else 0,key="set_"+key)
                elif kind=="slider":
                    lo,hi,default=options; settings[key]=st.slider(label,lo,hi,int(settings.get(key,default)),key="set_"+key)
    if settings!=st.session_state.settings:
        st.session_state.settings=settings; audit("Settings updated")
    st.subheader("💾 Local storage control")
    st.info(st.session_state.storage_status)
    c1,c2,c3=st.columns(3)
    if c1.button("💾 Save to local storage now",use_container_width=True):
        snap=snapshot(); queue_storage("save",snap,snapshot_hash(snap)); st.rerun()
    if c2.button("🗑 Delete browser local storage",use_container_width=True):
        queue_storage("delete"); st.rerun()
    if c3.button("🚪 Exit & clear session logins",use_container_width=True):
        st.session_state.session_credentials={}; st.success("Temporary session credentials cleared.")
    st.warning("Delete browser local storage removes saved jobs/profile/settings/password vault from this browser. "
      "Current screen data may auto-save again if Auto-save is ON; turn Auto-save OFF first if you want it to stay deleted.")
    st.subheader("🧹 Danger zone")
    c1,c2,c3=st.columns(3)
    if c1.button("Clear jobs",use_container_width=True): st.session_state.jobs=empty_jobs(); st.rerun()
    if c2.button("Clear duplicates",use_container_width=True): st.session_state.duplicates=empty_dups(); st.rerun()
    if c3.button("Clear password vault",use_container_width=True): st.session_state.password_vault=[]; st.rerun()
def screen_help():
    st.header("🎴 Help Cards & Feature Guide"); help_cards()
    cards=[("📥 Upload","Add Excel files again and again. New jobs accumulate; duplicates go to review."),
      ("📊 Dashboard","See progress, reminders, charts and next best job."),
      ("🎯 Match & Tailor","Understand ATS score and prepare cover letter/email."),
      ("🌐 Apply in Browser","Open link, login there, return and mark applied with remarks."),
      ("🤖 Queue & Runner","Direct ATS forms can auto-fill locally with Playwright."),
      ("🗃 Tracker","Edit status, category, remarks, reminder and applied date-time."),
      ("📈 Analytics","Date-wise, month-wise, company-wise and category-wise reports."),
      ("🔑 Password Vault","Local-only login helper with template import and manual delete."),
      ("⚙ 30 Configurations","Theme, animation, storage, runner, tracker and export settings.")]
    for i in range(0,len(cards),3):
        cols=st.columns(3)
        for col,(title,body) in zip(cols,cards[i:i+3]):
            with col: card(title,body,"✨")
    st.subheader("✅ All 75 features")
    st.dataframe(pd.DataFrame({"No":range(1,len(FEATURES)+1),"Feature":FEATURES}),use_container_width=True,hide_index=True)
    st.subheader("⚙ All 30 configurations")
    st.dataframe(pd.DataFrame([{"No":i+1,"Configuration":label,"Current value":str(st.session_state.settings.get(key))}
      for i,(key,label,_,_) in enumerate(SETTINGS_META)]),use_container_width=True,hide_index=True)
def main():
    init_state(); process_storage(); purge_expired_session_credentials(); apply_ui()
    df=st.session_state.jobs
    st.sidebar.title("💼 Job System v3")
    st.sidebar.caption("Apply fast. Track smart. Follow up with confidence.")
    st.sidebar.metric("Jobs",len(df)); st.sidebar.metric("Applied",int((df["status"]=="Applied").sum()) if len(df) else 0)
    st.sidebar.metric("Duplicates",len(st.session_state.duplicates))
    pct,_=profile_completeness(st.session_state.profile_data); st.sidebar.progress(pct/100,text=f"Profile {pct}%")
    st.sidebar.info(st.session_state.storage_status)
    if st.sidebar.button("💾 Save local now",use_container_width=True):
        snap=snapshot(); queue_storage("save",snap,snapshot_hash(snap)); st.rerun()
    if st.sidebar.button("🚪 Exit & clear session login",use_container_width=True):
        st.session_state.session_credentials={}; st.sidebar.success("Session credentials cleared.")
    screen=st.sidebar.radio("Open screen",["0 · Dashboard","1 · Upload & Duplicates","2 · Profile Vault",
      "3 · Match & Tailor","4 · Queue & Runner","4B · Apply in Browser","5 · Advanced Tracker",
      "6 · Analytics & Reports","7 · Export Center","8 · Headless Analysis","9 · Password Vault",
      "10 · Settings & 30 Configs","11 · Help Cards"],key="main_screen")
    st.sidebar.caption("75 features · 13 screens · 30 configurations · 20 Excel reports")
    if screen.startswith("0"): screen_dashboard()
    elif screen.startswith("1"): screen_upload()
    elif screen.startswith("2"): screen_profile()
    elif screen.startswith("3"): screen_match()
    elif screen.startswith("4B"): screen_apply_browser()
    elif screen.startswith("4"): screen_queue()
    elif screen.startswith("5"): screen_tracker()
    elif screen.startswith("6"): screen_analytics()
    elif screen.startswith("7"): screen_export()
    elif screen.startswith("8"): screen_headless()
    elif screen.startswith("9"): screen_password_vault()
    elif screen.startswith("10"): screen_settings()
    else: screen_help()
    maybe_autosave()
if __name__=="__main__":
    main()
