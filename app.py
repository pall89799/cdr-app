import hashlib
import json
import os
import random

import streamlit as st

st.set_page_config(page_title="CDR / BTS Analyser + Search", layout="wide")

# ============ WRAPPER ONLY - neeche dono apps ka code bilkul waisa hi hai ============
# Login / Register + Welcome + Mode buttons + Refresh - sirf isi header me.

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
_USERS_FILE = os.path.join(_APP_DIR, "users.json")


def _hash_pass(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


def _norm_mobile(m):
    m = (m or "").strip().replace(" ", "").replace("-", "")
    if m.startswith("+92"):
        m = "0" + m[3:]
    elif m.startswith("92") and len(m) == 12:
        m = "0" + m[2:]
    return m


def _load_users():
    try:
        if os.path.exists(_USERS_FILE):
            with open(_USERS_FILE, encoding="utf-8") as f:
                d = json.load(f)
                if isinstance(d, dict):
                    return d
    except Exception:
        pass
    return st.session_state.get("_users_fallback", {})


def _save_users(users):
    try:
        with open(_USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
    except Exception:
        st.session_state["_users_fallback"] = users


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = None

# ---------------- LOGIN / REGISTER PAGE ----------------
_WRAPPER_ADMIN_MOBILE = "03000508387"

# ---------------- LOGIN / REGISTER PAGE - naya design + Admin Approval ----------------
if not st.session_state.logged_in:
    st.markdown(
        """
        <style>
        .stApp { background: linear-gradient(160deg, #F4F7FB 0%, #EAF3EA 55%, #FFF8E1 100%); }
        .hazard { height: 20px; background: repeating-linear-gradient(-45deg, #046A38 0 24px, #FFC400 24px 48px); border-radius: 5px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
        .login-title { color: #046A38; font-size: 46px; font-weight: 900; letter-spacing: 2px; text-align: center; margin: 10px 0 0 0; }
        .login-sub { color: #8A6D00; font-size: 16px; font-weight: 800; letter-spacing: 5px; text-align: center; margin-bottom: 14px; }
        .warn-box { background: #FFF8E1; border-left: 6px solid #FFC400; border-top: 1px solid #FFE082; border-right: 1px solid #FFE082; border-bottom: 1px solid #FFE082; color: #4E342E; padding: 13px 15px; border-radius: 8px; font-size: 15px; font-weight: 700; }
        .urdu-line { color: #0B3D2E; font-size: 19px; font-weight: 800; text-align: center; margin: 12px 0 4px 0; }
        div[data-testid="stTextInput"] label { font-weight: 800 !important; color: #0B3D2E !important; font-size: 15px !important; letter-spacing: 0.5px; }
        div[data-testid="stTextInput"] input { border: 2px solid #046A38 !important; color: #111111 !important; font-size: 15px !important; font-weight: 600 !important; border-radius: 8px !important; background: #FFFFFF !important; }
        div[data-testid="stButton"] button { background: linear-gradient(90deg, #046A38, #00B894) !important; color: #FFFFFF !important; font-weight: 900 !important; font-size: 17px !important; padding: 12px 10px !important; border-radius: 10px !important; border: none !important; box-shadow: 0 6px 16px rgba(4,106,56,0.35) !important; }
        button[data-testid="stTab"] { font-weight: 800 !important; font-size: 18px !important; color: #0B3D2E !important; }
        button[data-testid="stTab"][aria-selected="true"] { color: #046A38 !important; border-bottom: 3px solid #046A38 !important; }
        </style>
        <div class="hazard"></div>Admin-03000508387 IFC RWP
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div class='login-title'>CDR / BTS ANALYSIS</div><div class='login-sub'>ONLY FOR LEAs</div>", unsafe_allow_html=True)
    st.markdown(
        """
        
        <div class="urdu-line">یہ سسٹم صرف مجاز پولیس اہلکاروں کے لیے ہے</div>
        """,
        unsafe_allow_html=True,
    )
    _c1, _c2, _c3 = st.columns([1, 1.6, 1])
    with _c2:
        _tab_login, _tab_reg = st.tabs(["🔓 LOGIN", "📝 REGISTER"])
        with _tab_login:
            _lm = st.text_input("MOBILE NUMBER", key="w_l_mobile")
            _lp = st.text_input("PASSWORD", type="password", key="w_l_pass")
            if st.button("🔓 ACCESS SYSTEM", key="w_login_btn", use_container_width=True):
                _users = _load_users()
                _lm_n = _norm_mobile(_lm.strip())
                _u = _users.get(_lm.strip()) or _users.get(_lm_n)
                if not _u:
                    for _k, _v in _users.items():
                        if _norm_mobile(_k) == _lm_n:
                            _u = _v
                            break
                if not _u:
                    st.error("Account not found - Register First")
                elif _u.get("password") != _hash_pass(_lp):
                    st.error("Wrong Password")
                elif _u.get("status", "approved") != "approved":
                    st.error(f"Pending Approval - Send Code {_u.get('device_code', '')} to Admin")
                else:
                    st.session_state.logged_in = True
                    st.session_state.user = {"name": _u.get("name", ""), "mobile": _lm.strip(), "role": _u.get("role", "user")}
                    st.rerun()
        with _tab_reg:
            _rn = st.text_input("FULL NAME", key="w_r_name")
            _rm = st.text_input("MOBILE NUMBER", key="w_r_mobile")
            _rc = st.text_input("CNIC NUMBER", key="w_r_cnic")
            _rp = st.text_input("PASSWORD", type="password", key="w_r_pass")
            if st.button("📝 REGISTER", key="w_reg_btn", use_container_width=True):
                if not _rn.strip() or not _rm.strip() or not _rc.strip() or not _rp:
                    st.error("Fill all Fields")
                else:
                    _users = _load_users()
                    _rm_n = _norm_mobile(_rm.strip())
                    _dup = any(_norm_mobile(_k) == _rm_n for _k in _users)
                    if _dup:
                        st.error("An account already exists with this mobile number")
                    elif _rm_n == _WRAPPER_ADMIN_MOBILE:
                        _users[_rm_n] = {"name": _rn.strip(), "mobile": _rm_n, "cnic": _rc.strip(), "password": _hash_pass(_rp), "device_code": "", "status": "approved", "role": "admin"}
                        _save_users(_users)
                        st.session_state.logged_in = True
                        st.session_state.user = {"name": _rn.strip(), "mobile": _rm_n, "role": "admin"}
                        st.success("Admin Account Created - Welcome!")
                        st.rerun()
                    else:
                        _code = f"D-{random.randint(100000, 999999)}"
                        _users[_rm_n] = {"name": _rn.strip(), "mobile": _rm_n, "cnic": _rc.strip(), "password": _hash_pass(_rp), "device_code": _code, "status": "pending", "role": "user"}
                        _save_users(_users)
                        st.success("Account Created! Send Code to Admin")
                        st.code(_code)
                        st.info("Admin ke allow karne ke baad hi login hoga.")
    st.markdown("<div class='hazard' style='margin-top:18px;'></div>", unsafe_allow_html=True)
    st.stop()

# ---------------- DASHBOARD - left menu, right window (tasveer jaisa) ----------------
_u = st.session_state.user or {}
_welcome_name = _u.get("name", "")
_welcome_mobile = _u.get("mobile", "")
_welcome_initial = (_welcome_name.strip()[:1] or "?").upper()

# ---------------- ADMIN - Pending Approvals (sirf admin ko nazar aayega) ----------------
if _u.get("role") == "admin" or _norm_mobile(_welcome_mobile) == _WRAPPER_ADMIN_MOBILE:
    _all_users = _load_users()
    _pending = [u for u in _all_users.values() if u.get("status") == "pending"]
    st.markdown("### 👑 ADMIN - Pending Approvals")
    if not _pending:
        st.success("No pending requests")
    else:
        for _p in _pending:
            st.markdown(f"**{_p.get('name', '')} | {_p.get('mobile', '')} | CNIC: {_p.get('cnic', '')}**")
            st.code(_p.get("device_code", ""))
            _ac1, _ac2 = st.columns(2)
            with _ac1:
                if st.button(f"✅ Approve {_p.get('name', '')}", key=f"ap_{_p.get('mobile', '')}"):
                    _all_users[_p.get("mobile", "")]["status"] = "approved"
                    _save_users(_all_users)
                    st.rerun()
            with _ac2:
                if st.button(f"❌ Reject {_p.get('name', '')}", key=f"rj_{_p.get('mobile', '')}"):
                    _all_users.pop(_p.get("mobile", ""), None)
                    _save_users(_all_users)
                    st.rerun()


st.markdown(
    f"""
    <div style="background: linear-gradient(90deg, #0B3D91 0%, #1E6BFF 35%, #00B894 70%, #FF7A00 100%); padding: 12px 18px; border-radius: 12px; color: white; font-size: 19px; font-weight: 800; box-shadow: 0 6px 18px rgba(0,0,0,0.25);">
    👋 Welcome, {_welcome_name} &nbsp; <span style="font-size:14px; font-weight:600; opacity:0.92;">| {_welcome_mobile}</span>
    </div>
    <div style="color:#5A6B8C; font-size:14px; margin: 6px 0 2px 4px;">Choose a tool from the menu on the left.</div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    """
    <style>
    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #060D24 0%, #0A1633 60%, #0E2A52 100%); border: none !important; box-shadow: none !important; }
    section[data-testid="stSidebar"] > div { display: flex; flex-direction: column; justify-content: center; height: 110%; }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] > div { display: flex; flex-direction: column; gap: 10px; }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label { border-radius: 10px; padding: 12px 12px; color: white !important; font-weight: 800; font-size: 15px; }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] > div:nth-child(1) label { background: linear-gradient(90deg, #1F4E78, #2E75B6) !important; }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] > div:nth-child(2) label { background: linear-gradient(90deg, #2E75B6, #5B9BD5) !important; }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] > div:nth-child(3) label { background: linear-gradient(90deg, #163A5E, #1F4E78) !important; }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label > div:first-child { display: none; }
    section[data-testid="stSidebar"] div[data-testid="stButton"] button { background: linear-gradient(90deg, #1F4E78, #2E75B6) !important; color: white !important; font-weight: 800 !important; border: none !important; border-radius: 10px !important; box-shadow: 0 4px 10px rgba(0,0,0,0.3) !important; }
    </style>
    <div style="text-align:center; padding: 6px 0 10px 0;">
      <div style="color:#FCD200; font-size:22px; font-weight:900; letter-spacing:1px;">📡 CDR ANALYSIS</div>
      <div style="color:#7FB9FF; font-size:11px; font-weight:700; letter-spacing:3px;">ONLY FOR LEAs</div>
    </div>
    <div style="background: linear-gradient(90deg, #1F4E78, #2E75B6); padding: 8px; border-radius: 10px; color: white; font-weight: 900; text-align: center; letter-spacing: 1px; font-size: 13px; margin-bottom: 12px;">SELECT TOOL</div>
    """,
    unsafe_allow_html=True,
)
_VIEW_LABEL = st.sidebar.radio(
    "SELECT TOOL",
    ["📊 CDR Analyser", "🔍 InfoFinder", "📦 Bulk Search"],
    index=0,
    key="main_view",
    label_visibility="collapsed",
)
_VIEW_CODE = {"🔍 InfoFinder": "INFOFINDER", "📊 CDR Analyser": "CDR", "📦 Bulk Search": "BULK"}[_VIEW_LABEL]

# Refresh - sirf CDR / BTS mode me - analysed data foran clear, dobara login nahi
if _VIEW_CODE == "CDR":
    if st.sidebar.button("🔄 REFRESH / CLEAR DATA", key="wrapper_refresh", use_container_width=True):
        _keep = {"logged_in", "user", "main_view", "_users_fallback"}
        for _k in list(st.session_state.keys()):
            if _k not in _keep:
                del st.session_state[_k]
        st.rerun()

if st.sidebar.button("🚪 LOGOUT", key="wrapper_logout", use_container_width=True):
    for _k in list(st.session_state.keys()):
        del st.session_state[_k]
    st.rerun()

# User card - sidebar ke neechay, tasveer jaisa
st.sidebar.markdown("---")
st.sidebar.markdown(
    f"""
    <div style="display:flex; align-items:center; gap:10px; background: rgba(255,255,255,0.08); border-radius: 10px; padding: 10px 12px;">
      <div style="width:38px; height:38px; border-radius:50%; background: linear-gradient(135deg, #1F4E78, #2E75B6); color:white; font-size:19px; font-weight:900; display:flex; align-items:center; justify-content:center;">{_welcome_initial}</div>
      <div>
        <div style="color:white; font-weight:800; font-size:15px;">{_welcome_name}</div>
        <div style="color:#9FB6E8; font-size:12px;">{_welcome_mobile}</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if _VIEW_CODE in ("INFOFINDER", "BULK"):
    import os
    import streamlit as st
    import pandas as pd

    BASE = r"H:\CDR080122\CDR280322"
    if not os.path.exists(BASE):
        BASE = r"H:\cdrdb080122\cdr280322"

    # st.set_page_config(page_title="CDR Search", layout="wide")
    st.html("<div style='background:linear-gradient(100deg,#163A5E,#1F4E78 55%,#2E75B6);padding:20px 22px;border-radius:16px;color:white;box-shadow:0 8px 22px rgba(31,78,120,.35);border:1px solid rgba(255,255,255,.25);margin-bottom:16px'><div style='font-size:24px;font-weight:900;letter-spacing:.5px;text-align:center'>MOBILE / CNIC SEARCH ENGINE</div><div style='text-align:center;opacity:.9;font-size:14px;margin-top:4px'>Search Mobile No & Picture</div><div style='text-align:center;margin-top:12px;display:flex;gap:8px;justify-content:center;flex-wrap:wrap'><span style='background:rgba(255,255,255,.16);padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700'>PTCL</span><span style='background:rgba(255,255,255,.16);padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700'>Jazz</span><span style='background:rgba(255,255,255,.16);padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700'>Ufone</span><span style='background:rgba(255,255,255,.16);padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700'>Telenor</span><span style='background:rgba(255,255,255,.16);padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700'>Zong</span><span style='background:rgba(255,255,255,.16);padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700'>Warid</span></div></div>")
    

    # ---------- Clean ----------
    def clean_mobile(m):
        m = str(m).strip().replace(" ", "").replace("-", "")
        if m.endswith(".0"):
            m = m[:-2]
        if "E" in m.upper():
            try:
                m = str(int(float(m)))
            except:
                pass
        return m

    def mobile_variants(m):
        m = clean_mobile(m).lstrip("+")
        v = set()
        if m.startswith("923"):
            v.add(m[2:]); v.add("0"+m[2:]); v.add(m)
        elif m.startswith("03"):
            v.add(m[1:]); v.add(m); v.add("92"+m[1:])
        elif m.startswith("3"):
            v.add(m); v.add("0"+m); v.add("92"+m)
        else:
            v.add(m)
        return list(v)

    def clean_cnic(c):
        c = str(c).strip().replace("-", "").replace(" ", "")
        if c.endswith(".0"):
            c = c[:-2]
        if "E" in c.upper():
            try:
                c = str(int(float(c)))
            except:
                pass
        return c

    def normalize(d):
        nd = {"Mobile": "", "Name": "", "Cnic": "", "Address": ""}
        for k, v in d.items():
            if v is None:
                continue
            kl = str(k).strip().lower().replace(" ", "").replace("_", "")
            if kl in ("mobile", "mobileno", "mobilenumber", "phone", "phoneno"):
                nd["Mobile"] = clean_mobile(v)
            elif kl in ("name", "fullname", "personname", "subscribername"):
                nd["Name"] = str(v).strip()
            elif kl in ("cnic", "cnicno", "cnicnumber", "cnicnum", "idcard", "idcardno"):
                nd["Cnic"] = clean_cnic(v)
            elif kl in ("address", "addr", "homeaddress", "permanentaddress"):
                nd["Address"] = str(v).strip()
        return nd

    # ---------- Verisys index - pehli dafa ek walk, baad me foran (dash / bina dash sab) ----------
    def _verisys_index():
        if "_verisys_index_v1" in st.session_state:
            return st.session_state["_verisys_index_v1"]
        verisys = os.path.join(BASE, "verisys")
        if not os.path.exists(verisys):
            for root, dirs, files in os.walk(BASE):
                if os.path.basename(root).lower() == "verisys":
                    verisys = root
                    break
        idx = {}
        if os.path.exists(verisys):
            for root, dirs, files in os.walk(verisys):
                # Verisys ke andar SARI folders me dhoondo - date wali ho ya "CNIC DATA" jaisi
                for f in files:
                    name_only = os.path.splitext(f.strip())[0].strip().replace("-", "").replace(" ", "")
                    if name_only.endswith(".0"):
                        name_only = name_only[:-2]
                    idx.setdefault(name_only, []).append(os.path.join(root, f))
        st.session_state["_verisys_index_v1"] = idx
        return idx

    def find_pic(cnic):
        cnic = clean_cnic(cnic)
        if len(cnic) != 13 or not cnic.isdigit():
            return None
        idx = _verisys_index()
        _all = []
        for _k, _v in idx.items():
            if _k == cnic or _k.startswith(cnic):
                _all.extend(_v)
        return _all

    def show_pic_file(_pic):
        """Image ho to dikhao (bari ho to choti karke), PDF / aur file ho to download button.
        Kisi bhi file par error se app nahi rukegi."""
        import os as _os
        _name = _os.path.basename(str(_pic))
        _ext = _os.path.splitext(_name)[1].lower()
        if _ext in (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tif", ".tiff"):
            try:
                from PIL import Image as _Image
                _Image.MAX_IMAGE_PIXELS = None
                _im = _Image.open(_pic)
                _im.load()
                if _im.mode not in ("RGB", "L"):
                    _im = _im.convert("RGB")
                if _im.width > 1400:
                    _im.thumbnail((1400, 10000))
                st.image(_im, width=700)
                return
            except Exception:
                pass
        # PDF ya jo image na khulay - download button, error nahi
        try:
            with open(_pic, "rb") as _f:
                _data = _f.read()
            st.download_button(f"⬇️ Download {_name}", _data, file_name=_name,
                               key="dl_" + str(abs(hash(str(_pic)))))
        except Exception:
            st.caption(f"File could not be opened: {_name}")

    def find_pics(cnics):
        # BULK - Verisys ko SIRF EK DAFA walk karo, saare CNIC ki pics ek sath dhoondo
        want = set()
        for c in cnics:
            cc = clean_cnic(c)
            if len(cc) == 13 and cc.isdigit():
                want.add(cc)
        if not want:
            return {}
        idx = _verisys_index()
        return {c: list(idx.get(c, [])) for c in want if idx.get(c)}


    # ---------- SQL Search - CDRDB (Jazz / Ufone / Warid / Zong) - Telenor baad me ----------
    # Aap wale rules hi use hote hain: clean_cnic (BINA dash), mobile_variants, normalize
    # SQL me nahi mila to neeche wala file search (search_access) khud chalega
    def search_sql(search_val, is_cnic):
        results = []
        try:
            import pyodbc
        except:
            return results
        conn = None
        try:
            for drv in ("{ODBC Driver 17 for SQL Server}", "{ODBC Driver 18 for SQL Server}", "{SQL Server}"):
                try:
                    conn = pyodbc.connect(f"DRIVER={drv};SERVER=localhost;DATABASE=CDRDB;Trusted_Connection=yes;")
                    break
                except Exception:
                    continue
            if conn is None:
                return results
            cur = conn.cursor()
            tables = ["Jazz_All", "Ufone_All", "Warid_All", "Zong_All", "Telenor_All"]
            if is_cnic:
                vals = [search_val, search_val + ".0"]  # CNIC BINA dash ke - data me bhi bina dash ke hai
                search_key = "cnic"
            else:
                vs = mobile_variants(search_val)
                vals = vs + [v + ".0" for v in vs]
                search_key = "mobile"
            # Column naam kisi bhi case / variant me ho (Cnic / CNIC / CnicNo) - sab chalega
            VAR = {
                "mobile": ("mobile", "mobileno", "mobilenumber", "phone", "phoneno"),
                "name": ("name", "fullname", "personname", "subscribername"),
                "cnic": ("cnic", "cnicno", "cnicnumber", "cnicnum", "idcard", "idcardno"),
                "address": ("address", "addr", "homeaddress", "permanentaddress"),
            }
            def _pick(colmap, key):
                for v in VAR[key]:
                    if v in colmap:
                        return colmap[v]
                return None
            _col_cache = st.session_state.setdefault("_sql_cols_cache", {})
            for tbl in tables:
                try:
                    if tbl in _col_cache:
                        cols = _col_cache[tbl]
                    else:
                        cols = [r[0] for r in cur.execute(
                            f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{tbl}'").fetchall()]
                        _col_cache[tbl] = cols
                    colmap = {str(c).strip().lower().replace(" ", "").replace("_", ""): c for c in cols}
                    col = _pick(colmap, search_key)
                    if not col:
                        continue
                    show = []
                    for w in ["mobile", "name", "cnic", "address"]:
                        pc = _pick(colmap, w)
                        if pc and pc not in show:
                            show.append(pc)
                    ph = ",".join("?" for _ in vals)
                    cur.execute(f"SELECT TOP 50 {', '.join('[' + c + ']' for c in show)} FROM dbo.[{tbl}] WHERE [{col}] IN ({ph})", vals)
                    for row in cur.fetchall():
                        d = dict(zip(show, row))
                        nd = normalize(d)
                        nd["DB Name"] = tbl
                        results.append(nd)
                        if len(results) >= 50:
                            break
                except Exception:
                    continue
                if len(results) >= 50:
                    break
            # ---------- PTCL - sirf jab main tables me na mile, warna extra query se slow hota tha ----------
            if True:  # PTCL hamesha dhoondo - mobile tables me milne par bhi
                try:
                    if is_cnic:
                        _pcnic = str(search_val).replace("-", "").replace(" ", "").strip()
                        if _pcnic.endswith(".0"):
                            _pcnic = _pcnic[:-2]
                        _one = [_pcnic, _pcnic + ".0"]
                        _ph = ",".join("?" for _ in _one)
                        _pwhere = "(REPLACE(REPLACE(CAST([CNIC_NTN] AS NVARCHAR(30)), '-', ''), ' ', '') IN (" + _ph + ") OR [CNIC_NTN] IN (" + _ph + "))"
                        _pparams = _one * 2
                    else:
                        _base = []
                        for _v in list(vals):
                            _vv = str(_v).replace("-", "").replace(" ", "").strip()
                            if _vv.endswith(".0"):
                                _vv = _vv[:-2]
                            if not _vv:
                                continue
                            _base.append(_vv)
                            if _vv.startswith("0") and len(_vv) in (10, 11):
                                _base.append(_vv[1:])
                            elif not _vv.startswith("0") and len(_vv) in (9, 10):
                                _base.append("0" + _vv)
                            if _vv.startswith("92") and len(_vv) >= 11:
                                _base.append(_vv[2:])
                                _base.append("0" + _vv[2:])
                        _base = list(dict.fromkeys([b for b in _base if b]))
                        _one = _base + [b + ".0" for b in _base]
                        _ph = ",".join("?" for _ in _one)
                        _nm = "REPLACE(REPLACE(CAST([MOBILE_NO] AS NVARCHAR(30)), '-', ''), ' ', '')"
                        _nd = "REPLACE(REPLACE(CAST([MDN] AS NVARCHAR(30)), '-', ''), ' ', '')"
                        _pwhere = "((" + _nm + " IN (" + _ph + ") OR " + _nd + " IN (" + _ph + ")) OR ([MOBILE_NO] IN (" + _ph + ") OR [MDN] IN (" + _ph + ")))"
                        _pparams = _one * 4
                    cur.execute(f"SELECT TOP 50 [MDN], [CUSTOMER_NAME], [FATHER_NAME], [ADDRESS1], [CNIC_NTN], [MOBILE_NO] FROM dbo.[PTCL_All] WHERE {_pwhere}", _pparams)
                    _ptcl_rows = cur.fetchall()
                    # PTCL ke record sab se oopar rakho taake 50 wali bheer me gum na hon
                    _ptcl_start = len(results)
                    for _row in _ptcl_rows:
                        _mdn, _cname, _fname, _addr, _cnic, _mob = _row
                        _nd = {
                            "Mobile": clean_mobile(_mob) if _mob is not None else "",
                            "MDN": clean_mobile(_mdn) if _mdn is not None else "",
                            "Name": str(_cname).strip() if _cname is not None else "",
                            "Father Name": str(_fname).strip() if _fname is not None else "",
                            "Cnic": clean_cnic(_cnic) if _cnic is not None else "",
                            "Address": str(_addr).strip() if _addr is not None else "",
                            "DB Name": "PTCL_All",
                        }
                        results.append(_nd)
                    # PTCL walay record oopar le aao
                    results[:] = results[_ptcl_start:] + results[:_ptcl_start]
                except Exception as _ptcl_err:
                    st.caption(f"PTCL search error: {_ptcl_err}")
            conn.close()
        except Exception:
            pass
        return results

    # ---------- SQL Bulk - InfoFinder jaisa - tamam numbers AIK HI DAFA, har table sirf ek query ----------
    def search_sql_bulk(nums):
        # Returns (results, found_inputs) - found_inputs = wo raw numbers jo SQL me mil gaye
        results = []
        found = set()
        _cnic_map = {}
        _mob_map = {}
        for n in nums:
            _mm = clean_mobile(n)
            if len(_mm) == 13 and _mm.isdigit():
                _cnic_map.setdefault(clean_cnic(n), []).append(n)
            else:
                _forms = set()
                for _v in mobile_variants(n):
                    _vv = str(_v).replace("-", "").replace(" ", "").strip()
                    if _vv.endswith(".0"):
                        _vv = _vv[:-2]
                    if not _vv:
                        continue
                    _forms.add(_vv)
                    if _vv.startswith("0") and len(_vv) in (10, 11):
                        _forms.add(_vv[1:])
                    elif not _vv.startswith("0") and len(_vv) in (9, 10):
                        _forms.add("0" + _vv)
                    if _vv.startswith("92") and len(_vv) >= 11:
                        _forms.add(_vv[2:])
                        _forms.add("0" + _vv[2:])
                _mob_map[n] = _forms
        try:
            import pyodbc
        except:
            return results, found
        conn = None
        try:
            for drv in ("{ODBC Driver 17 for SQL Server}", "{ODBC Driver 18 for SQL Server}", "{SQL Server}"):
                try:
                    conn = pyodbc.connect(f"DRIVER={drv};SERVER=localhost;DATABASE=CDRDB;Trusted_Connection=yes;")
                    break
                except Exception:
                    continue
            if conn is None:
                return results, found
            cur = conn.cursor()
            tables = ["Jazz_All", "Ufone_All", "Warid_All", "Zong_All", "Telenor_All"]
            VAR = {
                "mobile": ("mobile", "mobileno", "mobilenumber", "phone", "phoneno"),
                "name": ("name", "fullname", "personname", "subscribername"),
                "cnic": ("cnic", "cnicno", "cnicnumber", "cnicnum", "idcard", "idcardno"),
                "address": ("address", "addr", "homeaddress", "permanentaddress"),
            }
            def _pick(colmap, key):
                for v in VAR[key]:
                    if v in colmap:
                        return colmap[v]
                return None
            _col_cache = st.session_state.setdefault("_sql_cols_cache", {})
            for tbl in tables:
                try:
                    if tbl in _col_cache:
                        cols = _col_cache[tbl]
                    else:
                        cols = [r[0] for r in cur.execute(
                            f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{tbl}'").fetchall()]
                        _col_cache[tbl] = cols
                    colmap = {str(c).strip().lower().replace(" ", "").replace("_", ""): c for c in cols}
                    show = []
                    for w in ["mobile", "name", "cnic", "address"]:
                        pc = _pick(colmap, w)
                        if pc and pc not in show:
                            show.append(pc)
                    if _cnic_map:
                        col = _pick(colmap, "cnic")
                        if col:
                            _vals = []
                            for _k in _cnic_map:
                                _vals.append(_k)
                                _vals.append(_k + ".0")
                            _ph = ",".join("?" for _ in _vals)
                            cur.execute(f"SELECT TOP 200 {', '.join('[' + c + ']' for c in show)} FROM dbo.[{tbl}] WHERE [{col}] IN ({_ph})", _vals)
                            for row in cur.fetchall():
                                d = dict(zip(show, row))
                                nd = normalize(d)
                                nd["DB Name"] = tbl
                                results.append(nd)
                                _rc = clean_cnic(nd.get("Cnic", ""))
                                for _orig in _cnic_map.get(_rc, []):
                                    found.add(_orig)
                    if _mob_map:
                        col = _pick(colmap, "mobile")
                        if col:
                            _all_forms = set()
                            for _fs in _mob_map.values():
                                _all_forms |= _fs
                            _vals = []
                            for _f in _all_forms:
                                _vals.append(_f)
                                _vals.append(_f + ".0")
                            _ph = ",".join("?" for _ in _vals)
                            cur.execute(f"SELECT TOP 200 {', '.join('[' + c + ']' for c in show)} FROM dbo.[{tbl}] WHERE [{col}] IN ({_ph})", _vals)
                            for row in cur.fetchall():
                                d = dict(zip(show, row))
                                nd = normalize(d)
                                nd["DB Name"] = tbl
                                results.append(nd)
                                _rm = clean_mobile(nd.get("Mobile", ""))
                                for _orig, _fs in _mob_map.items():
                                    if _rm in _fs:
                                        found.add(_orig)
                except Exception:
                    continue
            try:
                if _cnic_map:
                    _one = []
                    for _k in _cnic_map:
                        _one.append(_k)
                        _one.append(_k + ".0")
                    _ph = ",".join("?" for _ in _one)
                    _pwhere = "(REPLACE(REPLACE(CAST([CNIC_NTN] AS NVARCHAR(30)), '-', ''), ' ', '') IN (" + _ph + ") OR [CNIC_NTN] IN (" + _ph + "))"
                    cur.execute(f"SELECT TOP 200 [MDN], [CUSTOMER_NAME], [FATHER_NAME], [ADDRESS1], [CNIC_NTN], [MOBILE_NO] FROM dbo.[PTCL_All] WHERE {_pwhere}", _one * 2)
                    for _row in cur.fetchall():
                        _mdn, _cname, _fname, _addr, _cnic, _mob = _row
                        _nd = {
                            "Mobile": clean_mobile(_mob) if _mob is not None else "",
                            "MDN": clean_mobile(_mdn) if _mdn is not None else "",
                            "Name": str(_cname).strip() if _cname is not None else "",
                            "Father Name": str(_fname).strip() if _fname is not None else "",
                            "Cnic": clean_cnic(_cnic) if _cnic is not None else "",
                            "Address": str(_addr).strip() if _addr is not None else "",
                            "DB Name": "PTCL_All",
                        }
                        results.append(_nd)
                        _rc = clean_cnic(_nd.get("Cnic", ""))
                        for _orig in _cnic_map.get(_rc, []):
                            found.add(_orig)
                if _mob_map:
                    _all_forms = set()
                    for _fs in _mob_map.values():
                        _all_forms |= _fs
                    _one = []
                    for _f in _all_forms:
                        _one.append(_f)
                        _one.append(_f + ".0")
                    _ph = ",".join("?" for _ in _one)
                    _nm = "REPLACE(REPLACE(CAST([MOBILE_NO] AS NVARCHAR(30)), '-', ''), ' ', '')"
                    _nd2 = "REPLACE(REPLACE(CAST([MDN] AS NVARCHAR(30)), '-', ''), ' ', '')"
                    _pwhere = "((" + _nm + " IN (" + _ph + ") OR " + _nd2 + " IN (" + _ph + ")) OR ([MOBILE_NO] IN (" + _ph + ") OR [MDN] IN (" + _ph + ")))"
                    cur.execute(f"SELECT TOP 200 [MDN], [CUSTOMER_NAME], [FATHER_NAME], [ADDRESS1], [CNIC_NTN], [MOBILE_NO] FROM dbo.[PTCL_All] WHERE {_pwhere}", _one * 4)
                    for _row in cur.fetchall():
                        _mdn, _cname, _fname, _addr, _cnic, _mob = _row
                        _nd = {
                            "Mobile": clean_mobile(_mob) if _mob is not None else "",
                            "MDN": clean_mobile(_mdn) if _mdn is not None else "",
                            "Name": str(_cname).strip() if _cname is not None else "",
                            "Father Name": str(_fname).strip() if _fname is not None else "",
                            "Cnic": clean_cnic(_cnic) if _cnic is not None else "",
                            "Address": str(_addr).strip() if _addr is not None else "",
                            "DB Name": "PTCL_All",
                        }
                        results.append(_nd)
                        for _orig, _fs in _mob_map.items():
                            if clean_mobile(_nd.get("Mobile", "")) in _fs or clean_mobile(_nd.get("MDN", "")) in _fs:
                                found.add(_orig)
            except Exception:
                pass
            conn.close()
        except Exception:
            pass
        return results, found

    # ---------- Access Search ----------
    def search_access(search_val, is_cnic):
        results = []
        acc_files = []
        for root, dirs, files in os.walk(BASE):
            if "verisys" in root.lower():
                continue
            for f in files:
                if f.lower().endswith((".accdb", ".mdb")) and "database_finder" not in f.lower():
                    acc_files.append(os.path.join(root, f))
        acc_files = sorted(acc_files)
        try:
            import pyodbc
        except:
            st.error("pyodbc not found - pip install pyodbc")
            return results
        for fp in acc_files:
            try:
                conn = pyodbc.connect(r"Driver={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + fp + ";", timeout=5)
                cur = conn.cursor()
                try:
                    tables = [r.table_name for r in cur.tables(tableType='TABLE') if not r.table_name.startswith("MSys")]
                except:
                    tables = []
                for tbl in tables:
                    try:
                        cols = [c.column_name for c in cur.columns(table=tbl)]
                        mobile_col = None
                        cnic_col = None
                        for c in cols:
                            if c.lower() in ("mobile", "mobileno", "mobilenumber", "phone"):
                                mobile_col = c
                            if c.lower() in ("cnic", "cnicno", "cnicnumber", "cnicnum"):
                                cnic_col = c
                        rows = []
                        cnames = cols
                        if is_cnic:
                            if not cnic_col:
                                continue
                            try:
                                cur.execute(f"SELECT TOP 20 * FROM [{tbl}] WHERE [{cnic_col}] = ?", (search_val,))
                                rows = cur.fetchall()
                                cnames = [d[0] for d in cur.description] if cur.description else cols
                            except:
                                rows = []
                            if not rows:
                                try:
                                    cur.execute(f"SELECT TOP 20 * FROM [{tbl}] WHERE [{cnic_col}] = ?", (int(search_val),))
                                    rows = cur.fetchall()
                                    cnames = [d[0] for d in cur.description] if cur.description else cols
                                except:
                                    rows = []
                            if not rows:
                                try:
                                    cur.execute(f"SELECT TOP 20 * FROM [{tbl}] WHERE CStr([{cnic_col}]) = ?", (search_val,))
                                    rows = cur.fetchall()
                                    cnames = [d[0] for d in cur.description] if cur.description else cols
                                except:
                                    rows = []
                            if not rows:
                                try:
                                    cur.execute(f"SELECT TOP 5000 * FROM [{tbl}]")
                                    allrows = cur.fetchall()
                                    cn2 = [d[0] for d in cur.description] if cur.description else cols
                                    try:
                                        ci = cn2.index(cnic_col)
                                    except:
                                        ci = -1
                                    if ci >= 0:
                                        for r in allrows:
                                            if r[ci] is not None and clean_cnic(r[ci]) == search_val:
                                                rows.append(r)
                                                if len(rows) >= 20:
                                                    break
                                        cnames = cn2
                                except:
                                    pass
                        else:
                            if not mobile_col:
                                continue
                            vs = mobile_variants(search_val)
                            ph = ",".join(["?"] * len(vs))
                            try:
                                cur.execute(f"SELECT TOP 20 * FROM [{tbl}] WHERE [{mobile_col}] IN ({ph})", vs)
                                rows = cur.fetchall()
                                cnames = [d[0] for d in cur.description] if cur.description else cols
                            except:
                                rows = []
                            if not rows:
                                try:
                                    for vv in vs:
                                        cur.execute(f"SELECT TOP 20 * FROM [{tbl}] WHERE CStr([{mobile_col}]) = ?", (vv,))
                                        rr = cur.fetchall()
                                        if rr:
                                            rows.extend(rr)
                                            cnames = [d[0] for d in cur.description] if cur.description else cols
                                            if len(rows) >= 20:
                                                break
                                except:
                                    pass
                        for r in rows:
                            d = dict(zip(cnames, r))
                            nd = normalize(d)
                            nd["DB Name"] = os.path.basename(fp)
                            results.append(nd)
                            if len(results) >= 50:
                                break
                    except:
                        continue
                conn.close()
            except:
                continue
            if len(results) >= 50:
                break
        return results

    # ---------- Excel / CSV / TXT Search ----------
    def search_excel_csv(search_val, is_cnic):
        results = []
        files = []
        for root, dirs, fns in os.walk(BASE):
            if "verisys" in root.lower():
                continue
            for f in fns:
                if f.lower().endswith((".xlsx", ".xls", ".csv", ".txt")):
                    files.append(os.path.join(root, f))
        files = sorted(files)
        for fp in files:
            if len(results) >= 50:
                break
            try:
                if fp.lower().endswith((".xlsx", ".xls")):
                    import openpyxl
                    wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
                    for ws in wb.worksheets:
                        if len(results) >= 50:
                            break
                        header = None
                        for i, row in enumerate(ws.iter_rows(values_only=True)):
                            if i == 0:
                                header = [str(c).strip() if c else "" for c in row]
                                continue
                            if not header:
                                continue
                            d = dict(zip(header, row))
                            nd = normalize(d)
                            match = False
                            if is_cnic:
                                if nd["Cnic"] == search_val and search_val != "":
                                    match = True
                                else:
                                    for v in d.values():
                                        if v is not None and clean_cnic(v) == search_val:
                                            match = True
                                            break
                            else:
                                if nd["Mobile"] in mobile_variants(search_val) and nd["Mobile"] != "":
                                    match = True
                                else:
                                    for v in d.values():
                                        if v is not None and clean_mobile(v) in mobile_variants(search_val):
                                            match = True
                                            break
                            if match:
                                nd["DB Name"] = os.path.basename(fp)
                                results.append(nd)
                            if i > 500000:
                                break
                    wb.close()
                else:
                    with open(fp, 'r', encoding='utf-8', errors='ignore') as fh:
                        header = None
                        for i, line in enumerate(fh):
                            if i == 0:
                                header = [h.strip() for h in line.strip().split(",")]
                                continue
                            if i > 100000:
                                break
                            parts = line.strip().split(",")
                            d = dict(zip(header, parts))
                            nd = normalize(d)
                            match = False
                            if is_cnic:
                                if nd["Cnic"] == search_val:
                                    match = True
                                else:
                                    for v in d.values():
                                        if v is not None and clean_cnic(v) == search_val:
                                            match = True
                                            break
                            else:
                                if nd["Mobile"] in mobile_variants(search_val):
                                    match = True
                                else:
                                    for v in d.values():
                                        if v is not None and clean_mobile(v) in mobile_variants(search_val):
                                            match = True
                                            break
                            if match:
                                nd["DB Name"] = os.path.basename(fp)
                                results.append(nd)
                                if len(results) >= 50:
                                    break
            except:
                continue
        return results

    CARD = "background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;display:flex;justify-content:space-between;align-items:center;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)"
    def show_table(results):
        if not results:
            return False
        # Sirf AIK HI table ki bilkul aik jaisi rows ko 1 karo - alag networks ki rows alag rahengi
        _seen = {}
        _order = []
        for _r in results:
            _k = (str(_r.get("Mobile", "")), str(_r.get("MDN", "")), str(_r.get("Name", "")),
                  str(_r.get("Father Name", "")), str(_r.get("Cnic", "")), str(_r.get("Address", "")),
                  str(_r.get("DB Name", "")))
            if _k not in _seen:
                _seen[_k] = dict(_r)
                _order.append(_k)
        results = [_seen[_k] for _k in _order]
        df = pd.DataFrame(results)
        cols = ["Mobile", "MDN", "Name", "Father Name", "Cnic", "Address", "DB Name"]
        cols = [c for c in cols if c in df.columns]
        st.html(f"<div style='{CARD}'><span style='font-size:16px'>✅ {len(results)} RECORD(S) FOUND</span><span style='font-size:12px;font-weight:700;opacity:.9;letter-spacing:1px'>SEARCH RESULT</span></div>")
        _disp = df[cols].replace("None", "").fillna("")
        _sty = _disp.style \
            .set_properties(**{"font-size": "14px", "border": "1px solid #DBEAFE", "padding": "6px 10px", "color": "#111827"}) \
            .set_table_styles([
                {"selector": "th", "props": [("background", "linear-gradient(90deg,#1F4E78,#2E75B6)"), ("color", "white"), ("font-size", "14px"), ("font-weight", "800"), ("text-align", "left"), ("padding", "8px 10px"), ("letter-spacing", "0.4px")]},
                {"selector": "table", "props": [("border-collapse", "collapse"), ("border-radius", "12px"), ("overflow", "hidden")]},
                {"selector": "tbody tr:hover", "props": [("background-color", "#DBEAFE")]},
            ]) \
            .apply(lambda r: ["background-color: #EFF6FF" if r.name % 2 == 1 else "background-color: white"] * len(r), axis=1)
        st.dataframe(_sty, use_container_width=True)
        txt = df[cols].replace("None", "").fillna("").to_csv(index=False, sep="\t")
        _c1, _c2 = st.columns(2)
        with _c1:
            st.download_button("⬇️ DOWNLOAD / IMPORT TEXT", txt, file_name="result.txt", mime="text/plain")
        with _c2:
            import streamlit.components.v1 as _comp
            import json as _json
            _comp.html(
                """<button id="cpbtn" style="background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;border:none;border-radius:12px;padding:10px 28px;font-size:17px;font-weight:800;cursor:pointer;width:100%;box-shadow:0 6px 14px rgba(31,78,120,0.35);">📋 COPY TABLE</button>
                <script>
                document.getElementById('cpbtn').onclick = function() {
                    navigator.clipboard.writeText(""" + _json.dumps(txt) + """).then(function() {
                        document.getElementById('cpbtn').innerText = '✅ COPIED!';
                    });
                };
                </script>""",
                height=50,
            )
        return True

    # ---------- UI - ENGLISH ----------
    # Bulk boxes ek hi line me - horizontal (vertical nahi)
    st.markdown(
        """
        <style>
        div[data-testid="stTextArea"] textarea { white-space: nowrap !important; overflow-x: auto !important; height: 44px !important; }
        .blue-btn button { background: linear-gradient(90deg, #1F4E78, #2E75B6) !important; color: white !important; border: none !important; border-radius: 12px !important; padding: 14px 28px !important; font-size: 18px !important; font-weight: 800 !important; box-shadow: 0 6px 14px rgba(31, 78, 120, 0.35) !important; width: 100% !important; }
        div[data-testid="stDownloadButton"] button { background: linear-gradient(90deg, #1F4E78, #2E75B6) !important; color: #FFFFFF !important; font-weight: 800 !important; font-size: 17px !important; padding: 12px 10px !important; border-radius: 12px !important; border: none !important; box-shadow: 0 6px 14px rgba(31,78,120,0.35) !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
# ---------- SEARCH ENGINE - KHUBSURAT VIEW (sirf style, logic same) ----------
    st.markdown(
    """
    <style>
    /* Oopar wali bari heading - stylish gradient */
    h1 {
        text-align: center !important;
        font-size: 44px !important;
        font-weight: 900 !important;
        letter-spacing: 1px !important;
        background: linear-gradient(90deg, #1F4E78, #2E75B6, #5B9BD5) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        margin-bottom: 2px !important;
    }
    /* Chhoti heading - Search From Mobile / CNIC */
    h2, h3 {
        color: #1F4E78 !important;
        font-weight: 800 !important;
    }
    /* Likhae wali patti (input box) - gol, neela border, halka shadow */
    div[data-testid="stTextInput"] input {
        height: 52px !important;
        font-size: 19px !important;
        font-weight: 600 !important;
        border: 2px solid #2E75B6 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(46, 117, 182, 0.18) !important;
        padding-left: 14px !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border: 2px solid #1F4E78 !important;
        box-shadow: 0 0 0 3px rgba(46, 117, 182, 0.25) !important;
    }
    /* Input ke oopar wali likhae (label) */
    div[data-testid="stTextInput"] label {
        font-size: 16px !important;
        font-weight: 700 !important;
        color: #1F4E78 !important;
    }
    /* Dono buttons - gehra neela, gol, shadow */
    div[data-testid="stButton"] button {
        background: linear-gradient(90deg, #1F4E78, #2E75B6) !important;
        color: white !important;
        font-size: 17px !important;
        font-weight: 800 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 28px !important;
        box-shadow: 0 6px 14px rgba(31, 78, 120, 0.35) !important;
    }
    div[data-testid="stButton"] button:hover {
        background: linear-gradient(90deg, #163A5E, #245A8A) !important;
        box-shadow: 0 8px 18px rgba(31, 78, 120, 0.45) !important;
    }
    /* Record Not Found wali patti - halki gol */
    div[data-testid="stAlert"] {
        border-radius: 12px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
    st.markdown(
        """
        <style>
        .st-key-clear_single button, .st-key-clear_bulk button {
            background: linear-gradient(90deg, #C0392B, #E67E22) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            font-size: 17px !important;
            font-weight: 800 !important;
            padding: 10px 28px !important;
            box-shadow: 0 6px 14px rgba(192,57,43,.35) !important;
            width: 100% !important;
        }
        .st-key-clear_single button:hover, .st-key-clear_bulk button:hover {
            background: linear-gradient(90deg, #96281B, #CA6F1E) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    _SHOW_SINGLE = _VIEW_CODE in ("INFOFINDER",)
    _SHOW_BULK = _VIEW_CODE in ("BULK",)
    if not _SHOW_SINGLE and not _SHOW_BULK:
        _SHOW_SINGLE = True
        _SHOW_BULK = True

    CARD = "background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;display:flex;justify-content:space-between;align-items:center;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)"
    def show_location_cards(cnic):
        """Single search ke neeche Location_All se map wala card. Bulk me nahi chalta."""
        try:
            import pyodbc, html as _html
            conn = None
            for drv in ("{ODBC Driver 17 for SQL Server}", "{ODBC Driver 18 for SQL Server}", "{SQL Server}"):
                try:
                    conn = pyodbc.connect(f"DRIVER={drv};SERVER=localhost;DATABASE=CDRDB;Trusted_Connection=yes;")
                    break
                except Exception:
                    continue
            if conn is None:
                return
            cur = conn.cursor()
            cur.execute(
                "SELECT TOP 3 [Name], [Father Name], [Address], [Lat], [Long] "
                "FROM dbo.Location_All WHERE [CNIC] = ? "
                "GROUP BY [Name], [Father Name], [Address], [Lat], [Long]", (cnic,))
            rows = cur.fetchall()
            conn.close()
        except Exception:
            return
        if not rows:
            return
        st.html(f"<div style='{CARD}'><span style='font-size:16px'>📍 LOCATION - GOOGLE MAP</span><span style='font-size:12px;font-weight:700;opacity:.9;letter-spacing:1px'>{len(rows)} RECORD(S)</span></div>")
        import streamlit.components.v1 as _components, json as _json
        for _nm, _fn, _addr, _lat, _lng in rows:
            _nm = str(_nm or "").strip()
            _fn = str(_fn or "").strip()
            _addr = str(_addr or "").strip()
            _map_link = f"https://www.google.com/maps?q={_lat},{_lng}"
            _copy_text = (f"Name: {_nm}\nFather Name: {_fn}\nCNIC: {cnic}\n"
                          f"Address: {_addr}\nLat, Long: {_lat}, {_lng}\n"
                          f"Google Maps: {_map_link}")
            _card = f"""
            <div style="font-family:Segoe UI,Arial,sans-serif;background:#EFF6FF;
                        border:2px solid #2E75B6;border-radius:14px;padding:16px;
                        display:flex;gap:16px;box-shadow:0 6px 14px rgba(31,78,120,.20)">
              <div style="flex:1;line-height:2;color:#163A5E;font-size:15px">
                <div><b>Name:</b> {_html.escape(_nm)}</div>
                <div><b>Father Name:</b> {_html.escape(_fn)}</div>
                <div><b>CNIC:</b> {cnic}</div>
                <div><b>Address:</b> {_html.escape(_addr)}</div>
                <div><b>Lat, Long:</b> {_lat}, {_lng}</div>
                <div style="word-break:break-all"><b>Google Maps:</b>
                  <a href="{_map_link}" target="_blank" style="color:#1F4E78">{_map_link}</a></div>
                <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">
                  <button id="copyBtn" style="background:linear-gradient(90deg,#1F4E78,#2E75B6);
                    color:white;border:none;border-radius:10px;padding:9px 20px;
                    font-weight:800;font-size:14px;cursor:pointer">📋 Copy Details</button>
                  <a href="{_map_link}" target="_blank" style="background:white;color:#1F4E78;
                    border:2px solid #2E75B6;border-radius:10px;padding:7px 18px;
                    font-weight:800;font-size:14px;text-decoration:none">🗺️ Open in Google Maps</a>
                </div>
              </div>
              <div style="flex:1">
                <iframe src="https://maps.google.com/maps?q={_lat},{_lng}&z=16&output=embed"
                  width="100%" height="300" style="border:2px solid #2E75B6;border-radius:12px"
                  loading="lazy"></iframe>
              </div>
            </div>
            <script>
              const _txt = {_json.dumps(_copy_text)};
              document.getElementById("copyBtn").onclick = function() {{
                const btn = this;
                function done() {{ btn.innerText = "✅ Copied"; 
                  setTimeout(function(){{ btn.innerText = "📋 Copy Details"; }}, 2000); }}
                if (navigator.clipboard && navigator.clipboard.writeText) {{
                  navigator.clipboard.writeText(_txt).then(done).catch(function(){{ fallback(); }});
                }} else {{ fallback(); }}
                function fallback() {{
                  const ta = document.createElement("textarea");
                  ta.value = _txt; document.body.appendChild(ta);
                  ta.select(); document.execCommand("copy");
                  document.body.removeChild(ta); done();
                }}
              }};
            </script>
            """
            _components.html(_card, height=345)

    if _SHOW_SINGLE:
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>Search From Mobile / CNIC</div>")
        m = st.text_input("Enter Mobile or CNIC - 0300..., 300..., 92300... or 13-digit CNIC", key="m1")
        st.markdown(
            """
            <style>
            div[data-testid="stVerticalBlock"] div[data-testid="stButton"] button { background: linear-gradient(90deg, #1F4E78, #2E75B6) !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )
        def _clear_single():
            for _k in ("_single_res", "_single_pics", "_last_single_cnic"):
                st.session_state.pop(_k, None)
            st.session_state["m1"] = ""
        st.markdown("<div class='blue-btn'>", unsafe_allow_html=True)
        _cb1, _cb2 = st.columns([3, 1])
        with _cb1:
            _clicked = st.button("🔍 SEARCH", key="b1")
        with _cb2:
            st.button("🧹 CLEAR", key="clear_single", on_click=_clear_single)
        st.markdown("</div>", unsafe_allow_html=True)
        if _clicked:
            if not m.strip():
                st.warning("Please enter mobile number first")
            else:
                mm = clean_mobile(m)
                if len(mm) == 13 and mm.isdigit():
                    #st.info("13 digits detected - Searching as CNIC")
                    with st.spinner("Searching by CNIC in SQL..."):
                        res = search_sql(mm, is_cnic=True)
                        st.session_state["_single_res"] = res
                        st.session_state["_last_single_cnic"] = mm
                        st.session_state["_single_is_cnic"] = True
                else:
                    with st.spinner("Searching by Mobile in SQL..."):
                        res = search_sql(m, is_cnic=False)
                        st.session_state["_single_res"] = res
                        st.session_state["_single_is_cnic"] = False
                        if res:
                            cnic_p = ""
                            for r in res:
                                if r.get("Cnic"):
                                    cnic_p = r["Cnic"]
                                    break
                            if cnic_p and len(cnic_p) == 13:
                                st.session_state["_last_single_cnic"] = cnic_p

    if _SHOW_SINGLE and "_single_res" in st.session_state:
        if not show_table(st.session_state["_single_res"]):
            st.warning("Record Not Found")

    if _SHOW_SINGLE:
        if st.button("📷 Pic Search", key="pic_single"):
            # HAMESHA box me likha hua NAYA number/CNIC - purani search ki saved value nahi
            _pc = ""
            _m_now = clean_mobile(m)
            if len(_m_now) == 13 and _m_now.isdigit():
                _pc = _m_now
            elif _m_now:
                _r0 = search_sql(_m_now, is_cnic=False)
                for _rr in _r0:
                    if _rr.get("Cnic") and len(str(_rr.get("Cnic"))) == 13:
                        _pc = str(_rr.get("Cnic"))
                        break
            if not _pc:
                st.warning("Please enter mobile / CNIC first")
            else:
                with st.spinner("Searching Pic in Verisys..."):
                    st.session_state["_single_pics"] = find_pic(_pc) or []
        if "_single_pics" in st.session_state:
            if st.session_state["_single_pics"]:
                st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📷 Verisys Picture</div>")
                for _pic in st.session_state["_single_pics"]:
                    show_pic_file(_pic)
            else:
                st.warning("Record Not Found")

    if _SHOW_SINGLE and "_single_res" in st.session_state:
        if st.session_state.get("_single_is_cnic") and st.session_state.get("_last_single_cnic"):
            show_location_cards(st.session_state["_last_single_cnic"])

    if _SHOW_BULK:
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>Bulk Search - Mobile / CNIC</div>")
        # Paste par numbers khud-ba-khud ek lambi line me
        if "mb1" in st.session_state and "\n" in st.session_state["mb1"]:
            _v = st.session_state["mb1"]
            st.session_state["mb1"] = ", ".join([x.strip() for x in _v.replace(",", " ").split() if x.strip()])
            try:
                st.rerun()
            except Exception:
                pass
        mb = st.text_input("Enter Mobiles or CNICs - separated by comma - 03001234567, 13301...", key="mb1")
        st.markdown('<style>div[data-testid="stTextArea"] textarea{font-size:19px !important;font-weight:700 !important;border:2px solid #2E75B6 !important;border-radius:12px !important;box-shadow:0 4px 12px rgba(30,107,255,0.18) !important;padding-left:14px !important;}div[data-testid="stTextArea"] label{font-size:16px !important;font-weight:700 !important;color:#1F4E78 !important;}div[data-testid="stButton"] button{background:linear-gradient(90deg,#1F4E78,#2E75B6) !important;}</style>', unsafe_allow_html=True)
        def _clear_bulk():
            for _k in ("_bulk_res", "_bulk_notfound", "_bulk_pics", "_last_bulk_cnics"):
                st.session_state.pop(_k, None)
            st.session_state["mb1"] = ""
        _bb1, _bb2 = st.columns([3, 1])
        with _bb1:
            _bulk_clicked = st.button("🔍 BULK SEARCH", key="b2")
        with _bb2:
            st.button("🧹 CLEAR", key="clear_bulk", on_click=_clear_bulk)
        if _bulk_clicked:
            nums = [x.strip() for x in mb.replace(",", " ").split() if x.strip()]
            nums = list(dict.fromkeys(nums))  # Do dafa wala number ek dafa
            if not nums:
                st.warning("Please enter mobiles / CNICs first")
            else:
                # InfoFinder jaisa - tamam numbers AIK HI DAFA SQL me, har table sirf ek query
                with st.spinner("Searching all numbers in SQL..."):
                    all_res, _found_nums = search_sql_bulk(nums)
                _notfound = []
                _cnic_list = []
                for n in nums:
                    _mm = clean_mobile(n)
                    _is_c = len(_mm) == 13 and _mm.isdigit()
                    if _is_c:
                        _cnic_list.append(clean_cnic(n))
                    if n not in _found_nums:
                        # Sirf jo SQL me na mile, unke liye Access / Excel fallback
                        _key = clean_cnic(n) if _is_c else n
                        r = search_access(_key, is_cnic=_is_c)
                        if not r:
                            r = search_excel_csv(_key, is_cnic=_is_c)
                        all_res.extend(r)
                        if not r:
                            _notfound.append(n)
                st.session_state["_last_bulk_cnics"] = list(_cnic_list)
                st.session_state["_bulk_res"] = all_res
                st.session_state["_bulk_notfound"] = _notfound
        if "_bulk_res" in st.session_state:
            if not st.session_state["_bulk_res"]:
                st.warning("Record Not Found")
            else:
                show_table(st.session_state["_bulk_res"])
            if st.session_state.get("_bulk_notfound"):
                st.warning(f"Record Not Found: {', '.join(st.session_state['_bulk_notfound'])}")
        if _SHOW_BULK:
            if st.button("📷 Bulk Pic Search", key="pic_bulk"):
                # HAMESHA box me likhe hue NAYE numbers - purani BULK SEARCH ki saved list nahi
                _nums_now = [x.strip() for x in mb.replace(",", " ").split() if x.strip()]
                _want = []
                for _n in _nums_now:
                    _mm = clean_mobile(_n)
                    if len(_mm) == 13 and _mm.isdigit():
                        _want.append(_mm)
                    elif _mm:
                        _r0 = search_sql(_n, is_cnic=False)
                        for _rr in _r0:
                            if _rr.get("Cnic") and len(str(_rr.get("Cnic"))) == 13:
                                _want.append(str(_rr.get("Cnic")))
                                break
                _want = list(dict.fromkeys(_want))
                if not _want:
                    st.warning("Please enter mobiles / CNICs first")
                else:
                    with st.spinner("Searching Pics in Verisys..."):
                        st.session_state["_bulk_pics"] = (_want, find_pics(_want))
            if "_bulk_pics" in st.session_state:
                _want_saved, _bpics = st.session_state["_bulk_pics"]
                _found_any = False
                for _n in _want_saved:
                    for _pic in _bpics.get(_n, []):
                        _found_any = True
                        st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📷 Picture - {_n}</div>")
                        show_pic_file(_pic)
                if not _found_any:
                    st.warning("Record Not Found")

elif _VIEW_CODE == "CDR":
    import streamlit as st
    # st.set_page_config(page_title="BTS Analyser", layout="wide")

    # --- CDR = NEELA FIX, BTS = ORANGE FIX ---
    if "mode" not in st.session_state:
        st.session_state.mode = "CDR"

    active_color = "#2E75B6" if st.session_state.mode == "CDR" else "#FF7A00"

    st.markdown(f"""
    <style>
    /* Pehla button (CDR) hamesha NEELA */
    div[data-testid="stVerticalBlock"] > div:nth-child(2) div[data-testid="stHorizontalBlock"] > div:nth-child(1) div[data-testid="stButton"] > button {{
        background: linear-gradient(90deg, #2E75B6, #00C6FF) !important;
        color: white !important;
        border-radius: 12px !important;
        font-weight: bold !important;
        border: none !important;
        padding: 12px 20px !important;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.20) !important;
    }}
    /* Dusra button (BTS) hamesha ORANGE */
    div[data-testid="stVerticalBlock"] > div:nth-child(2) div[data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stButton"] > button {{
        background: linear-gradient(90deg, #FF7A00, #FFB800) !important;
        color: white !important;
        border-radius: 12px !important;
        font-weight: bold !important;
        border: none !important;
        padding: 12px 20px !important;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.20) !important;
    }}
    /* Nechy waly 5 Tabs */
    div[data-testid="stTabs"] button[role="tab"] {{
        background-color: #F1F4F9 !important;
        color: #555555 !important;
        border-radius: 12px !important;
        padding: 8px 18px !important;
        font-weight: 600 !important;
        border: 1px solid #D9DEE8 !important;
    }}
    /* Jo Tab SELECT ho */
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
        background-color: {active_color} !important;
        color: white !important;
        border: 1px solid {active_color} !important;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.25) !important;
        transform: scale(1.05) !important;
    }}
    div[data-testid="stDateInput"] input,
    div[data-testid="stTimeInput"] input {{
        background: linear-gradient(135deg, #e0f2fe, #ffffff) !important;
        border: 2px solid #38bdf8 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(56,189,248,0.25) !important;
    }}

    div[data-testid="stCheckbox"] label {{
        background: linear-gradient(135deg, #f59e0b, #ef4444) !important;
        color: white !important;
        padding: 10px 16px !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        box-shadow: 0 5px 0 #991b1b, 0 8px 15px rgba(0,0,0,0.25) !important;
    }}

    div[data-testid="stFileUploader"] section {{
        background: linear-gradient(135deg, #fff7ed, #fef3c7) !important;
        border: 3px dashed #f97316 !important;
        border-radius: 16px !important;
        box-shadow: 0 6px 15px rgba(249,115,22,0.20) !important;
    }}

    div[data-testid="stFileUploader"] button {{
        background: linear-gradient(135deg, #22c55e, #16a34a) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 22px !important;
        font-weight: 800 !important;
        box-shadow: 0 5px 0 #14532d, 0 8px 15px rgba(0,0,0,0.25) !important;
    }}
    div[data-testid="stFileUploader"] button:hover {{
        transform: translateY(-2px) !important;
    }}
    /* --- Date / Start / End ke LABEL - rangin --- */
    div[data-testid="stDateInput"] label p,
    div[data-testid="stTimeInput"] label p {{
        color: #1d4ed8 !important;
        font-weight: 900 !important;
        font-size: 16px !important;
    }}

    /* --- Date / Start / End ke DABAY - zyada rangin --- */
    div[data-testid="stDateInput"] div[data-baseweb="input"],
    div[data-testid="stTimeInput"] div[data-baseweb="input"] {{
        background: linear-gradient(135deg, #dbeafe, #c4b5fd) !important;
        border: 2.5px solid #7c3aed !important;
        border-radius: 14px !important;
        box-shadow: 0 5px 0 #4c1d95, 0 8px 15px rgba(124,58,237,0.30) !important;
    }}
    div[data-testid="stDateInput"] input,
    div[data-testid="stTimeInput"] input {{
        background: transparent !important;
        color: #1e1b4b !important;
        font-weight: 800 !important;
        font-size: 16px !important;
    }}

    /* --- Upload wala bara DABA - ab Purple / Pink --- */
    div[data-testid="stFileUploader"] section {{
        background: linear-gradient(135deg, #fdf4ff, #fce7f3, #e0e7ff) !important;
        border: 3px solid #d946ef !important;
        border-radius: 18px !important;
        box-shadow: 0 6px 0 #a21caf, 0 10px 20px rgba(217,70,239,0.35) !important;
    }}
    div[data-testid="stFileUploader"] label p {{
        color: #a21caf !important;
        font-weight: 900 !important;
        font-size: 16px !important;
    }}
    /* --- LOGIN + SIGNUP FULL BEAUTIFUL --- */
    .stApp {{
        background: linear-gradient(135deg, #E8F0FF 0%, #FFF2E6 100%) !important;
    }}
    .stTextInput input {{
        background-color: white !important;
        border-radius: 12px !important;
        border: 2px solid #D6E4FF !important;
        padding: 12px 15px !important;
        font-size: 16px !important;
    }}
    .stButton > button {{
        background: linear-gradient(90deg, #1E6BFF, #FF7A00) !important;
        color: white !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        padding: 12px 40px !important;
        border-radius: 12px !important;
        border: none !important;
        box-shadow: 0 5px 15px rgba(30,107,255,0.35) !important;
        width: 100% !important;
    }}
    /* Login / Signup wale Button */
    button[role="tab"] {{
        background-color: white !important;
        color: #1A2B4A !important;
        font-size: 16px !important;
        font-weight: 700 !important;
        padding: 10px 20px !important;
        border-radius: 12px !important;
        border: 2px solid #D6E4FF !important;
        margin-right: 8px !important;
    }}
    button[role="tab"][aria-selected="true"] {{
        background: linear-gradient(90deg, #1E6BFF, #FF7A00) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 5px 15px rgba(255,122,0,0.35) !important;
    }}
    </style>
    """, unsafe_allow_html=True)

    from supabase import create_client
    import random
    import hashlib
    from openpyxl.styles import PatternFill, Font, Alignment

    SUPABASE_URL = "https://qctbnewntgzeagfdafgx.supabase.co"
    SUPABASE_KEY = "sb_publishable_JvfMI_5erJ88oNY8Lvi1cw_30WNW4xx"
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    ADMIN_MOBILE = "03000508387"

    def hash_pass(p):
        return hashlib.sha256(p.encode()).hexdigest()

    def norm_mobile(m):
        m = (m or "").strip().replace(" ", "").replace("-", "")
        if m.startswith("+92"):
            m = "0" + m[3:]
        elif m.startswith("92") and len(m) == 12:
            m = "0" + m[2:]
        return m

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.user = None

    # ===== SIRF LOGIN + SIGNUP + APPROVAL, BAS =====
    if not st.session_state.logged_in:
        st.title("🔐 CDR-BTS Login")
        tab1, tab2 = st.tabs(["Signup", "Login"])
        with tab1:
            name = st.text_input("Full Name", key="s_name")
            mobile = st.text_input("Mobile Number", key="s_mobile")
            cnic = st.text_input("CNIC Number", key="s_cnic")
            password = st.text_input("Password", type="password", key="s_pass")
            if st.button("Create Account"):
                if not name or not mobile or not cnic or not password:
                    st.error("Fill all Fields")
                else:
                    mobile = norm_mobile(mobile)
                    old = supabase.table("users").select("*").eq("mobile", mobile).execute()
                    if old.data:
                        st.error("An account already exists with this mobile number")
                    else:
                        device_code = f"D-{random.randint(100000,999999)}"
                        supabase.table("users").insert({
                            "name": name, "mobile": mobile, "cnic": cnic,
                            "password": hash_pass(password),
                            "device_code": device_code, "status": "pending"
                        }).execute()
                        st.success("Account Created! Send Code to Admin")
                        st.code(device_code)
        with tab2:
            l_mobile = st.text_input("Mobile Number", key="l_mobile")
            l_pass = st.text_input("Password", type="password", key="l_pass")
            if st.button("Login"):
                l_mobile = norm_mobile(l_mobile)
                res = supabase.table("users").select("*").eq("mobile", l_mobile).execute()
                if not res.data:
                    st.error("Account not found, Signup First")
                else:
                    u = res.data[0]
                    if u["password"] != hash_pass(l_pass):
                        st.error("Wrong Password")
                    elif u["status"] != "approved":
                        st.error(f"Pending. Send Code {u['device_code']} to admin")
                    else:
                        st.session_state.logged_in = True
                        st.session_state.user = u
                        st.rerun()
        st.stop()
    # ===== ADMIN PANEL + PENDING EK LINE ME =====
    user = st.session_state.user
    if norm_mobile(user["mobile"]) == ADMIN_MOBILE:
        admin_left, pending_right = st.columns([1, 1.8])

        with admin_left:
            st.markdown("### 👑 ADMIN PANEL")
            st.write(f"Admin: {user['name']}")
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.session_state.user = None
                st.rerun()

        with pending_right:
            pending = supabase.table("users").select("*").eq("status", "pending").execute()
            st.markdown("<h2 style='font-size:32px; color:#0B3D91; font-weight:bold;'>Pending Requests</h2>", unsafe_allow_html=True)
            if not pending.data:
                st.success("No pending requests")
            for p in pending.data:
                st.markdown(f"<p style='font-size:16px; font-weight:bold; margin-bottom:2px;'>{p['name']} | {p['mobile']}</p>", unsafe_allow_html=True)
                st.code(p['device_code'])
                c1, c2 = st.columns(2)
                with c1:
                    if st.button(f"Approve {p['name']}", key=f"ap_{p['id']}"):
                        supabase.table("users").update({"status": "approved"}).eq("id", p['id']).execute()
                        st.rerun()
                with c2:
                    if st.button(f"Reject {p['name']}", key=f"rj_{p['id']}", type="primary"):
                        supabase.table("users").delete().eq("id", p['id']).execute()
                        st.rerun()
    else:
        st.write(f"User: {user['name']} | {user['mobile']}")

    #if st.button("Logout"):
    #   st.session_state.logged_in = False
    #   st.session_state.user = None
    #   st.rerun()

    # ===== IS LINE KE NEECHE TUMHARA WOHI PURANA DASHBOARD HAI, 10 BUTTON WALA, USKO MAT CHERNA =====

    # --- YAHAN SE TUMHARA PURANA CODE SHURU ---
    import pandas as pd
    import io
    import base64
    from datetime import date as dt_date

    st.markdown("""
    <style>
    h1 a, h2 a, h3 a { display:none !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
        .stApp { background-color: #F2F4F7; }
        header { visibility: hidden; }
        .police-header {
            background: linear-gradient(90deg, #163A5E 0%, #1F4E78 45%, #2E75B6 100%);
            padding: 16px 24px;
            border-radius: 0px 0px 12px 12px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 4px solid #C5A880;
            margin-bottom: 18px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }
        .police-header h1 { color: white !important; font-size: 28px !important; margin: 0 !important; font-weight: 700; }
        .police-header p { color: #C5A880 !important; font-size: 13px !important; margin: 2px 0 0 0 !important; font-weight: 600; letter-spacing: 1px; }
        .header-right { text-align: right; color: white; font-size: 13px; }
        .header-badge { background: #C5A880; color: #0B2C4A; padding: 4px 12px; border-radius: 20px; font-weight: 700; font-size: 12px; }
        .stTabs [data-baseweb="tab-list"] { gap: 8px; background: white; padding: 8px 8px 0 8px; border-radius: 10px 10px 0 0; border-bottom: 2px solid #DBEAFE; }
        .stTabs [data-baseweb="tab"] { background: linear-gradient(180deg,#EAF3FC,#DCEAF9); border-radius: 12px 12px 0 0; padding: 10px 18px; font-weight: 800; color: #1F4E78; font-size: 14px; border: 1px solid #BFDBFE; border-bottom: none; }
        .stTabs [aria-selected="true"] { background: linear-gradient(90deg,#1F4E78,#2E75B6) !important; color: white !important; box-shadow: 0 4px 12px rgba(31,78,120,0.35) !important; }
        .stDownloadButton button { background: linear-gradient(90deg,#1F4E78,#2E75B6) !important; color: white !important; border: none !important; border-radius: 12px !important; padding: 12px 24px !important; font-weight: 800 !important; font-size: 15px !important; width: 100%; box-shadow: 0 6px 14px rgba(31,78,120,0.35) !important; }
        .stDownloadButton button:hover { background: linear-gradient(90deg,#163A5E,#245A8A) !important; }
        [data-testid="stFileUploader"] { background: white; border: 2px dashed #2E75B6; border-radius: 12px; padding: 12px; box-shadow: 0 2px 8px rgba(31,78,120,0.10); }
    </style>
    <div class="police-header">
        <div>
            <h1>🛡 PUNJAB POLICE - CDR / BTS ANALYSIS SYSTEM</h1>
            <p>CRIMINAL TRACKING • CALL DETAIL RECORD • TOWER LOCATION</p>
        </div>
        <div class="header-right">
            <span class="header">OFFICIAL USE ONLY</span><br><br>
            <span>Rawalpindi Region</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ===== 1. SAB SE OPER =====
    st.markdown("""
    <div style="background:#4a0000; color:white; padding:14px 10px; border-bottom:4px solid #FFC107; overflow:hidden; text-align:center;">
    <marquee direction="left" scrollamount="5" style="font-family:Arial, sans-serif; font-size:20px; line-height:1.6;">
    This software is made only for officers of law enforcement agencies. It is not provided to any private person. &nbsp; • &nbsp; Contact Admin: 03000508387 - MS Qureshi
    </marquee>
    </div>
    """, unsafe_allow_html=True)


    st.write("---")
    st.write("Ufone / Jazz / Telenor / Zong - select a tab, select a file, download")

    if "mode" not in st.session_state:
        st.session_state.mode = "CDR"
    c1, c2 = st.columns(2)
    with c1:
        if st.button("📞 CDR ANALYSER", use_container_width=True, type="primary"):
            st.session_state.mode = "CDR"
            st.rerun()
    with c2:
        if st.button("📡 BTS ANALYSER", use_container_width=True):
            st.session_state.mode = "BTS"
            st.rerun()
    class _HideTab:
        def __init__(self, real, show):
            self.real = real
            self.show = show
            self.ph = None
        def __enter__(self):
            if self.show:
                return self.real.__enter__()
            else:
                self.ph = st.empty()
                return self.ph.__enter__()
        def __exit__(self, *a):
            if self.show:
                return self.real.__exit__(*a)
            else:
                self.ph.__exit__(*a)
                self.ph.empty()
                return False

    if st.session_state.mode == "BTS":
        _names = ["📱 UFONE", "📱 JAZZ", "📱 TELENOR", "📱 ZONG", "📱 ALL BTS"]
    else:
        _names = ["📞 CDR UFONE", "📞 CDR JAZZ", "📞 CDR TELENOR", "📞 CDR ZONG", "📞 ALL CDR"]

    if "sub_idx" not in st.session_state:
        st.session_state.sub_idx = 0

    btn_bg = "#1E6BFF" if st.session_state.mode == "CDR" else "#FF7A00"

    cols = st.columns(5)
    for i, name in enumerate(_names):
        with cols[i]:
            if st.button(name, key=f"sub_{st.session_state.mode}_{i}", use_container_width=True):
                st.session_state.sub_idx = i
                st.rerun()

    st.markdown("""
    <style>
    /* 5 Buttons - har ek alag Multi-Colour - Ufone Orange / Jazz Red / Telenor Blue / Zong Green / ALL Purple */
    /* Sirf 5-column wali row (:has 5th column) - 2-button wali CDR/BTS row ko hath nahi */
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div:nth-child(1) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#FF6600,#FFB800) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:10px 5px !important; box-shadow:0 4px 12px rgba(255,102,0,0.35) !important; }
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div:nth-child(2) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#E30613,#FF4D4D) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:10px 5px !important; box-shadow:0 4px 12px rgba(227,6,19,0.35) !important; }
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div:nth-child(3) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#0070D1,#00C6FF) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:10px 5px !important; box-shadow:0 4px 12px rgba(0,112,209,0.35) !important; }
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div:nth-child(4) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#00A651,#00E676) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:10px 5px !important; box-shadow:0 4px 12px rgba(0,166,81,0.35) !important; }
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(5)) > div:nth-child(5) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#7030A0,#B967FF) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:10px 5px !important; box-shadow:0 4px 12px rgba(112,48,160,0.35) !important; }
    /* Upar wale 2 Buttons - CDR Neela / BTS Orange - Raised Multi-Colour - waisay hi */
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(2)):not(:has(> div:nth-child(3))) > div:nth-child(1) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#1E6BFF,#00C6FF) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:12px 20px !important; box-shadow:0 4px 12px rgba(0,0,0,0.20) !important; }
    div[data-testid="stHorizontalBlock"]:has(> div:nth-child(2)):not(:has(> div:nth-child(3))) > div:nth-child(2) div[data-testid="stButton"] > button { background: linear-gradient(90deg,#FF7A00,#FFB800) !important; color:white !important; border-radius:12px !important; font-weight:bold !important; border:none !important; padding:12px 20px !important; box-shadow:0 4px 12px rgba(0,0,0,0.20) !important; }
    </style>
    """, unsafe_allow_html=True)

    # NEW COMPANY CDR - alag row me button, purani 5-button wali row ko hath nahi lagaya
    if st.session_state.mode == "CDR":
        if st.button("📞 NEW COMPANY CDR - Ser / A Number / B Number / IMEI / Location", key="sub_CDR_NEW", use_container_width=True):
            st.session_state.sub_idx = 5
            st.rerun()
    selected_tab = st.session_state.sub_idx
    def clean_call_type(v):
        s = str(v).strip().upper()
        if "SMS" in s:
            if "OUT" in s:
                return "Out SMS"
            if "IN" in s:
                return "In SMS"
            return "SMS"
        if "GPRS" in s or "DATA" in s or "INTERNET" in s:
            return "GPRS"
        if "OUT" in s:
            return "Out Call"
        if "IN" in s:
            return "In Call"
        return str(v).strip()
    def clean_number(num):
        s = str(num).strip()
        if s == "" or s.lower() == "nan":
            return ""
        # Jazz SMS wala B Party: 64030611391767 -> 3061139176
        if s.startswith("640") and len(s) == 14 and s[3] == "3" and s.endswith("7"):
            s = s[3:-1]
        # Jazz B Party: 3150414953414 -> 3150414953 (aakhir wale 3 extra kaat do)
        if len(s) == 13 and s.isdigit() and s.startswith("3") and s[:2] in ("30", "31", "32", "33", "34", "35"):
            s = s[:10]    

        # HEX: 4A415A5A203547 -> JAZZ 5G
        if any(c in "ABCDEFabcdef" for c in s) and len(s) % 2 == 0:
            try:
                decoded = bytes.fromhex(s).decode('ascii')
                if all(32 <= ord(c) <= 126 for c in decoded):
                    return decoded.strip()
            except:
                pass
            return s

        if any(c.isalpha() for c in s):
            return s

        is_pak = s.startswith("+92") or s.startswith("92") or s.startswith("0") or s.startswith("092")

        # Telenor wala special case
        if s.startswith("0092"):
            s = s[4:]
        elif s.startswith("092"):
            if len(s) > 3 and s[3] == "3":
                # 0923... = Mobile, 092 kaato
                s = s[3:]
            else:
                # 0924... = Landline, sirf 0 kaato, 92 rehne do
                s = s[1:]
        elif s.startswith("+92"):
            s = s[3:]
        elif s.startswith("92") and len(s) > 10:
            s = s[2:]
        elif s.startswith("0"):
            s = s[1:]

        # Sirf Pakistani Mobile ko 10 digit par kaato
        if is_pak and len(s) > 10 and s.isdigit() and s.startswith("3"):
            s = s[:10]
        return s

    def add_extra_columns(final, df_dt):
        final["_full_dt"] = df_dt
        grp = final.groupby("A Party")["_full_dt"]
        first_seen = grp.min()
        last_seen = grp.max()
        total_activity = grp.size()
        total_duration = final.groupby("A Party")["Duration"].sum()
        b_set = set(final["B Party"].astype(str).unique())
        final["First Seen"] = final["A Party"].map(first_seen).dt.strftime("%d-%m-%y %H:%M:%S")
        final["Last Seen"] = final["A Party"].map(last_seen).dt.strftime("%d-%m-%y %H:%M:%S")
        final["Total Activity"] = final["A Party"].map(total_activity)
        final["Total Duration"] = final["A Party"].map(total_duration)
        final["A Party in B Party"] = final["A Party"].apply(lambda x: "YES" if str(x) in b_set else "NO")
        final = final.drop(columns=["_full_dt"])
        return final[["Call Type","A Party","B Party","Date","Time","Duration","IMEI","LAC","Cell ID","First Seen","Last Seen","Total Activity","Total Duration","A Party in B Party","Network"]]

    _TYPE_COLORS = {
        "IC": ("D9EAD3", "38761D"),
        "OG": ("D9EAF3", "1F4E78"),
        "ISMS": ("FCE5CD", "B45F06"),
        "OSMS": ("D9D2E9", "674EA7"),
        "DATA": ("D9D9D9", "434343"),
    }
    _TYPE_FULL = {"IC": "In Call", "OG": "Out Call", "ISMS": "In SMS", "OSMS": "Out SMS", "DATA": "Data"}
    def _now_pkt(fmt="%Y-%m-%d %H:%M"):
        try:
            return pd.Timestamp.now(tz="Asia/Karachi").strftime(fmt)
        except Exception:
            return pd.Timestamp.now().strftime(fmt)
    def _map_type_label(v):
        s = str(v).strip().upper()
        if s in _TYPE_COLORS:
            return s
        sl = s.lower()
        if "in sms" in sl:
            return "ISMS"
        if "out sms" in sl:
            return "OSMS"
        if "in call" in sl:
            return "IC"
        if "out call" in sl:
            return "OG"
        if "gprs" in sl or "data" in sl or "internet" in sl:
            return "DATA"
        return ""

    def _light_tint(hex6, frac=0.85):
        try:
            h = str(hex6).strip().lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            r = int(r + (255 - r) * frac); g = int(g + (255 - g) * frac); b = int(b + (255 - b) * frac)
            return f"{r:02X}{g:02X}{b:02X}"
        except Exception:
            return "FFFFFF"

    def _style_overview_sheet(ws):
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        thin = Border(left=Side(style="thin", color="B0B0B0"), right=Side(style="thin", color="B0B0B0"), top=Side(style="thin", color="B0B0B0"), bottom=Side(style="thin", color="B0B0B0"))
        _left = Alignment(horizontal="left", vertical="center", wrap_text=True)
        _left_top = Alignment(horizontal="left", vertical="center", wrap_text=False)
        try: ws.merge_cells("A1:B1")
        except Exception: pass
        try: ws.merge_cells("A2:B2")
        except Exception: pass
        if ws.max_row >= 1:
            for _c in ws[1]:
                _c.fill = PatternFill("solid", fgColor="1F4E78"); _c.font = Font(bold=True, size=14, color="FFFFFF"); _c.alignment = _left_top
            ws.row_dimensions[1].height = 26
        if ws.max_row >= 2:
            for _c in ws[2]:
                _c.fill = PatternFill("solid", fgColor=_light_tint("1F4E78", 0.85)); _c.font = Font(bold=True, size=10, color="1F4E78"); _c.alignment = _left_top
            ws.row_dimensions[2].height = 18
        _ov_tint = _light_tint("1F4E78", 0.85)
        _alt = 0
        for _row in ws.iter_rows(min_row=3):
            _a = _row[0].value; _b = _row[1].value if len(_row) > 1 else None
            if _a is None or str(_a).strip() == "":
                _alt = 0
                continue
            if (_b is None or str(_b).strip() == "") and str(_a) in ("Summary","Call Type Summary","Most Contacted Numbers (B)","Most Visited Locations","Devices (IMEI)","CDRs by Network","Top IMEI (5)","Most Contacted Numbers (5)","Contents (click to open)"):
                _alt = 0
                for _c in _row:
                    _c.fill = PatternFill("solid", fgColor="1F4E78"); _c.font = Font(bold=True, size=11, color="FFFFFF"); _c.alignment = _left; _c.border = thin
            elif str(_a) in ("Call Type","Number","Location","IMEI","Network") and str(_b).strip() == "Records":
                for _c in _row:
                    _c.fill = PatternFill("solid", fgColor="1F4E78"); _c.font = Font(bold=True, size=10, color="FFFFFF"); _c.alignment = _left; _c.border = thin
            elif str(_a) in _TYPE_COLORS and str(_b).strip() != "":
                _alt += 1
                _bf = PatternFill("solid", fgColor=_ov_tint) if (_alt % 2 == 0) else PatternFill("solid", fgColor="FFFFFF")
                for _c in _row:
                    _c.fill = _bf; _c.font = Font(size=10); _c.alignment = _left; _c.border = thin
            else:
                _alt += 1
                _bf = PatternFill("solid", fgColor=_ov_tint) if (_alt % 2 == 0) else PatternFill("solid", fgColor="FFFFFF")
                _row[0].font = Font(bold=True, size=10); _row[0].alignment = _left
                if len(_row) > 1:
                    _row[1].font = Font(size=10); _row[1].alignment = _left
                for _c in _row: _c.fill = _bf; _c.border = thin
        ws.column_dimensions["A"].width = 46
        ws.column_dimensions["B"].width = 55
        ws.freeze_panes = "A3"

    def _colour_type_column(ws, col_name, start_row=2):
        from openpyxl.styles import Font, PatternFill, Alignment
        _col = None
        for _c in ws[1]:
            if _c.value is not None and str(_c.value).strip() == col_name:
                _col = _c.column; break
        if _col is None: return
        for _r in range(start_row, ws.max_row + 1):
            _cell = ws.cell(row=_r, column=_col)
            _tv = _map_type_label(_cell.value)
            if _tv in _TYPE_COLORS:
                _fill, _font = _TYPE_COLORS[_tv]
                _cell.font = Font(color=_font, bold=False, size=10)
                _cell.alignment = Alignment(horizontal="center", vertical="center")

    def download_section(final, filename):
        from openpyxl.worksheet.table import Table, TableStyleInfo
        from openpyxl.utils import get_column_letter
        output = io.BytesIO()
        # Overview - PIC wali style - Single / ALL CDR jaisi (BTS me bhi) - BTS Parsers ko hath nahi lagaya
        _nets = final["Network"].unique().tolist() if "Network" in final.columns else []
        _multi_net = len(_nets) > 1
        _a0 = "ALL BTS" if _multi_net else (str(final["A Party"].iloc[0]) if "A Party" in final.columns and len(final) else "")
        _net0 = "ALL" if _multi_net else (_nets[0] if _nets else "")
        _dt0 = pd.to_datetime(final["Date"], format="%d-%m-%y", errors="coerce") if "Date" in final.columns else pd.Series([], dtype="datetime64[ns]")
        _per0 = f"{_dt0.min().strftime('%d-%m-%y')} to {_dt0.max().strftime('%d-%m-%y')}" if len(_dt0) and _dt0.notna().any() else ""
        _gen0 = pd.Timestamp.now().strftime("%d-%m-%y %H:%M")
        _ov_rows = []
        _ov_rows.append([f"BTS Analysis - {_a0}", ""])
        _ov_rows.append([f"Period: {_per0}  |  Generated: {_gen0}  |  Network: {_net0}", ""])
        _ov_rows.append(["", ""])
        _ov_rows.append(["Summary", ""])
        _ov_rows.append(["Total Records", int(len(final))])
        if "A Party" in final.columns: _ov_rows.append(["Distinct A Parties", int(final["A Party"].nunique())])
        if "B Party" in final.columns: _ov_rows.append(["Distinct B Numbers", int(final["B Party"].nunique())])
        _loc_col = "Location" if "Location" in final.columns else None
        if _loc_col: _ov_rows.append(["Distinct Locations", int(final[_loc_col].nunique())])
        _im_nz = final[final["IMEI"].astype(str).str.strip() != ""] if "IMEI" in final.columns else final.iloc[0:0]
        if "IMEI" in final.columns: _ov_rows.append(["Distinct IMEIs", int(_im_nz["IMEI"].nunique()) if len(_im_nz) else 0])
        _tt0 = final["Call Type"].apply(_map_type_label) if "Call Type" in final.columns else None
        if _tt0 is not None and "Duration" in final.columns:
            _ov_rows.append(["Total Talk Time (min)", int(pd.to_numeric(final["Duration"], errors="coerce").fillna(0).where(_tt0.isin(["IC","OG"]), 0).sum()//60)])
        _ov_rows.append(["", ""])
        if _tt0 is not None:
            _ov_rows.append(["Call Type Summary", ""])
            _ov_rows.append(["Call Type", "Records"])
            for _t in ["IC","OG","ISMS","OSMS","DATA"]: _ov_rows.append([_t, int((_tt0==_t).sum())])
            _ov_rows.append(["", ""])
        if "B Party" in final.columns:
            _ov_rows.append(["Most Contacted Numbers (B)", ""])
            _ov_rows.append(["Number", "Records"])
            for _num,_cnt in final["B Party"].value_counts().head(5).items(): _ov_rows.append([_num, int(_cnt)])
            _ov_rows.append(["", ""])
        if _loc_col:
            _ov_rows.append(["Most Visited Locations", ""])
            _ov_rows.append(["Location", "Records"])
            for _loc,_cnt in final[_loc_col].value_counts().head(5).items(): _ov_rows.append([_loc, int(_cnt)])
            _ov_rows.append(["", ""])
        if "IMEI" in final.columns:
            _ov_rows.append(["Devices (IMEI)", ""])
            _ov_rows.append(["IMEI", "Records"])
            for _im,_cnt in _im_nz["IMEI"].value_counts().head(5).items(): _ov_rows.append([_im, int(_cnt)])
        _ov = pd.DataFrame(_ov_rows, columns=["Item","Value"])
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            _ov.to_excel(writer, index=False, sheet_name="Overview", header=False)
            final.to_excel(writer, index=False, sheet_name="Cleaned")
            ws = writer.sheets["Cleaned"]
            # BTS Cleaned - Table ka colour us Network ke Tab/Button jaisa (Ufone orange, Jazz red, Telenor blue, Zong green, ALL purple)
            _bts_colours = {"UFONE": "ED7D31", "JAZZ": "C00000", "TELENOR": "2E75B6", "ZONG": "548235", "ALL": "7030A0"}
            _bts_c = _bts_colours.get(str(_net0).strip().upper(), "1F4E78")
            ws.sheet_properties.tabColor = _bts_c
            if len(final) > 0 and len(final.columns) > 0:
                from openpyxl.styles import PatternFill as _PFB, Font as _FTB
                for _cell in ws[1]:
                    if _cell.value is not None:
                        _cell.fill = _PFB("solid", fgColor=_bts_c)
                        _cell.font = _FTB(color="FFFFFF", bold=True, size=13)
                _bts_tint = _light_tint(_bts_c, 0.85)
                for _r in range(2, len(final) + 2):
                    _bf = _PFB("solid", fgColor=_bts_tint) if ((_r - 2) % 2 == 1) else _PFB("solid", fgColor="FFFFFF")
                    for _c in range(1, len(final.columns) + 1):
                        ws.cell(row=_r, column=_c).fill = _bf
            if len(final) > 0 and len(final.columns) > 0:
                last_col = get_column_letter(len(final.columns))
                last_row = len(final) + 1
                tab = Table(displayName="CleanedTable", ref=f"A1:{last_col}{last_row}")
                tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium9", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)
                ws.add_table(tab)
            ws.freeze_panes = "A2"
            ws.sheet_properties.pageSetUpPr.fitToPage = True
            _style_overview_sheet(writer.sheets["Overview"])
            if "Call Type" in final.columns:
                _colour_type_column(ws, "Call Type", start_row=2)
        st.download_button(label="📥 Download Cleaned Excel (XLSX)", data=output.getvalue(), file_name=filename, mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        st.caption("💾 The file will be saved in your browser's Download folder. If it goes to C:, set your browser's download location to Downloads (Chrome: Settings → Downloads → Location).")
        st.dataframe(final)


    def parse_telenor_date(x):
        s = str(x).strip()
        for fmt in ("%d-%m-%y %H:%M:%S", "%d-%m-%y %H:%M", "%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M", "%y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d/%m/%y %H:%M"):
            try: return pd.to_datetime(s, format=fmt)
            except: continue
        return pd.to_datetime(s, errors="coerce", dayfirst=True)

    def parse_ufone_df(df):
        df.columns = [c.strip() for c in df.columns]
        # NEW Ufone CDR - IMEI, IMSI, A Number, B Number, Start Time, End Time, Service Provider, Type, Direction, Location, Cell Id, Cell Sector, Latitude, Longitude, Duration
        if "Start Time" in df.columns and "A Number" in df.columns:
            dt = pd.to_datetime(df["Start Time"], errors="coerce", format="mixed")
            final = pd.DataFrame()
            _ct = []
            for _t, _d in zip(df["Type"].astype(str), df["Direction"].astype(str)):
                _tu, _du = str(_t).upper(), str(_d).upper()
                if "DATA" in _tu or "INTERNET" in _tu or "GPRS" in _tu: _ct.append("Data Out" if "OUT" in _du else "Data In")
                elif "SMS" in _tu: _ct.append("Out SMS" if "OUT" in _du else "In SMS")
                elif "VOICE" in _tu or "CALL" in _tu: _ct.append("Out Call" if "OUT" in _du else "In Call")
                else: _ct.append("Out Call")
            final["Call Type"] = _ct
            final["A Party"] = df["A Number"].apply(clean_number)
            final["B Party"] = df["B Number"].apply(clean_number)
            final["Date"] = dt.dt.strftime("%d-%m-%y"); final["Time"] = dt.dt.strftime("%H:%M:%S")
            # Ufone ka Duration column MINUTES me hai (file se verify: 105 min wali call me Duration=105, 1.1 min wali me 1) - baqi sab seconds me chalta hai, is liye *60
            final["Duration"] = (pd.to_numeric(df["Duration"], errors="coerce").fillna(0) * 60).astype(int)
            final["IMEI"] = df["IMEI"].astype(str).str.strip() if "IMEI" in df.columns else ""
            _lac, _cid = [], []
            for _v in (df["Cell Id"].astype(str) if "Cell Id" in df.columns else []):
                _s = str(_v).strip().split(".")[0]
                if _s in ("", "nan"): _lac.append(""); _cid.append("")
                else:
                    _h = len(_s)//2; _lac.append(_s[:_h]); _cid.append(_s[_h:])
            final["LAC"] = _lac; final["Cell ID"] = _cid
            final["Network"] = "UFONE"; final["_dt"] = dt
            final["Location"] = df["Location"].astype(str).replace({"nan": ""}).fillna("") if "Location" in df.columns else ""
            final["Lat"] = df["Latitude"].astype(str).replace({"nan": ""}).fillna("") if "Latitude" in df.columns else ""
            final["Lng"] = df["Longitude"].astype(str).replace({"nan": ""}).fillna("") if "Longitude" in df.columns else ""
            return final
        # OLD Ufone format (CALL_START_TIME / CALL_TYPE_NAME) - waisa hi
        dt = pd.to_datetime(df["CALL_START_TIME"], errors="coerce")
        final = pd.DataFrame()
        typ = df["CALL_TYPE_NAME"].astype(str).str.strip().str.lower() if "CALL_TYPE_NAME" in df.columns else df.iloc[:, 3].astype(str).str.strip().str.lower()
        direc = df["CALL_INBOUND_OUTBOUND_DESC"].astype(str).str.strip().str.lower() if "CALL_INBOUND_OUTBOUND_DESC" in df.columns else df.iloc[:, 12].astype(str).str.strip().str.lower()
        _ct = []
        for _t, _d in zip(typ.tolist(), direc.tolist()):
            if "sms" in _t: _ct.append("In SMS" if ("incoming" in _d or "inbound" in _d) else "Out SMS")
            elif "voice" in _t or "call" in _t: _ct.append("In Call" if ("incoming" in _d or "inbound" in _d) else "Out Call")
            elif "data" in _t or "internet" in _t or "gprs" in _t: _ct.append("Data In" if ("incoming" in _d or "inbound" in _d) else "Data Out")
            else: _ct.append("Out Call")
        final["Call Type"] = _ct
        final["A Party"] = df["A_NUMBER"].apply(clean_number)
        final["B Party"] = df["B_NUMBER"].apply(clean_number)
        final["Date"] = dt.dt.strftime("%d-%m-%y")
        final["Time"] = dt.dt.strftime("%H:%M:%S")
        final["Duration"] = pd.to_numeric(df["CALL_DURATION"], errors="coerce").fillna(0).astype(int)
        final["IMEI"] = df["IMEI"]
        cell = df["CELL_ID"].astype(str).str.strip()
        final["LAC"] = cell.str[:5]
        final["Cell ID"] = cell.str[5:]
        final["Network"] = "UFONE"
        final["_dt"] = dt
        return final


    def parse_jazz_df(df):
        df.columns = [c.strip() for c in df.columns]
        # NEW Jazz CDR - CallType, Aparty, BParty, Datetime, Duration, cellid, Imsi, Imei, SiteLocation, Longitude and Latitude, Node ID, IP, Port
        if "Datetime" in df.columns and "Aparty" in df.columns:
            dt = pd.to_datetime(df["Datetime"], errors="coerce", format="mixed")
            def _jazz_decode_b(v):
                s = str(v).strip()
                if not s or s.lower() == "nan": return ""
                if len(s) >= 4 and len(s) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in s):
                    try:
                        _d = bytes.fromhex(s).decode("ascii", errors="strict")
                        if _d.isprintable() and any(c.isalpha() for c in _d): return _d
                    except Exception: pass
                return s
            def _jazz_lac_cid(cell_val):
                s = str(cell_val).strip()
                lac_hex = s[:3][::-1]; cell_hex = s[-4:][::-1]
                try: lac = int(lac_hex, 16)
                except: lac = ""
                try: cellid = int(cell_hex, 16)
                except: cellid = ""
                return lac, cellid
            final = pd.DataFrame()
            final["Call Type"] = df["CallType"].apply(clean_call_type)
            final["A Party"] = df["Aparty"].apply(clean_number)
            final["B Party"] = df["BParty"].apply(lambda x: clean_number(_jazz_decode_b(x)))
            final["Date"] = dt.dt.strftime("%d-%m-%y"); final["Time"] = dt.dt.strftime("%H:%M:%S")
            final["Duration"] = pd.to_numeric(df["Duration"], errors="coerce").fillna(0).astype(int)
            final["IMEI"] = df["Imei"].astype(str).str.strip() if "Imei" in df.columns else ""
            _lac_list=[]; _cid_list=[]
            for v in (df["cellid"] if "cellid" in df.columns else []):
                l,c = _jazz_lac_cid(v); _lac_list.append(l); _cid_list.append(c)
            final["LAC"]=_lac_list; final["Cell ID"]=_cid_list; final["Network"]="JAZZ"; final["_dt"]=dt
            _locs=[]; _lats=[]; _lngs=[]
            _ll_col = df["Longitude and Latitude"].astype(str) if "Longitude and Latitude" in df.columns else pd.Series([""]*len(df))
            for _v, _ll in zip(df["SiteLocation"].astype(str) if "SiteLocation" in df.columns else [""]*len(df), _ll_col):
                _parts=[q.strip() for q in str(_v).split("|")]
                _locs.append(_parts[0])
                if len(_parts) >= 3: _lats.append(_parts[1]); _lngs.append(_parts[2])
                elif str(_ll).strip() not in ("", "nan") and "|" in str(_ll):
                    _lp=[q.strip() for q in str(_ll).split("|")]; _lats.append(_lp[0] if len(_lp)>0 else ""); _lngs.append(_lp[1] if len(_lp)>1 else "")
                else: _lats.append(""); _lngs.append("")
            final["Location"]=_locs; final["Lat"]=_lats; final["Lng"]=_lngs
            return final
        # OLD Jazz format (Date And Time / A-Party / Cell ID hex 4/4) - waisa hi
        raw = pd.to_numeric(df["Date And Time"], errors="coerce")
        dt_text = pd.to_datetime(df["Date And Time"], errors="coerce")
        dt_num = pd.to_datetime(raw, origin="1899-12-30", unit="D", errors="coerce")
        is_num = raw.notna()
        dt = dt_num.where(is_num, dt_text)
        def jazz_lac_cell(cell_val):
            s = str(cell_val).strip()
            lac_hex = s[:4][::-1]; cell_hex = s[4:8][::-1]
            try: lac = int(lac_hex, 16)
            except: lac = ""
            try: cellid = int(cell_hex, 16)
            except: cellid = ""
            return lac, cellid
        lac_list=[]; cell_list=[]
        for v in df["Cell ID"]:
            l,c = jazz_lac_cell(v); lac_list.append(l); cell_list.append(c)
        final = pd.DataFrame()
        final["Call Type"] = df["Call Type"].apply(clean_call_type)
        final["A Party"] = df["A-Party"].apply(clean_number)
        final["B Party"] = df["B-Party"].apply(clean_number)
        final["Date"] = dt.dt.strftime("%d-%m-%y")
        final["Time"] = dt.dt.strftime("%H:%M:%S")
        final["Duration"] = pd.to_numeric(df["Duration"], errors="coerce").fillna(0).astype(int)
        final["IMEI"] = df["IMEI"]; final["LAC"] = lac_list; final["Cell ID"] = cell_list; final["Network"] = "JAZZ"; final["_dt"] = dt
        return final


    def parse_telenor_df(df):
        df.columns = [c.strip() for c in df.columns]
        df = df.dropna(subset=["MSISDN"]); df = df[df["MSISDN"].astype(str).str.strip() != ""]
        # NEW Telenor CDR - INBOUND_OUTBOUND_IND = INCOMING / OUTGOING / DATA, CALL_TYPE = CALL / VOLTE / SMS / GPRS
        _ind_vals = set(df["INBOUND_OUTBOUND_IND"].astype(str).str.strip().str.upper().unique().tolist()) if "INBOUND_OUTBOUND_IND" in df.columns else set()
        if _ind_vals & {"INCOMING", "OUTGOING", "DATA"}:
            dt = pd.to_datetime(df["CALL_START_DT_TM"].astype(str).str.strip(), errors="coerce", format="mixed")
            tmp = pd.DataFrame()
            _ct=[]
            for _ind, _cty in zip(df["INBOUND_OUTBOUND_IND"].astype(str), df["CALL_TYPE"].astype(str) if "CALL_TYPE" in df.columns else ["CALL"]*len(df)):
                _iu=str(_ind).upper().strip(); _cu=str(_cty).upper()
                # "OUTGOING" ke andar "IN" aata hai - is liye poora lafz "INCOMING" check karo
                if "GPRS" in _cu or _iu == "DATA": _ct.append("Data Out" if _iu == "OUTGOING" else "Data In")
                elif "SMS" in _cu: _ct.append("Out SMS" if _iu == "OUTGOING" else "In SMS")
                elif _iu == "INCOMING": _ct.append("In Call")
                else: _ct.append("Out Call")
            tmp["Call Type"]=_ct
            tmp["A Party"]=df["MSISDN"].apply(clean_number)
            _b=[]
            for _ind, _dial, _org in zip(df["INBOUND_OUTBOUND_IND"].astype(str), df["CALL_DIALED_NUM"].astype(str) if "CALL_DIALED_NUM" in df.columns else [""]*len(df), df["call_org_num"].astype(str) if "call_org_num" in df.columns else [""]*len(df)):
                if str(_ind).upper().strip() == "INCOMING": _b.append(clean_number(_org))
                else: _b.append(clean_number(_dial))
            tmp["B Party"]=_b
            # DATA rows me B Party khali ho to "Internet" likho (raw me kuch nahi hota)
            tmp.loc[(tmp["Call Type"].isin(["Data In", "Data Out"])) & (tmp["B Party"].astype(str).str.strip() == ""), "B Party"] = "Internet"
            tmp["Date"]=dt.dt.strftime("%d-%m-%y"); tmp["Time"]=dt.dt.strftime("%H:%M:%S")
            tmp["Duration"]=pd.to_numeric(df["Call_Network_Volume"], errors="coerce").fillna(0).astype(int)
            tmp["IMEI"]=df["IMEI"].astype(str).str.strip() if "IMEI" in df.columns else ""
            _lac=[]; _cid=[]
            _cell_col = df["Cell_SITE_ID"].astype(str) if "Cell_SITE_ID" in df.columns else pd.Series([""]*len(df))
            _site_col = df["Site_Id"].astype(str) if "Site_Id" in df.columns else pd.Series([""]*len(df))
            for _cc, _ss in zip(_cell_col, _site_col):
                _s = str(_cc).strip().split(".")[0]
                if _s in ("", "nan", "-10", "-1") or len(_s) < 4:
                    _s = str(_ss).strip().split(".")[0]
                if _s in ("", "nan"): _lac.append(""); _cid.append("")
                else:
                    _h=len(_s)//2; _lac.append(_s[:_h]); _cid.append(_s[_h:])
            tmp["LAC"]=_lac; tmp["Cell ID"]=_cid; tmp["Network"]="TELENOR"; tmp["_dt"]=dt
            tmp["Location"]=df["location"].astype(str).replace({"nan": ""}).fillna("") if "location" in df.columns else ""
            tmp["Lat"]=df["lat"].astype(str).replace({"nan": ""}).fillna("") if "lat" in df.columns else ""
            tmp["Lng"]=df["longitude"].astype(str).replace({"nan": ""}).fillna("") if "longitude" in df.columns else ""
            return tmp
        # OLD Telenor format (INBOUND_OUTBOUND_IND = 0/1/2) - waisa hi
        dt = df["CALL_START_DT_TM"].apply(parse_telenor_date)
        tmp = pd.DataFrame()
        ind = df["INBOUND_OUTBOUND_IND"].astype(str).str.strip()
        direction = ind.map({"0": "INTERNET", "1": "OUTGOING", "2": "INCOMING"}).fillna(ind)
        real_type = df["CALL_TYPE"].astype(str).str.strip().str.upper() if "CALL_TYPE" in df.columns else pd.Series(["CALL"]*len(df))
        merged=[]
        for d,t in zip(direction, real_type):
            if t=="GPRS" or d=="INTERNET": merged.append("GPRS")
            elif d=="INCOMING" and t=="CALL": merged.append("In Call")
            elif d=="OUTGOING" and t=="CALL": merged.append("Out Call")
            elif d=="INCOMING" and t=="SMS": merged.append("In SMS")
            elif d=="OUTGOING" and t=="SMS": merged.append("Out SMS")
            elif d=="INCOMING": merged.append("In Call")
            elif d=="OUTGOING": merged.append("Out Call")
            else: merged.append("Out Call")
        tmp["Call Type"]=merged; tmp["A Party"]=df["MSISDN"].apply(clean_number)
        tmp["B Party"]=df["CALL_DIALED_NUM"].apply(clean_number) if "CALL_DIALED_NUM" in df.columns else df["CALL_ORIG_NUM"].apply(clean_number)
        # GPRS rows me B Party khali ho to "Internet" likho (raw me kuch nahi hota)
        tmp.loc[(tmp["Call Type"] == "GPRS") & (tmp["B Party"].astype(str).str.strip() == ""), "B Party"] = "Internet"
        tmp["Date"]=dt.dt.strftime("%d-%m-%y"); tmp["Time"]=dt.dt.strftime("%H:%M:%S")
        tmp["Duration"]=pd.to_numeric(df["Call_Network_Volume"], errors="coerce").fillna(0).astype(int)
        tmp["IMEI"]=df["IMEI"]; tmp["LAC"]=df["Lac_Id"]; tmp["Cell ID"]=df["Site_Id"]; tmp["Network"]="TELENOR"; tmp["_dt"]=dt
        return tmp


    def parse_zong_df(df):
        df.columns = [c.strip() for c in df.columns]
        # NEW Zong CDR (Single CDR wali file): MSISDN / BNUMBER / CALL_TYPE / STRT_TM (MM/DD/YYYY) / MINS / SECS / SITE_ADDRESS / LAT / LNG
        if "MSISDN" in df.columns and "BNUMBER" in df.columns:
            _dt = pd.to_datetime(df["STRT_TM"], format="%m/%d/%Y %H:%M:%S", errors="coerce")
            _dt_fb = pd.to_datetime(df["STRT_TM"], errors="coerce", dayfirst=False)  # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai, is liye list se combine
            _dt = pd.Series([_a if pd.notna(_a) else _b for _a, _b in zip(_dt, _dt_fb)], index=_dt.index)
            _dt = pd.to_datetime(_dt, errors="coerce")
            _out = pd.DataFrame()
            _ct = df["CALL_TYPE"].astype(str).str.strip() if "CALL_TYPE" in df.columns else pd.Series([""]*len(df))
            _map = []
            for _v in _ct:
                _u = str(_v).upper()
                # "OUTGOING" ke andar "IN" aata hai - is liye poora lafz "INCOMING" check karo
                if "SMS" in _u: _map.append("In SMS" if "INCOMING" in _u else "Out SMS")
                elif "CALL" in _u or "VOICE" in _u: _map.append("In Call" if "INCOMING" in _u else "Out Call")
                else: _map.append("Out Call")
            _out["Call Type"] = _map
            _out["A Party"] = df["MSISDN"].apply(clean_number)
            _out["B Party"] = df["BNUMBER"].apply(clean_number)
            _out["Date"] = _dt.dt.strftime("%d-%m-%y"); _out["Time"] = _dt.dt.strftime("%H:%M:%S")
            _m = pd.to_numeric(df["MINS"], errors="coerce").fillna(0) if "MINS" in df.columns else 0
            _s = pd.to_numeric(df["SECS"], errors="coerce").fillna(0) if "SECS" in df.columns else 0
            _out["Duration"] = (_m*60 + _s).astype(int) if "MINS" in df.columns else 0
            _out["IMEI"] = df["IMEI"].astype(str).str.strip() if "IMEI" in df.columns else ""
            _out["LAC"] = df["LAC_ID"] if "LAC_ID" in df.columns else ""
            _out["Cell ID"] = df["CELL_ID"] if "CELL_ID" in df.columns else ""
            _out["Network"] = "ZONG"; _out["_dt"] = _dt
            _out["Location"] = df["SITE_ADDRESS"].astype(str).str.strip() if "SITE_ADDRESS" in df.columns else ""
            _out["Lat"] = df["LAT"].astype(str).str.strip() if "LAT" in df.columns else ""
            _out["Lng"] = df["LNG"].astype(str).str.strip() if "LNG" in df.columns else ""
            return _out
        # OLD Zong format (DIR_FLG / DLG_NO) - waisa hi
        dt = pd.to_datetime(df["STRT_TM"], errors="coerce")
        final = pd.DataFrame()
        dir_col = df["DIR_FLG"].astype(str).str.strip().str.lower()
        final["Call Type"] = dir_col.map({"incomming":"In Call","incoming":"In Call","outgoing":"Out Call","outcomming":"Out Call"}).fillna("Out Call")
        final["A Party"]=df["DLG_NO"].apply(clean_number); final["B Party"]=df["DLD_NO"].apply(clean_number)
        final["Date"]=dt.dt.strftime("%d-%m-%y"); final["Time"]=dt.dt.strftime("%H:%M:%S")
        _cols = {str(c).strip().upper(): str(c).strip() for c in df.columns}
        _min_col = None; _sec_col = None
        for k,v in _cols.items():
            if "MIN" in k and "MINUTE" in k:
                _min_col = v
            if k == "SEC" or "SECOND" in k:
                _sec_col = v
        if _min_col is not None and _sec_col is not None:
            _m = pd.to_numeric(df[_min_col], errors="coerce").fillna(0)
            _s = pd.to_numeric(df[_sec_col], errors="coerce").fillna(0)
            final["Duration"] = (_m*60 + _s).astype(int)
        else:
            final["Duration"]=pd.to_numeric(df["DRTN"], errors="coerce").fillna(0).astype(int)
        imei_1 = df["CLD_IMIE"].astype(str).str.strip() if "CLD_IMIE" in df.columns else ""
        imei_2 = df["CLG_IMEI"].astype(str).str.strip() if "CLG_IMEI" in df.columns else ""
        merged_imei=[]
        for a,b in zip(imei_1, imei_2):
            if str(a).strip() != "" and str(a).lower() != "nan": merged_imei.append(str(a).strip())
            elif str(b).strip() != "" and str(b).lower() != "nan": merged_imei.append(str(b).strip())
            else: merged_imei.append("")
        final["IMEI"]=merged_imei; final["LAC"]=df["LAC_ID"]; final["Cell ID"]=df["CELL_ID"]; final["Network"]="ZONG"; final["_dt"]=dt
        return final


    def detect_network(df, filename=""):
        cols=[str(c).strip().upper() for c in df.columns]
        if "CALL_START_TIME" in cols and "A_NUMBER" in cols: return "UFONE"
        if "DATE AND TIME" in cols and "A-PARTY" in cols: return "JAZZ"
        if "CALL_START_DT_TM" in cols and "MSISDN" in cols: return "TELENOR"
        if "STRT_TM" in cols and "DLG_NO" in cols: return "ZONG"
        lname=filename.lower()
        if "ufone" in lname: return "UFONE"
        if "jazz" in lname or "mobilink" in lname: return "JAZZ"
        if "telenor" in lname: return "TELENOR"
        if "zong" in lname: return "ZONG"
        return "UNKNOWN"

    # ===== CDR UFONE - CELL ID HALF-HALF - LAC + CID - LOCK - NA CHHERNA =====
    def split_cell_id_half(v):
        s = str(v).strip()
        if s == "" or s.lower() == "nan" or s == "0":
            return "", ""
        if s.endswith(".0"):
            s = s[:-2]
        s = "".join([c for c in s if c.isdigit()])
        if len(s) < 2:
            return "", s
        h = len(s) // 2
        return s[:h], s[h:]

    def read_cdr_ufone_file(f):
        lname = f.name.lower()
        f.seek(0)
        if lname.endswith(".csv"):
            try:
                return pd.read_csv(f, dtype=str, encoding="utf-8")
            except:
                f.seek(0)
                return pd.read_csv(f, dtype=str, encoding="latin1")
        elif lname.endswith(".xlsx") or lname.endswith(".xls"):
            xls = pd.ExcelFile(f)
            for sh in xls.sheet_names:
                try:
                    tmp = pd.read_excel(f, sheet_name=sh, dtype=str, nrows=2)
                    cols = [str(c).strip().upper() for c in tmp.columns]
                    if "A NUMBER" in cols or "A" in cols:
                        return pd.read_excel(f, sheet_name=sh, dtype=str)
                except:
                    continue
            return pd.read_excel(f, sheet_name=0, dtype=str)
        return None

    def build_cdr_ufone_output(raw_df):
        raw = raw_df.copy()
        raw.columns = [str(c).strip() for c in raw.columns]
        cmap = {str(c).strip().upper(): str(c).strip() for c in raw.columns}
        def col(*names):
            for n in names:
                if n.upper() in cmap:
                    return cmap[n.upper()]
            return None
        cIMEI = col("IMEI"); cA = col("A Number","A"); cB = col("B Number","B")
        cSTART = col("Start Time"); cTYPE = col("Type"); cDIR = col("Direction"); cLOC = col("Location","LOC")
        cCELL = col("Cell Id","Cell ID","CID")
        cLAT = col("Latitude","LAT"); cLNG = col("Longitude","LNG"); cDUR = col("Duration","DUR")
        df = pd.DataFrame()
        df["A Party"] = raw[cA].apply(clean_number) if cA else ""
        df["B Party"] = raw[cB].apply(clean_number) if cB else ""
        _type = raw[cTYPE].astype(str).str.strip().str.upper() if cTYPE else pd.Series([""]*len(raw))
        _dir = raw[cDIR].astype(str).str.strip().str.upper() if cDIR else pd.Series([""]*len(raw))
        calltypes = []
        for t, d in zip(_type, _dir):
            if t == "VOICE" and d == "INCOMING":
                calltypes.append("IC")
            elif t == "VOICE" and d == "OUTGOING":
                calltypes.append("OG")
            elif t == "SMS" and d == "INCOMING":
                calltypes.append("ISMS")
            elif t == "SMS" and d == "OUTGOING":
                calltypes.append("OSMS")
            elif t == "DATA":
                calltypes.append("DATA")
            else:
                calltypes.append(t)
        df["Call Type"] = calltypes
        _dt = pd.to_datetime(raw[cSTART], errors="coerce") if cSTART else pd.Series([pd.NaT]*len(raw))
        df["Date"] = _dt.dt.strftime("%Y-%m-%d")
        df["Time"] = _dt.dt.strftime("%H:%M:%S")
        df["Duration"] = pd.to_numeric(raw[cDUR], errors="coerce").fillna(0).astype(int) if cDUR else 0
        lac_list = []; cid_list = []
        if cCELL:
            for v in raw[cCELL]:
                l, c = split_cell_id_half(v)
                lac_list.append(l); cid_list.append(c)
        else:
            lac_list = [""]*len(raw); cid_list = [""]*len(raw)
        df["LAC"] = lac_list
        df["CID"] = cid_list
        df["IMEI"] = raw[cIMEI].astype(str).str.strip() if cIMEI else ""
        df["Location"] = raw[cLOC].astype(str).str.strip() if cLOC else ""
        df["LAT"] = raw[cLAT].astype(str).str.strip() if cLAT else ""
        df["LNG"] = raw[cLNG].astype(str).str.strip() if cLNG else ""
        df["_dt"] = _dt
        df["_dur_min"] = df["Duration"] / 60.0
        cdr_data = df[["Call Type","A Party","B Party","Date","Time","Duration","IMEI","LAC","CID","Location","LAT","LNG"]].copy()
        summ_base = df[df["Call Type"] != "DATA"].copy()
        summ_rows = []
        for (a,b), g in summ_base.groupby(["A Party","B Party"]):
            summ_rows.append({
                "A": a, "B": b,
                "IC": int((g["Call Type"]=="IC").sum()),
                "ISMS": int((g["Call Type"]=="ISMS").sum()),
                "OG": int((g["Call Type"]=="OG").sum()),
                "OSMS": int((g["Call Type"]=="OSMS").sum()),
                "Total": len(g),
                "IC (Seconds)": int(round(g.loc[g["Call Type"]=="IC","_dur_min"].sum()*60)),
                "OG (Seconds)": int(round(g.loc[g["Call Type"]=="OG","_dur_min"].sum()*60)),
                "Total Seconds": int(round(g["_dur_min"].sum()*60)),
                "First Call": g["_dt"].min().strftime("%Y-%m-%d") if pd.notna(g["_dt"].min()) else "",
                "Last Call": g["_dt"].max().strftime("%Y-%m-%d") if pd.notna(g["_dt"].max()) else "",
                "Total Days": int(g["Date"].nunique()),
            })
        summary = pd.DataFrame(summ_rows).sort_values("Total", ascending=False) if summ_rows else pd.DataFrame(columns=["A","B","IC","ISMS","OG","OSMS","Total","IC (Seconds)","OG (Seconds)","Total Seconds","First Call","Last Call","Total Days"])
        loc_base = df[df["Call Type"] != "DATA"].copy()
        loc_rows = []
        for loc, g in loc_base.groupby("Location"):
            loc_rows.append({
                "Location": loc,
                "IC": int((g["Call Type"]=="IC").sum()),
                "ISMS": int((g["Call Type"]=="ISMS").sum()),
                "OG": int((g["Call Type"]=="OG").sum()),
                "OSMS": int((g["Call Type"]=="OSMS").sum()),
                "Total": len(g),
                "First Call": g["_dt"].min().strftime("%Y-%m-%d") if pd.notna(g["_dt"].min()) else "",
                "Last Call": g["_dt"].max().strftime("%Y-%m-%d") if pd.notna(g["_dt"].max()) else "",
                "T_Locations": int(g["Location"].nunique()),
                "T_Days": int(g["Date"].nunique()),
            })
        loc_sum = pd.DataFrame(loc_rows).sort_values("Total", ascending=False) if loc_rows else pd.DataFrame(columns=["Location","IC","ISMS","OG","OSMS","Total","First Call","Last Call","T_Locations","T_Days"])
        imei_rows = []
        for imei, g in df.groupby("IMEI"):
            _nd = g[g["Call Type"] != "DATA"]
            imei_rows.append({
                "IMEI": imei,
                "OG": int((g["Call Type"]=="OG").sum()),
                "ISMS": int((g["Call Type"]=="ISMS").sum()),
                "IC": int((g["Call Type"]=="IC").sum()),
                "OSMS": int((g["Call Type"]=="OSMS").sum()),
                "Total": len(_nd),
                "Total Duration": int(g["Duration"].sum()),
                "First Use": g["_dt"].min().strftime("%Y-%m-%d") if pd.notna(g["_dt"].min()) else "",
                "Last Use": g["_dt"].max().strftime("%Y-%m-%d") if pd.notna(g["_dt"].max()) else "",
                "Days Used": int(g["Date"].nunique()),
            })
        imei_sum = pd.DataFrame(imei_rows).sort_values("Total", ascending=False) if imei_rows else pd.DataFrame(columns=["IMEI","OG","ISMS","IC","OSMS","Total","Total Duration","First Use","Last Use","Days Used"])
        night = df.copy()
        _t = pd.to_datetime(night["Time"], errors="coerce")
        night["_hour"] = _t.dt.hour + _t.dt.minute/60
        night = night[(night["_hour"] >= 2) & (night["_hour"] < 8)]
        if len(night) > 0:
            night_rows = []
            for (d, loc, lac, cid), g in night.groupby(["Date","Location","LAC","CID"]):
                night_rows.append({
                    "Date": d, "Location": loc, "LAC": lac, "CID": cid,
                    "Night Count": len(g),
                    "First Call": g["Time"].min(), "Last Call": g["Time"].max(),
                    "Total Locations": int(g["Location"].nunique()),
                })
            night_sum = pd.DataFrame(night_rows).sort_values(["Date","Night Count"], ascending=[True, False])
        else:
            night_sum = pd.DataFrame([{"Date":"No record 02:00-08:00","Location":"","LAC":"","CID":"","Night Count":0,"First Call":"","Last Call":"","Total Locations":0}])
        return raw, cdr_data, summary, loc_sum, imei_sum, night_sum

    # ===== CDR JAZZ - NAYA - UFONE JAISE 6 SHEETS =====
    def decode_jazz_bparty(v):
        s = str(v).strip()
        if s == "" or s.lower() == "nan":
            return ""
        # Agar Hex me naam hai - jaise 4A617A7A = Jazz, 53455454494E47 = SETTING - to decode karo
        # Sirf tab jab length even hai, sab Hex chars hain, aur decode hone ke baad sab printable letters hain
        try:
            if len(s) % 2 == 0 and len(s) >= 4 and all(c in "0123456789ABCDEFabcdef" for c in s):
                b = bytes([int(s[i:i+2], 16) for i in range(0, len(s), 2)])
                txt = b.decode("ascii", errors="strict")
                if all(32 <= ord(ch) <= 126 for ch in txt) and any(ch.isalpha() for ch in txt):
                    return txt.strip()
        except:
            pass
        # Warna number hai - 92 / 0 hatao
        return clean_number(s)

    def jazz_cdr_lac_cid(cell_val):
        s = str(cell_val).strip().upper()
        if s == "" or s.lower() == "nan":
            return "", ""
        # 7 digit ho to aage 0 laga ke 8 karo
        if len(s) < 8:
            s = s.zfill(8)
        s = s[:8]
        # Jazz BTS wala ulta formula - pehle 4 ulta = LAC, baad wale 4 ulta = CID
        lac_hex = s[:4][::-1]
        cell_hex = s[4:8][::-1]
        try: lac = int(lac_hex, 16)
        except: lac = ""
        try: cid = int(cell_hex, 16)
        except: cid = ""
        return lac, cid

    def parse_jazz_site_location(v):
        s = str(v).strip()
        if s == "" or s.lower() == "nan" or s == "?":
            return "?", "", ""
        parts = s.split("|")
        loc = parts[0].strip()
        lat = parts[1].strip() if len(parts) > 1 else ""
        lng = parts[2].strip() if len(parts) > 2 else ""
        return loc, lat, lng

    def read_cdr_jazz_file(f):
        lname = f.name.lower()
        f.seek(0)
        if lname.endswith(".csv"):
            try:
                return pd.read_csv(f, dtype=str, encoding="utf-8")
            except:
                f.seek(0)
                return pd.read_csv(f, dtype=str, encoding="latin1")
        elif lname.endswith(".xlsx") or lname.endswith(".xls"):
            xls = pd.ExcelFile(f)
            for sh in xls.sheet_names:
                try:
                    tmp = pd.read_excel(f, sheet_name=sh, dtype=str, nrows=2)
                    cols = [str(c).strip().upper() for c in tmp.columns]
                    if "APARTY" in cols or "A PARTY" in cols:
                        return pd.read_excel(f, sheet_name=sh, dtype=str)
                except:
                    continue
            return pd.read_excel(f, sheet_name=0, dtype=str)
        return None

    def build_cdr_jazz_output(raw_df):
        raw = raw_df.copy()
        raw.columns = [str(c).strip() for c in raw.columns]
        cmap = {str(c).strip().upper(): str(c).strip() for c in raw.columns}
        def col(*names):
            for n in names:
                if n.upper() in cmap:
                    return cmap[n.upper()]
            return None
        cCALL = col("CallType","Call Type"); cA = col("Aparty","A Party","A"); cB = col("BParty","B Party","B")
        cDT = col("Datetime","DateTime"); cDUR = col("Duration","DUR")
        cCELL = col("cellid","Cell Id","Cell ID"); cIMEI = col("Imei","IMEI"); cSITE = col("SiteLocation","Site Location")
        df = pd.DataFrame()
        df["A Party"] = raw[cA].apply(clean_number) if cA else ""
        df["B Party"] = raw[cB].apply(decode_jazz_bparty) if cB else ""
        # CallType - InComing = IC, Outgoing = OG, Incoming SMS = ISMS, Outgoing SMS = OSMS
        _ct = raw[cCALL].astype(str).str.strip() if cCALL else pd.Series([""]*len(raw))
        calltypes = []
        for t in _ct:
            tl = t.strip().lower()
            if tl == "incoming sms":
                calltypes.append("ISMS")
            elif tl == "outgoing sms":
                calltypes.append("OSMS")
            elif tl == "incoming":
                calltypes.append("IC")
            elif tl == "outgoing":
                calltypes.append("OG")
            else:
                calltypes.append(t)
        df["Call Type"] = calltypes
        _dt = pd.to_datetime(raw[cDT], errors="coerce") if cDT else pd.Series([pd.NaT]*len(raw))
        df["Date"] = _dt.dt.strftime("%Y-%m-%d")
        df["Time"] = _dt.dt.strftime("%H:%M:%S")
        df["Duration"] = pd.to_numeric(raw[cDUR], errors="coerce").fillna(0).astype(int) if cDUR else 0
        lac_list = []; cid_list = []
        if cCELL:
            for v in raw[cCELL]:
                l, c = jazz_cdr_lac_cid(v)
                lac_list.append(l); cid_list.append(c)
        else:
            lac_list = [""]*len(raw); cid_list = [""]*len(raw)
        df["LAC"] = lac_list
        df["CID"] = cid_list
        df["IMEI"] = raw[cIMEI].astype(str).str.strip() if cIMEI else ""
        loc_list = []; lat_list = []; lng_list = []
        if cSITE:
            for v in raw[cSITE]:
                lo, la, ln = parse_jazz_site_location(v)
                loc_list.append(lo); lat_list.append(la); lng_list.append(ln)
        else:
            loc_list = [""]*len(raw); lat_list = [""]*len(raw); lng_list = [""]*len(raw)
        df["Location"] = loc_list
        df["LAT"] = lat_list
        df["LNG"] = lng_list
        df["_dt"] = _dt
        df["_dur_min"] = df["Duration"] / 60.0
        # CDR Data - Ufone jaisi 12 column
        cdr_data = df[["Call Type","A Party","B Party","Date","Time","Duration","IMEI","LAC","CID","Location","LAT","LNG"]].copy()
        # Summary - Ufone jaisa - DATA column nahi, Total Locations nahi
        summ_base = df[df["Call Type"] != "DATA"].copy()
        summ_rows = []
        for (a,b), g in summ_base.groupby(["A Party","B Party"]):
            summ_rows.append({
                "A": a, "B": b,
                "IC": int((g["Call Type"]=="IC").sum()),
                "ISMS": int((g["Call Type"]=="ISMS").sum()),
                "OG": int((g["Call Type"]=="OG").sum()),
                "OSMS": int((g["Call Type"]=="OSMS").sum()),
                "Total": len(g),
                "IC (Seconds)": round(g.loc[g["Call Type"]=="IC","_dur_min"].sum()*60, 2),
                "OG (Seconds)": round(g.loc[g["Call Type"]=="OG","_dur_min"].sum()*60, 2),
                "Total Seconds": round(g["_dur_min"].sum()*60, 2),
                "First Call": g["_dt"].min().strftime("%Y-%m-%d") if pd.notna(g["_dt"].min()) else "",
                "Last Call": g["_dt"].max().strftime("%Y-%m-%d") if pd.notna(g["_dt"].max()) else "",
                "Total Days": int(g["Date"].nunique()),
            })
        summary = pd.DataFrame(summ_rows).sort_values("Total", ascending=False) if summ_rows else pd.DataFrame(columns=["A","B","IC","ISMS","OG","OSMS","Total","IC (Seconds)","OG (Seconds)","Total Seconds","First Call","Last Call","Total Days"])
        # Location Summary - DATA column nahi
        loc_base = df[df["Call Type"] != "DATA"].copy()
        loc_rows = []
        for loc, g in loc_base.groupby("Location"):
            loc_rows.append({
                "Location": loc,
                "IC": int((g["Call Type"]=="IC").sum()),
                "ISMS": int((g["Call Type"]=="ISMS").sum()),
                "OG": int((g["Call Type"]=="OG").sum()),
                "OSMS": int((g["Call Type"]=="OSMS").sum()),
                "Total": len(g),
                "First Call": g["_dt"].min().strftime("%Y-%m-%d") if pd.notna(g["_dt"].min()) else "",
                "Last Call": g["_dt"].max().strftime("%Y-%m-%d") if pd.notna(g["_dt"].max()) else "",
                "T_Locations": int(g["Location"].nunique()),
                "T_Days": int(g["Date"].nunique()),
            })
        loc_sum = pd.DataFrame(loc_rows).sort_values("Total", ascending=False) if loc_rows else pd.DataFrame(columns=["Location","IC","ISMS","OG","OSMS","Total","First Call","Last Call","T_Locations","T_Days"])
        # IMEI Summary - Ufone jaisa
        imei_rows = []
        for imei, g in df.groupby("IMEI"):
            _nd = g[g["Call Type"] != "DATA"]
            imei_rows.append({
                "IMEI": imei,
                "OG": int((g["Call Type"]=="OG").sum()),
                "ISMS": int((g["Call Type"]=="ISMS").sum()),
                "IC": int((g["Call Type"]=="IC").sum()),
                "OSMS": int((g["Call Type"]=="OSMS").sum()),
                "Total": len(_nd),
                "Total Duration": int(g["Duration"].sum()),
                "First Use": g["_dt"].min().strftime("%Y-%m-%d") if pd.notna(g["_dt"].min()) else "",
                "Last Use": g["_dt"].max().strftime("%Y-%m-%d") if pd.notna(g["_dt"].max()) else "",
                "Days Used": int(g["Date"].nunique()),
            })
        imei_sum = pd.DataFrame(imei_rows).sort_values("Total", ascending=False) if imei_rows else pd.DataFrame(columns=["IMEI","OG","ISMS","IC","OSMS","Total","Total Duration","First Use","Last Use","Days Used"])
        # Night Stay - 2am to 8am - First Call / Last Call / Total Locations
        night = df.copy()
        _t = pd.to_datetime(night["Time"], errors="coerce")
        night["_hour"] = _t.dt.hour + _t.dt.minute/60
        night = night[(night["_hour"] >= 2) & (night["_hour"] < 8)]
        if len(night) > 0:
            night_rows = []
            for (d, loc, lac, cid), g in night.groupby(["Date","Location","LAC","CID"]):
                night_rows.append({
                    "Date": d, "Location": loc, "LAC": lac, "CID": cid,
                    "Night Count": len(g),
                    "First Call": g["Time"].min(), "Last Call": g["Time"].max(),
                    "Total Locations": int(g["Location"].nunique()),
                })
            night_sum = pd.DataFrame(night_rows).sort_values(["Date","Night Count"], ascending=[True, False])
        else:
            night_sum = pd.DataFrame([{"Date":"No record 02:00-08:00","Location":"","LAC":"","CID":"","Night Count":0,"First Call":"","Last Call":"","Total Locations":0}])
        return raw, cdr_data, summary, loc_sum, imei_sum, night_sum


    # ==================== TAB 1 - UFONE BTS - .txt ====================
    if selected_tab == 0 and st.session_state.mode == "BTS":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>Ufone - .txt files</div>")
        uploaded_files = st.file_uploader("Upload Ufone .txt files", type=["txt"], accept_multiple_files=True, key="ufone")
        if uploaded_files:
            all_dfs=[]
            for uploaded in uploaded_files:
                try: df=pd.read_csv(uploaded, sep="\t", encoding="utf-16", dtype=str)
                except: uploaded.seek(0); df=pd.read_csv(uploaded, sep="\t", encoding="utf-8", dtype=str)
                df.columns=[c.strip() for c in df.columns]; all_dfs.append(df)
            df=pd.concat(all_dfs, ignore_index=True); dt=pd.to_datetime(df["CALL_START_TIME"], errors="coerce")
            final=pd.DataFrame(); final["Call Type"]=[("In SMS" if ("INCOMING" in str(_d).upper() or "INBOUND" in str(_d).upper()) else "Out SMS") if "SMS" in str(_t).upper() else ("In Call" if ("INCOMING" in str(_d).upper() or "INBOUND" in str(_d).upper()) else "Out Call") if ("VOICE" in str(_t).upper() or "CALL" in str(_t).upper()) else ("Data In" if ("INCOMING" in str(_d).upper() or "INBOUND" in str(_d).upper()) else "Data Out") if ("DATA" in str(_t).upper() or "INTERNET" in str(_t).upper() or "GPRS" in str(_t).upper()) else "Out Call" for _t, _d in zip(df["CALL_TYPE_NAME"].astype(str), df["CALL_INBOUND_OUTBOUND_DESC"].astype(str))]; final["A Party"]=df["A_NUMBER"].apply(clean_number); final["B Party"]=df["B_NUMBER"].apply(clean_number); final["Date"]=dt.dt.strftime("%d-%m-%y"); final["Time"]=dt.dt.strftime("%H:%M:%S"); final["Duration"]=pd.to_numeric(df["CALL_DURATION"], errors="coerce").fillna(0).astype(int); final["IMEI"]=df["IMEI"]; cell=df["CELL_ID"].astype(str).str.strip(); final["LAC"]=cell.str[:5]; final["Cell ID"]=cell.str[5:]; final["Network"]="UFONE"; final=add_extra_columns(final, dt)
            st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;font-size:15px;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)'>✅ Done! {len(uploaded_files)} files, Total {len(final)} calls, {final['A Party'].nunique()} unique numbers</div>")
            download_section(final, "Ufone_Cleaned.xlsx")

    # ==================== TAB 2 - JAZZ BTS ====================
    if selected_tab == 1 and st.session_state.mode == "BTS":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>Jazz - .xlsx files</div>")
        uploaded_jazz = st.file_uploader("Upload Jazz .xlsx files", type=["xlsx","xls"], accept_multiple_files=True, key="jazz")
        if uploaded_jazz:
            all_dfs=[]
            for uploaded in uploaded_jazz:
                df=pd.read_excel(uploaded, dtype=str); df.columns=[c.strip() for c in df.columns]; all_dfs.append(df)
            df=pd.concat(all_dfs, ignore_index=True); raw=pd.to_numeric(df["Date And Time"], errors="coerce"); dt=pd.to_datetime(raw, unit="D", origin="1899-12-30", errors="coerce").combine_first(pd.to_datetime(df["Date And Time"], errors="coerce"))
            def jazz_lac_cell(cell_val):
                s=str(cell_val).strip(); lac_hex=s[:4][::-1]; cell_hex=s[4:8][::-1]
                try: lac=int(lac_hex,16)
                except: lac=""
                try: cellid=int(cell_hex,16)
                except: cellid=""
                return lac,cellid
            lac_list=[]; cell_list=[]
            for v in df["Cell ID"]:
                l,c=jazz_lac_cell(v); lac_list.append(l); cell_list.append(c)
            final=pd.DataFrame(); final["Call Type"]=[("In SMS" if "INCOMING" in str(_t).upper() else "Out SMS") if "SMS" in str(_t).upper() else ("In Call" if "INCOMING" in str(_t).upper() else "Out Call") for _t in df["Call Type"].astype(str)]; final["A Party"]=df["A-Party"].apply(clean_number); final["B Party"]=df["B-Party"].apply(clean_number); final["Date"]=dt.dt.strftime("%d-%m-%y"); final["Time"]=dt.dt.strftime("%H:%M:%S"); final["Duration"]=pd.to_numeric(df["Duration"], errors="coerce").fillna(0).astype(int); final["IMEI"]=df["IMEI"]; final["LAC"]=lac_list; final["Cell ID"]=cell_list; final["Network"]="JAZZ"; final=add_extra_columns(final, dt)
            st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;font-size:15px;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)'>✅ Done! {len(uploaded_jazz)} files, Total {len(final)} calls, {final['A Party'].nunique()} unique numbers</div>")
            download_section(final, "Jazz_Cleaned.xlsx")

    # ==================== TAB 3 - TELENOR BTS ====================
    if selected_tab == 2 and st.session_state.mode == "BTS":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>Telenor - .csv files</div>")
        uploaded_telenor = st.file_uploader("Upload Telenor Incoming + Outgoing .csv files", type=["csv"], accept_multiple_files=True, key="telenor")
        if uploaded_telenor:
            all_final=[]
            for uploaded in uploaded_telenor:
                df=pd.read_csv(uploaded, dtype=str); df.columns=[c.strip() for c in df.columns]; df=df.dropna(subset=["MSISDN"]); df=df[df["MSISDN"].astype(str).str.strip()!=""]; dt=df["CALL_START_DT_TM"].apply(parse_telenor_date); tmp=pd.DataFrame(); ind=df["INBOUND_OUTBOUND_IND"].astype(str).str.strip(); direction=ind.map({"0":"INTERNET","1":"OUTGOING","2":"INCOMING"}).fillna(ind); real_type=df["CALL_TYPE"].astype(str).str.strip().str.upper() if "CALL_TYPE" in df.columns else pd.Series(["CALL"]*len(df)); merged=[]
                for d,t in zip(direction, real_type):
                    if t=="GPRS" or d=="INTERNET": merged.append("GPRS")
                    elif d=="INCOMING" and t=="CALL": merged.append("In Call")
                    elif d=="OUTGOING" and t=="CALL": merged.append("Out Call")
                    elif d=="INCOMING" and t=="SMS": merged.append("In SMS")
                    elif d=="OUTGOING" and t=="SMS": merged.append("Out SMS")
                    elif d=="INCOMING": merged.append("In "+t.title())
                    elif d=="OUTGOING": merged.append("Out "+t.title())
                    else: merged.append(t.title())
                tmp["Call Type"]=merged; tmp["A Party"]=df["MSISDN"].apply(clean_number); tmp["B Party"]=df["CALL_DIALED_NUM"].apply(clean_number) if "CALL_DIALED_NUM" in df.columns else df["CALL_ORIG_NUM"].apply(clean_number); tmp["Date"]=dt.dt.strftime("%d-%m-%y"); tmp["Time"]=dt.dt.strftime("%H:%M:%S"); tmp["Duration"]=pd.to_numeric(df["Call_Network_Volume"], errors="coerce").fillna(0).astype(int); tmp["IMEI"]=df["IMEI"]; tmp["LAC"]=df["Lac_Id"]; tmp["Cell ID"]=df["Site_Id"]; tmp["Network"]="TELENOR"; tmp["_dt"]=dt; all_final.append(tmp)
            final=pd.concat(all_final, ignore_index=True); dt_all=final["_dt"]; final=final.drop(columns=["_dt"]); final=add_extra_columns(final, dt_all)
            st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;font-size:15px;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)'>✅ Done! {len(uploaded_telenor)} files, Total {len(final)} calls, {final['A Party'].nunique()} unique numbers</div>")
            download_section(final, "Telenor_Cleaned.xlsx")

    # ==================== TAB 4 - ZONG BTS ====================
    if selected_tab == 3 and st.session_state.mode == "BTS":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>Zong - .xlsx files</div>")
        uploaded_zong = st.file_uploader("Upload Zong .xlsx files", type=["xlsx","xls"], accept_multiple_files=True, key="zong")
        if uploaded_zong:
            all_dfs=[]
            for uploaded in uploaded_zong:
                df=pd.read_excel(uploaded, dtype=str); df.columns=[c.strip() for c in df.columns]; all_dfs.append(df)
            df=pd.concat(all_dfs, ignore_index=True); dt=pd.to_datetime(df["STRT_TM"], errors="coerce"); final=pd.DataFrame(); dir_col=df["DIR_FLG"].astype(str).str.strip().str.lower(); final["Call Type"]=dir_col.map({"incomming":"In Call","incoming":"In Call","outgoing":"Out Call","outcomming":"Out Call"}).fillna(df["DIR_FLG"]); _dlg=df["DLG_NO"].apply(clean_number); _dld=df["DLD_NO"].apply(clean_number); _in=dir_col.str.contains("incom"); final["A Party"]=_dld.where(_in,_dlg); final["B Party"]=_dlg.where(_in,_dld); final["Date"]=dt.dt.strftime("%d-%m-%y"); final["Time"]=dt.dt.strftime("%H:%M:%S")
            _cols = {str(c).strip().upper(): str(c).strip() for c in df.columns}
            _min_col = None; _sec_col = None
            for k,v in _cols.items():
                if "MIN" in k and "MINUTE" in k:
                    _min_col = v
                if k == "SEC" or "SECOND" in k:
                    _sec_col = v
            if _min_col is not None and _sec_col is not None:
                _m = pd.to_numeric(df[_min_col], errors="coerce").fillna(0)
                _s = pd.to_numeric(df[_sec_col], errors="coerce").fillna(0)
                final["Duration"] = (_m*60 + _s).astype(int)
            else:
                final["Duration"]=pd.to_numeric(df["DRTN"], errors="coerce").fillna(0).astype(int)
            imei_1=df["CLD_IMIE"].astype(str).str.strip() if "CLD_IMIE" in df.columns else ""; imei_2=df["CLG_IMEI"].astype(str).str.strip() if "CLG_IMEI" in df.columns else ""; merged_imei=[]
            for a,b in zip(imei_1, imei_2):
                if str(a).strip() != "" and str(a).lower() != "nan": merged_imei.append(str(a).strip())
                elif str(b).strip() != "" and str(b).lower() != "nan": merged_imei.append(str(b).strip())
                else: merged_imei.append("")
            final["IMEI"]=merged_imei; final["LAC"]=df["LAC_ID"]; final["Cell ID"]=df["CELL_ID"]; final["Network"]="ZONG"; final=add_extra_columns(final, dt)
            st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;font-size:15px;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)'>✅ Done! {len(uploaded_zong)} files, Total {len(final)} calls, {final['A Party'].nunique()} unique numbers</div>")
            download_section(final, "Zong_Cleaned.xlsx")

    # ==================== TAB 5 - ALL BTS ====================
    if selected_tab == 4 and st.session_state.mode == "BTS":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>All BTS</div>")
        st.info("Upload Ufone + Jazz + Telenor + Zong files together")
        c1,c2,c3,c4=st.columns(4)
        with c1: filter_date=st.date_input("Date - BTS", value=dt_date(2026,10,22))
        with c2: start_time=st.time_input("Start Time", value=pd.to_datetime("00:00").time())
        with c3: end_time=st.time_input("End Time", value=pd.to_datetime("23:59").time())
        with c4: use_filter=st.checkbox("Apply Date + Time Filter", value=False)
        uploaded_all=st.file_uploader("Upload All BTS files - txt / xlsx / csv", type=["txt","xlsx","xls","csv"], accept_multiple_files=True, key="all_bts")
        if uploaded_all:
            all_final=[]
            for uploaded in uploaded_all:
                fname=uploaded.name; lname=fname.lower()
                try:
                    if lname.endswith(".txt"):
                        try: uploaded.seek(0); df_raw=pd.read_csv(uploaded, sep="\t", encoding="utf-16", dtype=str)
                        except: uploaded.seek(0); df_raw=pd.read_csv(uploaded, sep="\t", encoding="utf-8", dtype=str)
                    elif lname.endswith(".csv"): uploaded.seek(0); df_raw=pd.read_csv(uploaded, dtype=str)
                    else: uploaded.seek(0); df_raw=pd.read_excel(uploaded, dtype=str)
                except Exception as e: st.warning(f"{fname} could not be opened: {e}"); continue
                df_raw.columns=[c.strip() for c in df_raw.columns]; net=detect_network(df_raw, fname)
                if net=="UFONE":
                    _tmp = parse_ufone_df(df_raw)
                    _tmp["A Party"] = _tmp["A Party"].astype(str).str.lstrip("0").str.replace(r"^92", "", regex=True)
                    all_final.append(_tmp)
                elif net=="JAZZ": all_final.append(parse_jazz_df(df_raw))
                elif net=="TELENOR": all_final.append(parse_telenor_df(df_raw))
                elif net=="ZONG":
                    _tmp = parse_zong_df(df_raw)
                    if "DLG_NO" in df_raw.columns:  # OLD Zong BTS - DIR_FLG ke mutabiq A/B swap (CDR wala parse_zong_df waisa hi)
                        _in = _tmp["Call Type"].astype(str).str.strip() == "In Call"
                        _a = _tmp["A Party"].copy(); _tmp["A Party"] = _tmp["B Party"].where(_in, _a); _tmp["B Party"] = _a.where(_in, _tmp["B Party"])
                    all_final.append(_tmp)
                else: st.warning(f"{fname} - Network not recognized, skipped")
            if all_final:
                merged=pd.concat(all_final, ignore_index=True); total_before=len(merged)
                if use_filter:
                    mask=(merged["_dt"].dt.date==filter_date)&(merged["_dt"].dt.time>=start_time)&(merged["_dt"].dt.time<=end_time); merged=merged[mask]; st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;font-size:15px;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)'>✅ Filter applied! Before: {total_before} | After filter: {len(merged)}</div>")
                else: st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:12px 16px;border-radius:12px;font-weight:800;font-size:15px;margin:10px 0;box-shadow:0 6px 14px rgba(31,78,120,.35)'>✅ Done! {len(uploaded_all)} files, Total {len(merged)} calls</div>")
                if len(merged)>0:
                    dt_all=merged["_dt"]; final=merged.drop(columns=["_dt"]); final=add_extra_columns(final, dt_all); st.dataframe(final.groupby("Network").agg(Total_Calls=("Call Type","count")).reset_index()); download_section(final, "All_BTS_Merged.xlsx")

    # =====================================================================
    # MERGED - NAYA CDR ANALYSER (Is wale Code ka Order)
    # Purane Code ka Single CDR Analyser (TAB 6-9) YAHAN SE CUT kar diya gaya hai
    # Kyun ke wo cheez is Naye Analyser me pehle se hai - Double nahi rakha
    # Logic: Purane Code ke parse_*_df() hi use ho rahe hain - Unko hath nahi lagaya
    # Sirf: Overview Pehle Page par + Table + Header Colour + Tab Colour + Border lagaya hai
    # Sheets Order: Overview | CDR Data | Summary | Location Summary | IMEI Summary | FCLC | FCLC Summary | Night Stay
    # =====================================================================
    # Call Type Colours - IC / OG / ISMS / OSMS / DATA (GPRS / Internet ka aik Naam = DATA) - har aik ka alag Colour
    # NOTE: Overview me colour NAHI - Overview plain, left aligned, chhota font, full naam. Type column me sirf text colour rehta hai.
    _TYPE_COLORS = {
        "IC": ("D9EAD3", "38761D"),
        "OG": ("D9EAF3", "1F4E78"),
        "ISMS": ("FCE5CD", "B45F06"),
        "OSMS": ("D9D2E9", "674EA7"),
        "DATA": ("D9D9D9", "434343"),
    }
    def _now_pkt(fmt="%Y-%m-%d %H:%M"):
        # Streamlit Cloud (gitapp) ka server UTC par hai - Generated time hamesha Pakistan (Asia/Karachi) me
        try:
            return pd.Timestamp.now(tz="Asia/Karachi").strftime(fmt)
        except Exception:
            return pd.Timestamp.now().strftime(fmt)

    def _light_tint(hex6, frac=0.85):
        # Tab colour ko white se mila kar halka tint - Table ki alternate rows ke liye
        try:
            h = str(hex6).strip().lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            r = int(r + (255 - r) * frac); g = int(g + (255 - g) * frac); b = int(b + (255 - b) * frac)
            return f"{r:02X}{g:02X}{b:02X}"
        except Exception:
            return "FFFFFF"

    # Overview ke liye full naam - IC -> In Call, OG -> Out Call, ISMS -> In SMS, OSMS -> Out SMS, DATA -> Data
    _TYPE_FULL = {"IC": "In Call", "OG": "Out Call", "ISMS": "In SMS", "OSMS": "Out SMS", "DATA": "Data"}
    def _map_type_label(v):
        s = str(v).strip().upper()
        if s in _TYPE_COLORS: return s
        sl = s.lower()
        if "in sms" in sl: return "ISMS"
        if "out sms" in sl: return "OSMS"
        if "in call" in sl: return "IC"
        if "out call" in sl: return "OG"
        if "gprs" in sl or "data" in sl or "internet" in sl: return "DATA"
        return ""

    def _style_overview_sheet(ws):
        # Overview - PLAIN, NO COLOUR, LEFT ALIGNED, CHHOTA FONT
        # Title 14 bold, Section title 11 bold, Table header 10 bold, Data 10
        # Sab left aligned, koi fill / colour nahi. Likha hua wahi, sirf IC/OG waghera ke full naam.
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        thin = Border(left=Side(style="thin", color="B0B0B0"), right=Side(style="thin", color="B0B0B0"), top=Side(style="thin", color="B0B0B0"), bottom=Side(style="thin", color="B0B0B0"))
        _left = Alignment(horizontal="left", vertical="center", wrap_text=True)
        _left_top = Alignment(horizontal="left", vertical="center", wrap_text=False)
        try: ws.merge_cells("A1:B1")
        except Exception: pass
        try: ws.merge_cells("A2:B2")
        except Exception: pass
        if ws.max_row >= 1:
            for _c in ws[1]:
                _c.fill = PatternFill("solid", fgColor="1F4E78"); _c.font = Font(bold=True, size=14, color="FFFFFF"); _c.alignment = _left_top
            ws.row_dimensions[1].height = 26
        if ws.max_row >= 2:
            for _c in ws[2]:
                _c.fill = PatternFill("solid", fgColor=_light_tint("1F4E78", 0.85)); _c.font = Font(bold=True, size=10, color="1F4E78"); _c.alignment = _left_top
            ws.row_dimensions[2].height = 18
        _ov_tint = _light_tint("1F4E78", 0.85)
        _alt = 0
        for _row in ws.iter_rows(min_row=3):
            _a = _row[0].value; _b = _row[1].value if len(_row) > 1 else None
            if _a is None or str(_a).strip() == "":
                _alt = 0
                continue
            if (_b is None or str(_b).strip() == "") and str(_a) in ("Summary","Call Type Summary","Most Contacted Numbers (B)","Most Visited Locations","Devices (IMEI)","CDRs by Network","Top IMEI (5)","Most Contacted Numbers (5)","Contents (click to open)"):
                # Section ki title row - dark colour + white text (Summary / Contents waghera)
                _alt = 0
                for _c in _row:
                    _c.fill = PatternFill("solid", fgColor="1F4E78"); _c.font = Font(bold=True, size=11, color="FFFFFF"); _c.alignment = _left; _c.border = thin
            elif str(_a) in ("Call Type","Number","Location","IMEI","Network") and str(_b).strip() == "Records":
                # Table ki header row - dark colour + white text
                for _c in _row:
                    _c.fill = PatternFill("solid", fgColor="1F4E78"); _c.font = Font(bold=True, size=10, color="FFFFFF"); _c.alignment = _left; _c.border = thin
            elif str(_a) in _TYPE_COLORS and str(_b).strip() != "":
                _alt += 1
                _bf = PatternFill("solid", fgColor=_ov_tint) if (_alt % 2 == 0) else PatternFill("solid", fgColor="FFFFFF")
                for _c in _row:
                    _c.fill = _bf; _c.font = Font(size=10); _c.alignment = _left; _c.border = thin
            else:
                _alt += 1
                _bf = PatternFill("solid", fgColor=_ov_tint) if (_alt % 2 == 0) else PatternFill("solid", fgColor="FFFFFF")
                _row[0].font = Font(bold=True, size=10); _row[0].alignment = _left
                if len(_row) > 1:
                    _row[1].font = Font(size=10); _row[1].alignment = _left
                for _c in _row: _c.fill = _bf; _c.border = thin
        # Overview me koi Excel Table NAHI - har section alag portion hai (apni borders + colour ke sath, sample jaisa).
        # Table object lagane se Contents ki description wali column dab jati thi aur poori line nahi aati thi.
        ws.column_dimensions["A"].width = 46
        ws.column_dimensions["B"].width = 55
        ws.freeze_panes = "A3"

    def _colour_type_column(ws, col_name, start_row=2):
        # CDR Data / Master File / Cleaned - Type wali Column ke Cells ko Call Type Colour me rang do (Values waisi hi)
        # Sirf TEXT ko colour, fill Table jaisa hi rehta hai
        from openpyxl.styles import Font, PatternFill, Alignment
        _col = None
        for _c in ws[1]:
            if _c.value is not None and str(_c.value).strip() == col_name:
                _col = _c.column; break
        if _col is None: return
        for _r in range(start_row, ws.max_row + 1):
            _cell = ws.cell(row=_r, column=_col)
            _tv = _map_type_label(_cell.value)
            if _tv in _TYPE_COLORS:
                _fill, _font = _TYPE_COLORS[_tv]
                _cell.font = Font(color=_font, bold=False, size=10)
                _cell.alignment = Alignment(horizontal="center", vertical="center")

    def _style_merged_excel(writer, tab_colors):
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.worksheet.table import Table, TableStyleInfo, TableColumn
        from openpyxl.utils import get_column_letter
        thin = Border(left=Side(style="thin", color="B0B0B0"), right=Side(style="thin", color="B0B0B0"), top=Side(style="thin", color="B0B0B0"), bottom=Side(style="thin", color="B0B0B0"))
        for ws in writer.sheets.values():
            ws.sheet_properties.tabColor = tab_colors.get(ws.title, "1F4E78")
            ws.sheet_properties.pageSetUpPr.fitToPage = True
            if ws.title == "Number Detail":
                continue
            _sc = str(tab_colors.get(ws.title, "1F4E78"))
            for cell in ws[1]:
                if cell.value is not None:
                    cell.fill = PatternFill("solid", fgColor=_sc)
                    cell.font = Font(color="FFFFFF", bold=True, size=12)
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                    cell.border = thin
            if ws.title == "Overview":
                _style_overview_sheet(ws)
                continue
            _f10 = Font(size=10)
            for _row in ws.iter_rows(min_row=2):
                for _cell in _row:
                    _cell.font = _f10

            # Border TEZ: bari sheet (20000+ rows) par har cell par border lagana minute khata hai - TableStyleMedium15 ki border hi kaafi hai
            if ws.max_row <= 20000:
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.border.top.style is None:
                            cell.border = thin
            for col in ws.columns:
                letter = col[0].column_letter
                hdr = str(ws.cell(row=1, column=col[0].column).value or "")
                mx = len(hdr)
                for c in list(col)[1:201]:
                    if c.value is not None:
                        mx = max(mx, len(str(c.value)))
                if "Location" in hdr:
                    w = min(max(26, mx+2), 46)
                else:
                    w = min(max(11, mx+2), 28)
                ws.column_dimensions[letter].width = w
            # Call Type Colour - CDR Data (Type) / Master File (Call Type) - Values waisi hi, sirf Colour
            if ws.title == "CDR Data":
                _colour_type_column(ws, "Type", start_row=2)
            elif ws.title == "Master File":
                _colour_type_column(ws, "Call Type", start_row=2)
            if ws.title == "FCLC":
                _colour_type_column(ws, "Type", start_row=2)
            if ws.title == "FCLC":
                _hdr = {}
                for _ci in range(1, ws.max_column + 1):
                    _hv = ws.cell(row=1, column=_ci).value
                    if _hv is not None: _hdr[str(_hv).strip()] = _ci
                _bcol = _hdr.get("B"); _loccol = _hdr.get("Location")
                for _r in range(2, ws.max_row + 1):
                    if _bcol is not None:
                        ws.cell(row=_r, column=_bcol).alignment = Alignment(horizontal="center", vertical="center")
                    if _loccol is not None:
                        ws.cell(row=_r, column=_loccol).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            # Table ki body ka colour - usi sheet ke Tab colour jaisa (white / halka tint alternate)
            _tint = _light_tint(_sc, 0.85)
            # Tint TEZ: bari sheet (20000+ rows) par har cell par fill lagana minute khata hai - TableStyleMedium15 ki banding hi kaafi hai
            if ws.max_row <= 20000:
                for _r in range(2, ws.max_row + 1):
                    _bf = PatternFill("solid", fgColor=_tint) if ((_r - 2) % 2 == 1) else PatternFill("solid", fgColor="FFFFFF")
                    for _c in range(1, ws.max_column + 1):
                        ws.cell(row=_r, column=_c).fill = _bf
            try:
                max_row, max_col = ws.max_row, ws.max_column
                if max_row > 1 and max_col > 0:
                    ref = f"A1:{get_column_letter(max_col)}{max_row}"
                    safe = "".join(ch if ch.isalnum() else "_" for ch in ws.title)
                    tab = Table(displayName=f"Table_{safe}", ref=ref)
                    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium15", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)
                    cols = []
                    seen = {}
                    for idx, cell in enumerate(ws[1], start=1):
                        # Excel ka Rule: TableColumn ka Naam Header Cell se EXACT match hona chahiye
                        # Space ko _ karne se Excel "Table part failed" Repair dikhata hai - is liye sanitise NAHI
                        h = str(cell.value).strip() if cell.value is not None else f"Column{idx}"
                        if h == "": h = f"Column{idx}"
                        if h in seen:
                            seen[h]+=1; h=f"{h}_{seen[h]}"
                        else: seen[h]=1
                        cols.append(TableColumn(id=idx, name=h))
                    tab.tableColumns = cols
                    if tab.autoFilter is not None:
                        tab.autoFilter.ref = tab.ref
                    ws.add_table(tab)
            except Exception:
                pass
            ws.freeze_panes = "A2"



    def _cut_bparty_13(x):
        # B Party - 13 se lambi value ko pehle 13 characters par kaat do (20-char hex / lambe number)
        # Normal number (12 digits tak) aur chhota naam (Ufone / Jazz / WhatsApp jaisa) waisa hi rehta hai
        if x is None:
            return x
        s = str(x).strip()
        if s.lower() in ["", "nan", "none"]:
            return x
        return s[:13] if len(s) > 13 else s

    def _map_link_excel(lat, lng):
        _la = str(lat).strip(); _lo = str(lng).strip()
        if _la.lower() in ("", "nan", "none") or _lo.lower() in ("", "nan", "none"):
            return ""
        return f'=HYPERLINK("https://www.google.com/maps/search/?api=1&query={_la},{_lo}","Open Map")'

    def _build_new_cdr_excel(final_df, a_party, network, period_text):
        out = final_df.copy()
        cdr = pd.DataFrame()
        cdr["A"] = out["A Party"].astype(str)
        cdr["B"] = out["B Party"].astype(str)
        # B Party - 13 se lambi value kaat do (tamam networks)
        cdr["B"] = cdr["B"].apply(_cut_bparty_13)
        def _map_type(v):
            s=str(v).strip().lower()
            if "in sms" in s: return "ISMS"
            if "out sms" in s: return "OSMS"
            if "in call" in s: return "IC"
            if "out call" in s: return "OG"
            if "gprs" in s or "data" in s: return "DATA"
            return str(v).strip()
        cdr["Type"] = out["Call Type"].apply(_map_type)
        cdr["Date"] = out["Date"].astype(str)
        cdr["Time"] = out["Time"].astype(str)
        cdr["Duration Sec"] = pd.to_numeric(out["Duration"], errors="coerce").fillna(0).astype(int)
        cdr["IMEI"] = out["IMEI"].astype(str)
        cdr["LAC"] = out["LAC"].astype(str)
        cdr["CID"] = out["Cell ID"].astype(str)
        # Location: Parser se asal Location aayi ho (Zong SITE_ADDRESS) to wahi, warna purana LAC/CID wala
        if "Location" in out.columns and str(out["Location"].astype(str).str.strip().replace({"nan":""}).str.cat()).strip() != "":
            cdr["Location"] = out["Location"].astype(str).replace({"nan":""}).fillna("")
        else:
            cdr["Location"] = "LAC " + cdr["LAC"] + " / CID " + cdr["CID"]
        cdr["Lat"] = out["Lat"].astype(str).replace({"nan":""}).fillna("") if "Lat" in out.columns else ""
        cdr["Lng"] = out["Lng"].astype(str).replace({"nan":""}).fillna("") if "Lng" in out.columns else ""
        # Type - pehla column (tamam networks me aik jaisa, BTS jaisa) - baqi columns waisi hi
        cdr = cdr[["Type", "A", "B", "Date", "Time", "Duration Sec", "IMEI", "LAC", "CID", "Location", "Lat", "Lng"]]
        # Date ko String NAHI, asal tareekh banao - warna "01-08-26" < "31-07-26" (String min/max galat -> Period/FCLC ulta)
        cdr["_dt2"] = pd.to_datetime(out["_dt"], errors="coerce") if "_dt" in out.columns else pd.to_datetime(cdr["Date"], errors="coerce", dayfirst=True)
        cdr["_dt2"] = cdr["_dt2"].fillna(pd.to_datetime(cdr["Date"], format="%Y-%m-%d", errors="coerce"))
        cdr["_dt2"] = cdr["_dt2"].fillna(pd.to_datetime(cdr["Date"], format="%d-%m-%y", errors="coerce"))
        # CDR Data - Date DESCENDING (taaza record pehle) - tamam networks
        cdr = cdr.sort_values("_dt2", ascending=False, na_position="last").reset_index(drop=True)
        def _fd(_s):
            return _s.strftime("%d-%m-%y") if pd.notna(_s) else ""
        total = len(cdr); days = cdr["Date"].nunique() if total else 0
        distinct_b = cdr["B"].nunique() if total else 0
        distinct_loc = cdr["Location"].nunique() if total else 0
        distinct_imei = cdr["IMEI"].nunique() if total else 0
        # Summary - vectorized (pehle har B par loop tha, ab aik saath - result waisa hi)
        _ct = cdr.groupby(["B","Type"]).size().unstack(fill_value=0)
        for _t in ["IC","ISMS","OG","OSMS"]:
            if _t not in _ct.columns: _ct[_t]=0
        _dur = cdr.groupby(["B","Type"])["Duration Sec"].sum().unstack(fill_value=0)
        for _t in ["IC","OG"]:
            if _t not in _dur.columns: _dur[_t]=0
        _agg = cdr.groupby("B").agg(Total=("Type","size"), TotMin=("Duration Sec", lambda s: int(s.sum()//60)), First=("_dt2","min"), Last=("_dt2","max"), Days=("Date","nunique"), Locs=("Location","nunique"))
        summary_df = pd.DataFrame({"A":a_party,"B":_ct.index,"IC":_ct["IC"].values,"ISMS":_ct["ISMS"].values,"OG":_ct["OG"].values,"OSMS":_ct["OSMS"].values,"Total":_agg["Total"].values,"IC Minutes":(_dur["IC"]//60).astype(int).values,"OG Minutes":(_dur["OG"]//60).astype(int).values,"Total Minutes":_agg["TotMin"].values,"First Call":[_fd(x) for x in _agg["First"]],"Last Call":[_fd(x) for x in _agg["Last"]],"Total Days":_agg["Days"].values,"Total Locations":_agg["Locs"].values})
        if not summary_df.empty: summary_df=summary_df.sort_values(["Total Days","Total"],ascending=False)
        # Location Summary - vectorized (result waisa hi)
        _ct2 = cdr.groupby(["Location","Type"]).size().unstack(fill_value=0)
        for _t in ["IC","ISMS","OG","OSMS"]:
            if _t not in _ct2.columns: _ct2[_t]=0
        _agg2 = cdr.groupby("Location").agg(Total=("Type","size"), First=("_dt2","min"), Last=("_dt2","max"), Days=("Date","nunique"))
        _lat_c = cdr["Lat"].astype(str).str.strip(); _lat_c = _lat_c.where((_lat_c != "") & (_lat_c.str.lower() != "nan"))
        _lng_c = cdr["Lng"].astype(str).str.strip(); _lng_c = _lng_c.where((_lng_c != "") & (_lng_c.str.lower() != "nan"))
        _fl = _lat_c.groupby(cdr["Location"]).first(); _fg = _lng_c.groupby(cdr["Location"]).first()
        loc_df = pd.DataFrame({"Location":_ct2.index,"IC":_ct2["IC"].values,"ISMS":_ct2["ISMS"].values,"OG":_ct2["OG"].values,"OSMS":_ct2["OSMS"].values,"Total":_agg2["Total"].values,"First Call":[_fd(x) for x in _agg2["First"]],"Last Call":[_fd(x) for x in _agg2["Last"]],"Visits":_agg2["Total"].values,"Days":_agg2["Days"].values,"LAT":_fl.reindex(_ct2.index).fillna("").values,"LNG":_fg.reindex(_ct2.index).fillna("").values})
        if not loc_df.empty: loc_df=loc_df.sort_values("Total",ascending=False)
        # IMEI Summary - vectorized (result waisa hi)
        _ct3 = cdr.groupby(["IMEI","Type"]).size().unstack(fill_value=0)
        for _t in ["OG","ISMS","IC","OSMS"]:
            if _t not in _ct3.columns: _ct3[_t]=0
        _agg3 = cdr.groupby("IMEI").agg(Total=("Type","size"), TotDur=("Duration Sec","sum"), First=("_dt2","min"), Last=("_dt2","max"), Days=("Date","nunique"))
        imei_df = pd.DataFrame({"IMEI":_ct3.index,"OG":_ct3["OG"].values,"ISMS":_ct3["ISMS"].values,"IC":_ct3["IC"].values,"OSMS":_ct3["OSMS"].values,"Total":_agg3["Total"].values,"Total Duration Sec":_agg3["TotDur"].astype(int).values,"First Use":[_fd(x) for x in _agg3["First"]],"Last Use":[_fd(x) for x in _agg3["Last"]],"Days Used":_agg3["Days"].values})
        if not imei_df.empty:
            imei_df=imei_df.sort_values("Days Used",ascending=False)
            imei_df.loc[len(imei_df)]=["TOTAL",imei_df["OG"].sum(),imei_df["ISMS"].sum(),imei_df["IC"].sum(),imei_df["OSMS"].sum(),imei_df["Total"].sum(),imei_df["Total Duration Sec"].sum(),None,None,None]
        fclc_rows=[]; fclc_summ=[]; night=[]
        for d,g in cdr.sort_values("_dt2").groupby("Date", sort=False):
            g2=g.sort_values("Time"); first=g2.iloc[0]; last=g2.iloc[-1]
            fclc_rows.append([first["A"],first["B"],first["IMEI"],first["Type"],first["Date"],first["Time"],first["Duration Sec"],first["LAC"],first["CID"],first["Location"],first["Lat"],first["Lng"], "First Call"])
            fclc_rows.append([last["A"],last["B"],last["IMEI"],last["Type"],last["Date"],last["Time"],last["Duration Sec"],last["LAC"],last["CID"],last["Location"],last["Lat"],last["Lng"], "Last Call"])
            # Night Stay - LAC/CID NAHI, Lat/Lng - aakhri call ki jagah (Lat/Lng) + pehli call ka time/jagah
            night.append([d, last["Time"], last["Location"], last["Lat"], last["Lng"], first["Time"], first["Location"], "Night Stay"])
            fclc_summ.append([d, first["Time"], first["Location"], last["Time"], last["Location"], len(g), (g["Type"]=="IC").sum(), (g["Type"]=="OG").sum(), (g["Type"]=="ISMS").sum(), (g["Type"]=="OSMS").sum(), round(g["Duration Sec"].sum()/60,1)])
        fclc_df=pd.DataFrame(fclc_rows,columns=["A","B","IMEI","Type","Date","Time","Duration Sec","LAC","CID","Location","Lat","Lng","First Last"])
        fclc_summ_df=pd.DataFrame(fclc_summ,columns=["Date","First Call","First Call Location","Last Call","Last Call Location","Records","IC","OG","ISMS","OSMS","Talk Min"])
        # FCLC Location Summary - PIC WALI - har Location kitne din Day START / END hui
        _fl=[]
        _all_locs = sorted([_x for _x in set(fclc_summ_df["First Call Location"].dropna().astype(str).tolist()) | set(fclc_summ_df["Last Call Location"].dropna().astype(str).tolist()) if _x.strip() not in ("", "nan", "None")]) if len(fclc_summ_df) else []
        for _loc in _all_locs:
            _first_days = int((fclc_summ_df["First Call Location"].astype(str) == _loc).sum())
            _last_days = int((fclc_summ_df["Last Call Location"].astype(str) == _loc).sum())
            _either = fclc_summ_df[(fclc_summ_df["First Call Location"].astype(str) == _loc) | (fclc_summ_df["Last Call Location"].astype(str) == _loc)]
            _fl.append([_loc, _first_days, _last_days, int(_either["Date"].nunique()) if len(_either) else 0])
        fclc_loc_df=pd.DataFrame(_fl,columns=["Location","As First Call (days)","As Last Call (days)","Total Days"])
        if not fclc_loc_df.empty: fclc_loc_df=fclc_loc_df.sort_values("Total Days",ascending=False)
        night_df=pd.DataFrame(night,columns=["Date","Last Call Time","Night Stay Location","Lat","Lng","First Call Time","First Call Location","Type"])
        # Overview - PLAIN, NO COLOUR, LEFT ALIGNED, CHHOTA FONT, FULL NAAM, Contents ke sath
        _gen_now = _now_pkt("%d-%m-%y %H:%M")
        _ov_rows=[]
        _ov_rows.append([f"CDR Analysis - {a_party}",""])
        _ov_rows.append([f"Period: {period_text}  |  Generated: {_gen_now}  |  Network: {network}",""])
        _ov_rows.append(["",""])
        _ov_rows.append(["Summary",""])
        _ov_rows.append(["Total Records",total]); _ov_rows.append(["Days with Activity",days]); _ov_rows.append(["Distinct B Numbers",distinct_b])
        _ov_rows.append(["Distinct Locations",distinct_loc]); _ov_rows.append(["Distinct IMEIs",distinct_imei])
        _ov_rows.append(["Total Talk Time (min)",int(cdr[cdr["Type"].isin(["IC","OG"])]["Duration Sec"].sum()//60) if total else 0]); _ov_rows.append(["",""])
        _ov_rows.append(["Call Type Summary",""]); _ov_rows.append(["Call Type","Records"])
        for _t in ["IC","OG","ISMS","OSMS","DATA"]: _ov_rows.append([_TYPE_FULL[_t],int((cdr["Type"]==_t).sum())])
        _ov_rows.append(["",""]); _ov_rows.append(["Most Contacted Numbers (B)",""]); _ov_rows.append(["Number","Records"])
        for _num,_cnt in cdr["B"].value_counts().head(5).items(): _ov_rows.append([_num,int(_cnt)])
        _ov_rows.append(["",""]); _ov_rows.append(["Most Visited Locations",""]); _ov_rows.append(["Location","Records"])
        for _loc,_cnt in cdr["Location"].value_counts().head(5).items(): _ov_rows.append([_loc,int(_cnt)])
        _ov_rows.append(["",""]); _ov_rows.append(["Devices (IMEI)",""]); _ov_rows.append(["IMEI","Records"])
        for _im,_cnt in cdr["IMEI"].value_counts().head(5).items(): _ov_rows.append([_im,int(_cnt)])
        _ov_rows.append(["",""]); _ov_rows.append(["Contents (click to open)",""])
        _ov_rows.append(["CDR Data","Every record with distance and direction, filter-ready"])
        _ov_rows.append(["Summary","A-B wise total calls, talk time, first/last call"])
        _ov_rows.append(["Location Summary","Location wise total calls and visits"])
        _ov_rows.append(["IMEI Summary","IMEI wise usage, first/last use"])
        _ov_rows.append(["FCLC","Daily first call and last call"])
        _ov_rows.append(["FCLC Summary","Daily first/last call summary"])
        _ov_rows.append(["FCLC Location Summary","Location as first/last call days"])
        _ov_rows.append(["Night Stay","Night stay location with Lat/Lng"])
        _ov_rows.append(["Number Detail","Summary numbers ka Name / CNIC / Address"])
        ov=pd.DataFrame(_ov_rows, columns=["Item","Value"])
        tab_colors={"Overview":"1F4E78","CDR Data":"2E75B6","Summary":"548235","Location Summary":"BF8F00","IMEI Summary":"7030A0","FCLC":"C00000","FCLC Summary":"00B0F0","FCLC Location Summary":"FF6600","Night Stay":"FF6600","Number Detail":"1F4E78"}
        cdr = cdr.drop(columns=["_dt2"], errors="ignore")
        # ---------- Number Detail - LAST SHEET - sirf Single CDR - Summary ke tamam B numbers ----------
        # Filter: 10-digit mobile (3...), PTCL number; SKIP: international, hex (letters), 7 se kam digits
        # Query seedhi IN wali hai taake SQL index use karay - REPLACE wali slow thi
        _nd_rows = []; _nd_total = 0; _nd_found = 0
        try:
            import re as _re
            _b_all = summary_df["B"].dropna().astype(str).tolist() if "B" in summary_df.columns else []
            _seen_b = list(dict.fromkeys([_b.strip() for _b in _b_all if _b.strip()]))
            _elig = {}
            for _b in _seen_b:
                if _re.search(r"[a-zA-Z]", _b):
                    continue
                _dig = _re.sub(r"\D", "", _b)
                if len(_dig) < 7:
                    continue
                if len(_dig) == 10 and _dig.startswith("3"):
                    _elig[_b] = [_dig, "0" + _dig, "92" + _dig, _dig + ".0"]
                elif len(_dig) == 11 and _dig.startswith("0") and _dig[1] == "3":
                    _base = _dig[1:]
                    _elig[_b] = [_base, _dig, "92" + _base, _base + ".0", _dig + ".0"]
                elif len(_dig) == 12 and _dig.startswith("92") and _dig[2] == "3":
                    _base = _dig[2:]
                    _elig[_b] = [_base, "0" + _base, _dig, _base + ".0", _dig + ".0"]
                elif len(_dig) in (10, 11) and _dig.startswith("0"):
                    _elig[_b] = [_dig, _dig[1:], "92" + _dig[1:], _dig + ".0"]
                else:
                    continue
            _nd_total = len(_elig)
            _found_nums = set()
            if _elig:
                import pyodbc as _odbc
                _conn = None
                for _drv in ("{ODBC Driver 17 for SQL Server}", "{ODBC Driver 18 for SQL Server}", "{SQL Server}"):
                    try:
                        _conn = _odbc.connect(f"DRIVER={_drv};SERVER=localhost;DATABASE=CDRDB;Trusted_Connection=yes;")
                        break
                    except Exception:
                        continue
                if _conn is not None:
                    _conn.timeout = 30
                    _cur = _conn.cursor()
                    _all_forms = []
                    _form_to_disp = {}
                    for _b0, _fs in _elig.items():
                        _all_forms.extend(_fs)
                        for _f0 in _fs:
                            _form_to_disp[_f0] = _b0
                            _form_to_disp[_re.sub(r"\D", "", _f0)] = _b0
                    _all_forms = list(dict.fromkeys(_all_forms))
                    _ph = ",".join("?" for _ in _all_forms)
                    for _tbl in ["Jazz_All", "Ufone_All", "Warid_All", "Zong_All", "Telenor_All", "Verified_Prepaid", "Verified_Postpaid"]:
                        try:
                            _cols = [r[0] for r in _cur.execute(f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{_tbl}'").fetchall()]
                            _cl = {str(c).strip().lower().replace(" ", "").replace("_", ""): c for c in _cols}
                            def _pick2(_m, _names):
                                for _n in _names:
                                    if _n in _m:
                                        return _m[_n]
                                return None
                            _mc = _pick2(_cl, ("mobile", "mobileno", "mobilenumber", "phone", "phoneno"))
                            if not _mc:
                                continue
                            _nc = _pick2(_cl, ("name", "fullname", "personname", "subscribername"))
                            _cc = _pick2(_cl, ("cnic", "cnicno", "cnicnumber", "cnicnum", "idcard", "idcardno"))
                            _ac = _pick2(_cl, ("address", "addr", "homeaddress", "permanentaddress"))
                            _sel = [f"[{_mc}]"]; _sel_names = ["Mobile"]
                            if _nc: _sel.append(f"[{_nc}]"); _sel_names.append("Name")
                            if _cc: _sel.append(f"[{_cc}]"); _sel_names.append("CNIC")
                            if _ac: _sel.append(f"[{_ac}]"); _sel_names.append("Address")
                            _cur.execute(f"SELECT {', '.join(_sel)} FROM dbo.[{_tbl}] WHERE [{_mc}] IN ({_ph})", _all_forms)
                            for _r in _cur.fetchall():
                                _d = dict(zip(_sel_names, _r))
                                _mob_v = str(_d.get("Mobile", "")).strip() if _d.get("Mobile") is not None else ""
                                _disp = _form_to_disp.get(_mob_v) or _form_to_disp.get(_re.sub(r"\D", "", _mob_v)) or ""
                                if not _disp:
                                    continue
                                _found_nums.add(_disp)
                                _nd_rows.append([_disp,
                                                str(_d.get("Name", "")).strip() if _d.get("Name") is not None else "",
                                                str(_d.get("CNIC", "")).strip() if _d.get("CNIC") is not None else "",
                                                str(_d.get("Address", "")).strip() if _d.get("Address") is not None else "", "", ""])
                        except Exception:
                            continue
                    try:
                        _cur.execute(f"SELECT [MOBILE_NO], [MDN], [CUSTOMER_NAME], [CNIC_NTN], [ADDRESS1] FROM dbo.[PTCL_All] WHERE [MOBILE_NO] IN ({_ph}) OR [MDN] IN ({_ph})", _all_forms + _all_forms)
                        for _r in _cur.fetchall():
                            _disp = ""
                            for _cand in (_r[0], _r[1]):
                                if _cand is None:
                                    continue
                                _disp = _form_to_disp.get(str(_cand).strip()) or ""
                                if _disp:
                                    break
                            if not _disp:
                                continue
                            _found_nums.add(_disp)
                            _nd_rows.append([_disp, str(_r[2]).strip() if _r[2] is not None else "", str(_r[3]).strip() if _r[3] is not None else "", str(_r[4]).strip() if _r[4] is not None else "", "", ""])
                    except Exception:
                        pass
                    try:
                        _cnics_nd = list(dict.fromkeys([_re.sub(r"\D", "", str(_r[2])) for _r in _nd_rows if len(_re.sub(r"\D", "", str(_r[2]))) == 13]))
                        if _cnics_nd:
                            _ph_c = ",".join("?" for _ in _cnics_nd)
                            _cur.execute(f"SELECT [CNIC], [Lat], [Long] FROM dbo.[Location_All] WHERE [CNIC] IN ({_ph_c})", _cnics_nd)
                            _latlong = {}
                            for _lr in _cur.fetchall():
                                _k = _re.sub(r"\D", "", str(_lr[0]))
                                if _k not in _latlong and _lr[1] is not None and _lr[2] is not None:
                                    _latlong[_k] = (str(_lr[1]).strip(), str(_lr[2]).strip())
                            for _r in _nd_rows:
                                _ll = _latlong.get(_re.sub(r"\D", "", str(_r[2])))
                                if _ll:
                                    _r[4], _r[5] = _ll
                    except Exception:
                        pass
                    _conn.close()
            _nd_found = len(_found_nums)
            _nd_rows = [list(x) for x in dict.fromkeys(tuple(r) for r in _nd_rows)]
            _nd_rows = [_r for _r in _nd_rows if any(str(_x).strip() for _x in _r[1:])]
            _detailed_nums = {_r[0] for _r in _nd_rows}
            for _b in _elig:
                if _b not in _detailed_nums:
                    _nd_rows.append([_b, "", "", "", "", ""])
        except Exception:
            _nd_rows = []; _nd_total = 0; _nd_found = 0
        _nd_df = pd.DataFrame(_nd_rows, columns=["Number", "Name", "CNIC", "Address", "Lat", "Long"])
        buf=io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            ov.to_excel(w, sheet_name="Overview", index=False, header=False)
            _cdr_x = cdr.copy(); _cdr_x["Map"] = [_map_link_excel(a, b) for a, b in zip(_cdr_x["Lat"], _cdr_x["Lng"])]
            _cdr_x.to_excel(w, sheet_name="CDR Data", index=False)
            summary_df.to_excel(w, sheet_name="Summary", index=False)
            _loc_x = loc_df.copy(); _loc_x["Map"] = [_map_link_excel(a, b) for a, b in zip(_loc_x["LAT"], _loc_x["LNG"])]
            _loc_x.to_excel(w, sheet_name="Location Summary", index=False)
            imei_df.to_excel(w, sheet_name="IMEI Summary", index=False)
            _fclc_x = fclc_df.copy(); _fclc_x.insert(_fclc_x.columns.get_loc("Lng") + 1, "Map", [_map_link_excel(a, b) for a, b in zip(_fclc_x["Lat"], _fclc_x["Lng"])])
            _fclc_x.to_excel(w, sheet_name="FCLC", index=False)
            fclc_summ_df.to_excel(w, sheet_name="FCLC Summary", index=False)
            fclc_loc_df.to_excel(w, sheet_name="FCLC Location Summary", index=False)
            _night_x = night_df.copy(); _night_x.insert(_night_x.columns.get_loc("Lng") + 1, "Map", [_map_link_excel(a, b) for a, b in zip(_night_x["Lat"], _night_x["Lng"])])
            _night_x.to_excel(w, sheet_name="Night Stay", index=False)
            _nd_df.to_excel(w, sheet_name="Number Detail", index=False)
            _ws_nd = w.sheets["Number Detail"]
            _ws_nd.insert_rows(1, 1)
            from openpyxl.styles import PatternFill as _PF3, Font as _FT3, Alignment as _AL3
            _ws_nd.merge_cells(start_row=1, start_column=1, end_row=1, end_column=6)
            _c_stats = _ws_nd.cell(row=1, column=1)
            _c_stats.value = f"Total Numbers: {_nd_total}    Found: {_nd_found}    Not Found: {_nd_total - _nd_found}"
            _c_stats.font = _FT3(color="1F4E78", bold=True, size=14)
            _c_stats.alignment = _AL3(horizontal="left", vertical="center")
            _ws_nd.row_dimensions[1].height = 26
            for _ci in range(1, 7):
                _hc = _ws_nd.cell(row=2, column=_ci)
                _hc.fill = _PF3("solid", fgColor="1F4E78")
                _hc.font = _FT3(color="FFFFFF", bold=True, size=14)
                _hc.alignment = _AL3(horizontal="center", vertical="center")
            _ws_nd.row_dimensions[2].height = 28
            for _letter, _wid in (("A", 18), ("B", 30), ("C", 20), ("D", 55), ("E", 16), ("F", 16)):
                _ws_nd.column_dimensions[_letter].width = _wid
            _ws_nd.freeze_panes = "A5"
            _ws_nd.auto_filter.ref = f"A4:F{max(_ws_nd.max_row + 2, 4)}"
            _style_merged_excel(w, tab_colors)
            # Contents ke links - click karne par us sheet par jayega
            _ws_ov = w.sheets["Overview"]
            _in_contents = False
            for _r in range(1, _ws_ov.max_row + 1):
                _v = _ws_ov.cell(row=_r, column=1).value
                if _v == "Contents (click to open)":
                    _in_contents = True; continue
                if _in_contents and _v in ("CDR Data","Summary","Location Summary","IMEI Summary","FCLC","FCLC Summary","FCLC Location Summary","Night Stay"):
                    _c = _ws_ov.cell(row=_r, column=1)
                    _c.hyperlink = f"#'{_v}'!A1"
                    _c.font = Font(underline="single", size=10)
            # Har Sheet ke upar Title + Info line - PIC jaisi
            from openpyxl.styles import PatternFill as _PF2, Font as _FT2, Alignment as _AL2
            _gen = _now_pkt("%Y-%m-%d %H:%M")
            _counts = {"Overview": len(ov), "CDR Data": total, "Summary": len(summary_df), "Location Summary": len(loc_df), "IMEI Summary": len(imei_df), "FCLC": len(fclc_df), "FCLC Summary": len(fclc_summ_df), "FCLC Location Summary": len(fclc_loc_df), "Night Stay": len(night_df), "Number Detail": len(_nd_df)}
            _full_titles = {"CDR Data": "CDR Data \u2013 Every Record", "Summary": "Contact Summary (B Parties)", "Location Summary": "Location Summary", "IMEI Summary": "IMEI (Device) Summary", "FCLC": "FCLC \u2013 First & Last Call of Each Day", "FCLC Summary": "FCLC Summary \u2013 Day by Day", "FCLC Location Summary": "FCLC Location Summary", "Night Stay": "Night Stay \u2013 03:00 AM to 06:00 AM", "Number Detail": "Number Detail \u2013 Name / CNIC / Address"}
            for _ws in w.sheets.values():
                if _ws.title == "Overview":
                    _ws.freeze_panes = "A3"
                    continue
                _mc = _ws.max_column; _mr = _ws.max_row
                _ws.insert_rows(1, 2)
                _ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=_mc)
                _c1 = _ws.cell(row=1, column=1); _c1.value = _full_titles.get(_ws.title, _ws.title)
                _hc1 = str(tab_colors.get(_ws.title, "1F4E78"))
                _c1.fill = _PF2("solid", fgColor=_hc1); _c1.font = _FT2(color="FFFFFF", bold=True, size=16); _c1.alignment = _AL2(horizontal="left", vertical="center")
                _ws.row_dimensions[1].height = 30
                _ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=_mc)
                _c2 = _ws.cell(row=2, column=1)
                _cnt = _counts.get(_ws.title, 0)
                _c2.value = f"A Number: {a_party}  |  Period: {period_text}  |  Generated: {_gen}  |  Total: {_cnt} records"
                _c2.fill = _PF2("solid", fgColor=_light_tint(_hc1, 0.85)); _c2.font = _FT2(color=_hc1, bold=True, size=11); _c2.alignment = _AL2(horizontal="left", vertical="center")
                _ws.row_dimensions[2].height = 20
                for _tab in list(_ws.tables.values()):
                    try:
                        _old_ref = _tab.ref
                        _last_col = _old_ref.split(":")[1] if ":" in _old_ref else _old_ref
                        _last_col = "".join([ch for ch in _last_col if ch.isalpha()])
                        _tab.ref = f"A3:{_last_col}{_mr+2}"
                        if _tab.autoFilter is not None:
                            _tab.autoFilter.ref = _tab.ref
                    except Exception:
                        pass
                _ws.freeze_panes = "A5" if _ws.title == "Number Detail" else "A4"
                if _ws.title == "Number Detail":
                    from openpyxl.worksheet.table import Table as _Tbl3, TableStyleInfo as _TSI3
                    _tab_nd = _Tbl3(displayName="Table_NumberDetail", ref=f"A4:F{_mr+2}")
                    _tab_nd.tableStyleInfo = _TSI3(name="TableStyleMedium15", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)
                    _ws.add_table(_tab_nd)
        return buf.getvalue(), {"Overview":ov,"CDR Data":cdr,"Summary":summary_df,"Location Summary":loc_df,"IMEI Summary":imei_df,"FCLC":fclc_df,"FCLC Summary":fclc_summ_df,"FCLC Location Summary":fclc_loc_df,"Night Stay":night_df,"Number Detail":_nd_df}

    def _rx(_data, **_kw):
        # pandas 2.2+ me calamine default hai - jo engine installed ho wahi use ho
        # .xls ke liye xlrd LAZMI hai (openpyxl .xls nahi kholta), .xlsx ke liye openpyxl/calamine
        _last_err = None
        for _eng in ("openpyxl", "calamine", "xlrd"):
            try:
                return pd.read_excel(_data, engine=_eng, **_kw)
            except Exception as _e:
                _last_err = _e
                try:
                    _data.seek(0)
                except Exception:
                    pass
        raise RuntimeError(f"Excel file nahi khuli - CMD me ye likhein: pip install openpyxl xlrd python-calamine (asal error: {_last_err})")

    # ---------- WEB VIEW: jahan LAT/LNG hon, uske baad Map column (Excel ko hath nahi) ----------
    def _web_map_col(_disp):
        try:
            _cols = list(_disp.columns)
            _la_c = "LAT" if "LAT" in _cols else ("Lat" if "Lat" in _cols else None)
            _lo_c = "LNG" if "LNG" in _cols else ("Lng" if "Lng" in _cols else ("LON" if "LON" in _cols else ("Lon" if "Lon" in _cols else None)))
            if _la_c is None or _lo_c is None or len(_disp) == 0:
                return _disp, False
            _d = _disp.copy()
            if "Map" in _d.columns:
                _d = _d.drop(columns=["Map"])
            _la = _d[_la_c].astype(str).str.strip()
            _lo = _d[_lo_c].astype(str).str.strip()
            _ok = (~_la.str.lower().isin(["", "nan", "none"])) & (~_lo.str.lower().isin(["", "nan", "none"]))
            _d.insert(_d.columns.get_loc(_lo_c) + 1, "Map", ["https://www.google.com/maps/search/?api=1&query=" + a + "," + b if o else "" for a, b, o in zip(_la, _lo, _ok)])
            return _d, True
        except Exception:
            return _disp, False
    def _show_disp(_disp):
        _d, _has = _web_map_col(_disp)
        try:
            if _has:
                st.dataframe(_d, use_container_width=True, column_config={"Map": st.column_config.LinkColumn("Map", display_text="🗺️ Open Map")})
            else:
                st.dataframe(_d, use_container_width=True)
        except Exception:
            st.dataframe(_disp, use_container_width=True)

    # --- CDR Tabs 0-3 - Naya Analyser - Purane Parsers se ---
    if st.session_state.mode == "CDR" and selected_tab in (0,1,2,3):
        _cdr_map = {0:("UFONE","CDR UFONE"), 1:("JAZZ","CDR JAZZ"), 2:("TELENOR","CDR TELENOR"), 3:("ZONG","CDR ZONG")}
        _net, _label = _cdr_map[selected_tab]
        st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📞 {_label} - CDR Analyser (Single CDR)</div>")
        st.caption("This tab uses the existing parse_*_df() logic - only Overview + Table + Colour added.")
        _f = st.file_uploader(f"Select {_net} CDR File", type=["csv","xlsx","xls","txt"], key=f"new_cdr_{_net}")
        if _f is not None:
            _prog = st.progress(0)
            st.caption("⏳ Analysis in progress...")
            try:
                _raw = _f.read()
                _prog.progress(15)
                _df = None
                if _net=="UFONE":
                    _df = _rx(io.BytesIO(_raw), dtype=str) if _f.name.lower().endswith((".xlsx",".xls")) else pd.read_csv(io.BytesIO(_raw), dtype=str)
                    _df = parse_ufone_df(_df)
                elif _net=="JAZZ":
                    _df = _rx(io.BytesIO(_raw), dtype=str) if _f.name.lower().endswith((".xlsx",".xls")) else pd.read_csv(io.BytesIO(_raw), dtype=str)
                    _df = parse_jazz_df(_df)
                elif _net=="TELENOR":
                    _df = _rx(io.BytesIO(_raw), dtype=str) if _f.name.lower().endswith((".xlsx",".xls")) else pd.read_csv(io.BytesIO(_raw), dtype=str)
                    _df = parse_telenor_df(_df)
                elif _net=="ZONG":
                    # Zong - Header 6th line bhi ho sakta hai - STRT_TM+MSISDN wali line dhoondo
                    if _f.name.lower().endswith((".xlsx",".xls")):
                        _tmp = _rx(io.BytesIO(_raw), dtype=str, header=None)
                    else:
                        _tmp = pd.read_csv(io.BytesIO(_raw), dtype=str, header=None)
                    _h = 0
                    for _i in range(min(20, len(_tmp))):
                        _row = " ".join([str(x).upper() for x in _tmp.iloc[_i].values])
                        if "STRT_TM" in _row and "MSISDN" in _row:
                            _h = _i; break
                    _df = _rx(io.BytesIO(_raw), dtype=str, header=_h) if _f.name.lower().endswith((".xlsx",".xls")) else pd.read_csv(io.BytesIO(_raw), dtype=str, header=_h)
                    _df.columns = [str(c).strip() for c in _df.columns]
                    _df = parse_zong_df(_df)
                else:
                    _df = _rx(io.BytesIO(_raw), dtype=str) if _f.name.lower().endswith((".xlsx",".xls")) else pd.read_csv(io.BytesIO(_raw), dtype=str)
                    _df = parse_zong_df(_df)
                if _df is not None and len(_df)>0:
                    _a = str(_df["A Party"].iloc[0]) if "A Party" in _df.columns else "Unknown"
                    _dtcol = pd.to_datetime(_df["_dt"], errors="coerce") if "_dt" in _df.columns else pd.to_datetime(_df["Date"], errors="coerce", dayfirst=True)
                    _period = f"{_dtcol.min().strftime('%d-%m-%y')} to {_dtcol.max().strftime('%d-%m-%y')}" if _dtcol.notna().any() else ""
                    _prog.progress(55)
                    _bytes, _sheets = _build_new_cdr_excel(_df, _a, _net, _period)
                    _prog.progress(85)
                    st.download_button("📥 Download Excel - 9 Sheets (Overview First)", data=_bytes, file_name=f"CDR_{_net}_{_a}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                    # ---------- WEB PREVIEW - Company CDR Analyser jesa (safed cards, Duration MINUTES me) - parsing / Excel ko hath nahi lagaya ----------
                    import urllib.parse as _upv2
                    _gen_s = _now_pkt("%d-%m-%y %H:%M:%S")
                    st.html(f"<div style='font-size:24px;font-weight:900;color:#1F4E78;margin:2px 0 2px;letter-spacing:.3px'>{_label} CDR - Overview</div><div style='height:3px;width:90px;background:linear-gradient(90deg,#1F4E78,#2E75B6);border-radius:3px;margin:0 0 12px'></div>")
                    st.html(f"<div style='background:linear-gradient(100deg,#163A5E,#1F4E78 55%,#2E75B6);padding:18px 20px;border-radius:16px;color:white;display:flex;gap:24px;flex-wrap:wrap;box-shadow:0 8px 22px rgba(31,78,120,.35);border:1px solid rgba(255,255,255,.25)'><div style='flex:2;min-width:230px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>A PARTY</div><div style='font-size:16px;font-weight:700'>{_a} &nbsp;•&nbsp; {_net}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>PERIOD</div><div style='font-size:15px;font-weight:700'>{_period}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>GENERATED TIME</div><div style='font-size:15px;font-weight:700'>{_gen_s}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>TOTAL RECORDS</div><div style='font-size:15px;font-weight:700'>{len(_df):,}</div></div></div>")
                    _night_s = int(((_dtcol.dt.hour >= 3) & (_dtcol.dt.hour < 6)).sum()) if _dtcol.notna().any() else 0
                    _ctypes = sorted([str(x) for x in _df["Call Type"].dropna().unique()]) if "Call Type" in _df.columns else []
                    _imei_n_s = int(_df[_df["IMEI"].astype(str).str.strip() != ""]["IMEI"].nunique()) if "IMEI" in _df.columns else 0
                    _dur_min_s = int(pd.to_numeric(_df["Duration"], errors="coerce").fillna(0).sum()//60)
                    _cards_s = [
                        ("#️⃣", "TOTAL RECORDS", f"{len(_df):,}", "", "#64748B"),
                        ("🕐", "TOTAL DURATION (MIN)", f"{_dur_min_s:,}", "", "#64748B"),
                        ("📞", "DISTINCT B NUMBERS", f"{int(_df['B Party'].nunique()):,}", "", "#64748B"),
                        ("📍", "DISTINCT LOCATIONS", f"{int(_df['Location'].nunique()):,}", "", "#64748B"),
                        ("📱", "DISTINCT IMEIS", f"{_imei_n_s:,}", "", "#64748B"),
                        ("🌙", "NIGHT STAY (03-06)", f"{_night_s:,}", "", "#64748B"),
                        ("📅", "DAYS", f"{int(_dtcol.dt.date.nunique()) if _dtcol.notna().any() else 0}", "", "#64748B"),
                        ("📋", "CALL TYPES", f"{len(_ctypes)}", " • ".join(_ctypes), "#64748B"),
                    ]
                    _cards_html_s = "".join([f"<div style='background:white;border-radius:14px;padding:14px;border:1px solid #D9E6F2;border-top:4px solid #2E75B6;box-shadow:0 3px 10px rgba(31,78,120,0.12)'><div style='font-size:20px'>{_ic}</div><div style='font-size:11px;font-weight:700;letter-spacing:0.5px;color:{_cc}'>{_lb}</div><div style='font-size:26px;font-weight:800;color:#111827;line-height:1.2'>{_vl}</div>" + (f"<div style='font-size:11px;color:#6B7280'>{_st}</div>" if _st else "") + "</div>" for _ic, _lb, _vl, _st, _cc in _cards_s])
                    st.html(f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:16px 0'>{_cards_html_s}</div>")
                    # --- Top 15 Locations - poori width, khubsurat view - Top 15 B Numbers hata diya ---
                    st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:700;font-size:15px;margin:6px 0 10px'>Top 5 Locations</div>")
                    _top15s = _df["Location"].value_counts().head(5).reset_index(); _top15s.columns = ["Location", "Records"]
                    if "LAT" in _df.columns and "LNG" in _df.columns:
                        _lat_ok_s = ~_df["LAT"].astype(str).str.strip().str.lower().isin(["", "nan", "none"])
                        _ll_s = _df[_lat_ok_s].drop_duplicates("Location").set_index("Location")[["LAT", "LNG"]]
                    else:
                        _ll_s = pd.DataFrame(columns=["LAT", "LNG"])
                    def _map_url_s(_loc):
                        try:
                            if str(_loc).strip() != "" and _loc in _ll_s.index:
                                _la, _lo = _ll_s.loc[_loc, "LAT"], _ll_s.loc[_loc, "LNG"]
                                return f"https://www.google.com/maps/search/?api=1&query={_la},{_lo}"
                        except Exception:
                            pass
                        return f"https://www.google.com/maps/search/?api=1&query={_upv2.quote(str(_loc))}"
                    _rows_ls = "".join([f"<tr style='background:{'#EFF6FF' if _idx % 2 == 1 else 'white'}'><td style='padding:8px 10px'>{_r['Location']}</td><td style='padding:8px 10px;text-align:center'>{int(_r['Records']):,}</td><td style='padding:8px 10px;text-align:center'><a href='{_map_url_s(_r['Location'])}' target='_blank'>📍 Map</a></td></tr>" for _idx, (_i, _r) in enumerate(_top15s.iterrows())])
                    st.html(f"<table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:13px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6)'><th style='text-align:left;padding:9px 10px;color:white;font-weight:800;font-size:11.5px'>LOCATION</th><th style='padding:9px 10px;color:white;font-weight:800;font-size:11.5px'>RECORDS</th><th style='padding:9px 10px;color:white;font-weight:800;font-size:11.5px'>MAP</th></tr>{_rows_ls}</table>")
                    # --- Tabs - neelay ---
                    st.html("<style>div[data-testid='stTabs'] div[data-testid='stTabList'] { gap:8px; border-bottom:2px solid #DBEAFE; padding:0 2px; } div[data-testid='stTabs'] div[data-testid='stTabList'] button, div[data-testid='stTabs'] button[role='tab'] { background:linear-gradient(180deg,#EAF3FC,#DCEAF9); color:#1F4E78; font-weight:800; font-size:14px; border-radius:12px 12px 0 0; padding:10px 18px; border:1px solid #BFDBFE; border-bottom:none; box-shadow:0 -2px 6px rgba(31,78,120,0.08); } div[data-testid='stTabs'] div[data-testid='stTabList'] button:hover, div[data-testid='stTabs'] button[role='tab']:hover { background:linear-gradient(180deg,#DCEAF9,#C3DDF7); color:#0B3D91; } div[data-testid='stTabs'] div[data-testid='stTabList'] button[aria-selected='true'], div[data-testid='stTabs'] button[role='tab'][aria-selected='true'] { background:linear-gradient(90deg,#1F4E78,#2E75B6); color:white; box-shadow:0 4px 12px rgba(31,78,120,0.35); }</style>")

                    _prog.progress(100)
                    st.caption("💾 The file will be saved in your browser's Download folder. If it goes to C:, set your browser's download location to Downloads (Chrome: Settings → Downloads → Location).")
                    _t = st.tabs(["Overview","CDR Data","Summary","Location Summary","IMEI Summary","FCLC","FCLC Summary","FCLC Location Summary","Night Stay","Number Detail"])
                    for _i, _name in enumerate(["Overview","CDR Data","Summary","Location Summary","IMEI Summary","FCLC","FCLC Summary","FCLC Location Summary","Night Stay","Number Detail"]):
                        with _t[_i]:
                            _disp = _sheets[_name]
                            st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:10px 14px;border-radius:10px;font-weight:800;font-size:14px;margin:0 0 10px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📋 {_name} — {len(_disp):,} records</div>")
                            if _name == "Overview" and "Value" in _disp.columns:  # Value me number+text mix -> Arrow fail hota tha, sirf display ke liye str
                                _disp = _disp.copy(); _disp["Value"] = _disp["Value"].astype(str)
                                _rows_ov = ""
                                for _idx, _r in enumerate(_disp.itertuples(index=False)):
                                    _it = str(_r[0]).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                                    _vl = str(_r[1]).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                                    if _it.strip() == "" and _vl.strip() == "":
                                        continue
                                    if _vl.strip() == "":
                                        _rows_ov += f"<tr><td colspan='2' style='padding:8px 10px;font-weight:700;color:white;background:linear-gradient(90deg,#1F4E78,#2E75B6)'>{_it}</td></tr>"
                                    else:
                                        _bg = "#EFF6FF" if _idx % 2 == 1 else "white"
                                        _rows_ov += f"<tr style='background:{_bg}'><td style='padding:8px 10px'>{_it}</td><td style='padding:8px 10px'>{_vl}</td></tr>"
                                st.html(f"<table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:13px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white'><th style='text-align:left;padding:9px 10px'>ITEM</th><th style='text-align:left;padding:9px 10px'>VALUE</th></tr>{_rows_ov}</table>")
                            else:
                                _show_disp(_disp)
                    st.html("<div style='text-align:center;padding:12px;margin:18px 0 4px;background:#EFF6FF;border:1px solid #DBEAFE;border-radius:10px;color:#1F4E78;font-size:12px;font-weight:700;letter-spacing:.5px'>PUNJAB POLICE — IFC — RWP &nbsp;•&nbsp; OFFICIAL USE ONLY &nbsp;•&nbsp; CDR / BTS ANALYSIS SYSTEM</div>")
                else:
                    st.error("No data found in the file - please check the file again")
            except Exception as _e:
                st.error(f"File could not be opened: {_e}")



    # ===== NEW COMPANY CDR - Ser/Time/A Number/A Name/B Number/B Name/Time/Dur/IMEI/Location/LAT/LON - Call Type nahi hai =====
    # Excel: wahi colour / Table / tabColour / upar 2 rows jo CDR/BTS ki sheets me pehle se hain (_style_merged_excel + tab_colors + top-2-rows wala logic)
    # Web Overview: NAYA wala style - cards + Top 15, purana plain Overview nahi
    if selected_tab == 5 and st.session_state.mode == "CDR":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📞 NEW COMPANY CDR - Separate</div>")
        st.caption("Format: Ser | Time | A Number | A Name | B Number | B Name | Time | Dur | IMEI | Location | LAT | LON - No Call Type, Call Type = ALL")
        _fnew = st.file_uploader("Select NEW COMPANY CDR File", type=["csv","xlsx","xls","txt"], key="new_company_cdr")
        if _fnew is not None:
            _prog = st.progress(0)
            st.caption("⏳ Analysis in progress...")
            try:
                _raw = _fnew.read(); _prog.progress(15)
                if _fnew.name.lower().endswith((".xlsx",".xls")):
                    _rdf = _rx(io.BytesIO(_raw), dtype=str)
                else:
                    # CSV/TXT - separator + encoding alag ho sakta hai (comma / ; / | / tab) - jo parse sahi columns de, wahi lo
                    _rdf = None
                    for _enc in ("utf-8", "latin-1"):
                        for _sep in (",", ";", "|", "\t"):
                            try:
                                _try = pd.read_csv(io.BytesIO(_raw), dtype=str, sep=_sep, encoding=_enc)
                                _try.columns = [str(c).strip() for c in _try.columns]
                                _tl = {str(c).strip().lower() for c in _try.columns}
                                if len(_try.columns) >= 5 and (("a number" in _tl) or ("a_number" in _tl) or ("anumber" in _tl) or ("time" in _tl)):
                                    _rdf = _try
                                    break
                            except Exception:
                                continue
                        if _rdf is not None:
                            break
                    if _rdf is None:
                        _rdf = pd.read_csv(io.BytesIO(_raw), dtype=str)
                _rdf.columns = [str(c).strip() for c in _rdf.columns]
                _lc = {str(c).strip().lower(): c for c in _rdf.columns}
                def _pick_new(*names):
                    for _n in names:
                        if _n in _lc: return _lc[_n]
                    return None
                _c_time = _pick_new("time", "date time", "datetime", "call time", "date", "call date")
                _c_a = _pick_new("a number","a_number","anumber")
                _c_aname = _pick_new("a name","a_name","aname")
                _c_b = _pick_new("b number","b_number","bnumber")
                _c_bname = _pick_new("b name","b_name","bname")
                _c_dur = _pick_new("dur","duration","duration sec","duration_sec")
                _c_imei = _pick_new("imei")
                _c_loc = _pick_new("location")
                _c_lat = _pick_new("lat","latitude")
                _c_lon = _pick_new("lon","lng","longitude")
                # Time ke 2 columns hon to pehli wali lo - read_csv me duplicate Time.1 ban jata hai, pehli wali hi Time hai
                _dt_new = pd.to_datetime(_rdf[_c_time], errors="coerce", dayfirst=False) if _c_time is not None else pd.Series([pd.NaT]*len(_rdf))
                if _c_time is not None:
                    _dt_fb = pd.to_datetime(_rdf[_c_time], errors="coerce", dayfirst=True)  # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai, is liye list se combine
                    _dt_new = pd.Series([_a if pd.notna(_a) else _b for _a, _b in zip(_dt_new, _dt_fb)], index=_dt_new.index)
                    _dt_new = pd.to_datetime(_dt_new, errors="coerce")
                _ndf = pd.DataFrame()
                _ndf["A Party"] = _rdf[_c_a].astype(str).str.strip() if _c_a is not None else ""
                _ndf["A Name"] = _rdf[_c_aname].astype(str).str.strip() if _c_aname is not None else ""
                _ndf["B Party"] = _rdf[_c_b].astype(str).str.strip() if _c_b is not None else ""
                _ndf["B Name"] = _rdf[_c_bname].astype(str).str.strip() if _c_bname is not None else ""
                _ndf["B Party"] = _ndf["B Party"].apply(_cut_bparty_13)
                _ndf["Call Type"] = "ALL"
                _ndf["Date"] = _dt_new.dt.strftime("%d-%m-%y").fillna("")
                _ndf["Time"] = _dt_new.dt.strftime("%H:%M").fillna("")
                _ndf["Duration"] = pd.to_numeric(_rdf[_c_dur], errors="coerce").fillna(0).astype(int) if _c_dur is not None else 0
                _ndf["IMEI"] = _rdf[_c_imei].astype(str).str.strip() if _c_imei is not None else ""
                _ndf["LAC"] = ""
                _ndf["Cell ID"] = ""
                _ndf["Location"] = _rdf[_c_loc].astype(str).str.strip() if _c_loc is not None else ""
                _ndf["Lat"] = _rdf[_c_lat].astype(str).str.strip() if _c_lat is not None else ""
                _ndf["Lng"] = _rdf[_c_lon].astype(str).str.strip() if _c_lon is not None else ""
                _ndf["_dt"] = _dt_new
                _ndf["Network"] = "NEW"
                _ndf = _ndf[_ndf["A Party"].astype(str).str.strip()!=""].copy()
                if len(_ndf)==0:
                    st.error("No data found in the file - please check the file again")
                else:
                    _a_new = str(_ndf["A Party"].iloc[0]); _an_new = str(_ndf["A Name"].iloc[0]) if "A Name" in _ndf.columns else ""
                    _period_new = f"{_dt_new.min().strftime('%d-%m-%y')} to {_dt_new.max().strftime('%d-%m-%y')}" if _dt_new.notna().any() else ""
                    _prog.progress(55)
                    # Excel: _build_new_cdr_excel hi use karo - usme wahi tab_colors / Table / _style_merged_excel / upar 2 rows wala logic hai jo CDR/BTS me pehle se hai
                    _bytes_new, _sheets_new = _build_new_cdr_excel(_ndf, _a_new, "NEW", _period_new)
                    _prog.progress(85)
                    st.download_button("📥 Download Excel - 9 Sheets (Overview First) - Same Colour as CDR/BTS", data=_bytes_new, file_name=f"CDR_NEW_{_a_new}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                    _gen_new = _now_pkt("%d-%m-%y %H:%M:%S")
                    st.html(f"<div style='background:linear-gradient(100deg,#163A5E,#1F4E78 55%,#2E75B6);padding:18px 20px;border-radius:16px;color:white;display:flex;gap:24px;flex-wrap:wrap;box-shadow:0 8px 22px rgba(31,78,120,.35);border:1px solid rgba(255,255,255,.25)'><div style='flex:2;min-width:230px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>A PARTY</div><div style='font-size:16px;font-weight:700'>{_a_new} &nbsp;•&nbsp; NEW COMPANY</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>PERIOD</div><div style='font-size:15px;font-weight:700'>{_period_new}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>GENERATED TIME</div><div style='font-size:15px;font-weight:700'>{_gen_new}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>TOTAL RECORDS</div><div style='font-size:15px;font-weight:700'>{len(_ndf):,}</div></div></div>")
                    _prog.progress(100)
                    st.caption("💾 The file will be saved in your browser's Download folder.")
                    # --- WEB OVERVIEW - NAYA WALA STYLE (cards + Top 15), purana plain Overview nahi ---
                    _ov_new = _sheets_new.get("Overview")
                    _cdr_new = _sheets_new.get("CDR Data")
                    _tot_new = len(_ndf); _dur_new = int(_ndf["Duration"].sum()); _ub_new = int(_ndf["B Party"].nunique()); _ul_new = int(_ndf["Location"].nunique()); _ui_new = int(_ndf[_ndf["IMEI"].astype(str).str.strip()!="" ]["IMEI"].nunique()) if len(_ndf) else 0
                    _night_new = int(((_dt_new.dt.hour>=3)&(_dt_new.dt.hour<6)).sum())
                    # --- WEB PREVIEW - Company CDR Analyser jesa (screenshot) - parsing / Excel ko hath nahi lagaya ---
                    import urllib.parse as _upv3
                    _gen_new = _now_pkt("%d-%m-%y %H:%M:%S")
                    _a_disp_new = f"{_a_new} &nbsp;•&nbsp; {_an_new}" if str(_an_new).strip() != "" else str(_a_new)
                    st.html(f"<div style='font-size:24px;font-weight:900;color:#1F4E78;margin:2px 0 2px;letter-spacing:.3px'>NEW COMPANY CDR - Overview</div><div style='height:3px;width:90px;background:linear-gradient(90deg,#1F4E78,#2E75B6);border-radius:3px;margin:0 0 12px'></div>")
                    st.html(f"<div style='background:linear-gradient(100deg,#163A5E,#1F4E78 55%,#2E75B6);padding:18px 20px;border-radius:16px;color:white;display:flex;gap:24px;flex-wrap:wrap;box-shadow:0 8px 22px rgba(31,78,120,.35);border:1px solid rgba(255,255,255,.25)'><div style='flex:2;min-width:230px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>A PARTY</div><div style='font-size:16px;font-weight:700'>{_a_disp_new}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>PERIOD</div><div style='font-size:15px;font-weight:700'>{_period_new}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>GENERATED TIME</div><div style='font-size:15px;font-weight:700'>{_gen_new}</div></div></div>")
                    _cards_new = [
                        ("#️⃣", "TOTAL RECORDS", f"{_tot_new:,}", "", "#64748B"),
                        ("🕐", "TOTAL DURATION (MIN)", f"{int(_dur_new//60):,}", "", "#64748B"),
                        ("📞", "DISTINCT B NUMBERS", f"{_ub_new:,}", "", "#64748B"),
                        ("📍", "DISTINCT LOCATIONS", f"{_ul_new:,}", "", "#64748B"),
                        ("📱", "DISTINCT IMEIS", f"{_ui_new:,}", "", "#64748B"),
                        ("🌙", "NIGHT STAY (03-06)", f"{_night_new:,}", "", "#64748B"),
                        ("📅", "DAYS", f"{int(_ndf['Date'].nunique())}", "", "#64748B"),
                        ("👥", "CALL TYPE (ALL)", "ALL", "", "#64748B"),
                    ]
                    _cards_html_new = "".join([f"<div style='background:white;border-radius:14px;padding:14px;border:1px solid #D9E6F2;border-top:4px solid #2E75B6;box-shadow:0 3px 10px rgba(31,78,120,0.12)'><div style='font-size:20px'>{_ic}</div><div style='font-size:11px;font-weight:700;letter-spacing:0.5px;color:{_cc}'>{_lb}</div><div style='font-size:26px;font-weight:800;color:#111827;line-height:1.2'>{_vl}</div>" + (f"<div style='font-size:11px;color:#6B7280'>{_st}</div>" if _st else "") + "</div>" for _ic, _lb, _vl, _st, _cc in _cards_new])
                    st.html(f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:16px 0'>{_cards_html_new}</div>")
                    _cLN, _cRN = st.columns(2)
                    with _cLN:
                        st.html("<div style='font-weight:800;font-size:15px;margin-bottom:6px;color:#1F4E78'>Top 5 Locations</div>")
                        _top15n = _ndf["Location"].value_counts().head(5).reset_index(); _top15n.columns = ["Location", "Records"]
                        if "LAT" in _ndf.columns and "LNG" in _ndf.columns:
                            _lat_ok_n = ~_ndf["LAT"].astype(str).str.strip().str.lower().isin(["", "nan", "none"])
                            _ll_n = _ndf[_lat_ok_n].drop_duplicates("Location").set_index("Location")[["LAT", "LNG"]]
                        else:
                            _ll_n = pd.DataFrame(columns=["LAT", "LNG"])
                        def _map_url_new(_loc):
                            try:
                                if str(_loc).strip() != "" and _loc in _ll_n.index:
                                    _la, _lo = _ll_n.loc[_loc, "LAT"], _ll_n.loc[_loc, "LNG"]
                                    return f"https://www.google.com/maps/search/?api=1&query={_la},{_lo}"
                            except Exception:
                                pass
                            return f"https://www.google.com/maps/search/?api=1&query={_upv3.quote(str(_loc))}"
                        _rows_ln = "".join([f"<tr style='background:{'#FFFFFF' if _i%2==0 else '#EFF6FF'}'><td style='padding:6px 7px'>{_r['Location']}</td><td style='padding:6px 7px;text-align:center'>{int(_r['Records']):,}</td><td style='padding:6px 7px;text-align:center'><a href='{_map_url_new(_r['Location'])}' target='_blank'>📍 Map</a></td></tr>" for _i, (_, _r) in enumerate(_top15n.iterrows())])
                        st.html(f"<table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:12px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6)'><th style='text-align:left;padding:7px;color:white;font-weight:800;font-size:11.5px'>LOCATION</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>RECORDS</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>MAP</th></tr>{_rows_ln}</table>")
                    with _cRN:
                        st.html("<div style='font-weight:800;font-size:15px;margin-bottom:6px;color:#1F4E78'>Top 15 B Numbers</div>")
                        _topbn = _ndf.groupby(["B Party", "B Name"]).size().reset_index(name="Records").sort_values("Records", ascending=False).head(15)
                        _rows_bn = "".join([f"<tr style='background:{'#FFFFFF' if _i%2==0 else '#EFF6FF'}'><td style='padding:6px 7px'>{_r['B Party']}</td><td style='padding:6px 7px;text-align:center'>{str(_r['B Name']).strip() or 'Not Found'}</td><td style='padding:6px 7px;text-align:center'>{int(_r['Records']):,}</td></tr>" for _i, (_, _r) in enumerate(_topbn.iterrows())])
                        st.html(f"<table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:12px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6)'><th style='text-align:left;padding:7px;color:white;font-weight:800;font-size:11.5px'>B PARTY</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>B NAME</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>RECORDS</th></tr>{_rows_bn}</table>")
                    # --- Tabs - neelay ---
                    st.html("<style>div[data-testid='stTabs'] div[data-testid='stTabList'] { gap:8px; border-bottom:2px solid #DBEAFE; padding:0 2px; } div[data-testid='stTabs'] div[data-testid='stTabList'] button, div[data-testid='stTabs'] button[role='tab'] { background:linear-gradient(180deg,#EAF3FC,#DCEAF9); color:#1F4E78; font-weight:800; font-size:14px; border-radius:12px 12px 0 0; padding:10px 18px; border:1px solid #BFDBFE; border-bottom:none; box-shadow:0 -2px 6px rgba(31,78,120,0.08); } div[data-testid='stTabs'] div[data-testid='stTabList'] button:hover, div[data-testid='stTabs'] button[role='tab']:hover { background:linear-gradient(180deg,#DCEAF9,#C3DDF7); color:#0B3D91; } div[data-testid='stTabs'] div[data-testid='stTabList'] button[aria-selected='true'], div[data-testid='stTabs'] button[role='tab'][aria-selected='true'] { background:linear-gradient(90deg,#1F4E78,#2E75B6); color:white; box-shadow:0 4px 12px rgba(31,78,120,0.35); }</style>")
                    _tnew = st.tabs(["Overview","CDR Data","Summary","Location Summary","IMEI Summary","FCLC","FCLC Summary","FCLC Location Summary","Night Stay","Number Detail"])
                    for _i, _name in enumerate(["Overview","CDR Data","Summary","Location Summary","IMEI Summary","FCLC","FCLC Summary","FCLC Location Summary","Night Stay","Number Detail"]):
                        with _tnew[_i]:
                            _disp = _sheets_new[_name]
                            st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:10px 14px;border-radius:10px;font-weight:800;font-size:14px;margin:0 0 10px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📋 {_name} — {len(_disp):,} records</div>")
                            if _name=="Overview" and "Value" in _disp.columns:
                                _disp = _disp.copy(); _disp["Value"]=_disp["Value"].astype(str)
                            _show_disp(_disp)
                st.html("<div style='text-align:center;padding:12px;margin:18px 0 4px;background:#EFF6FF;border:1px solid #DBEAFE;border-radius:10px;color:#1F4E78;font-size:12px;font-weight:700;letter-spacing:.5px'>PUNJAB POLICE — IFC — RWP &nbsp;•&nbsp; OFFICIAL USE ONLY &nbsp;•&nbsp; CDR / BTS ANALYSIS SYSTEM</div>")
            except Exception as _e:
                st.error(f"File could not be opened: {_e}")

    # ===== TAB 10 - ALL CDR - MASTER FILE - FINAL - THEEK WALA =====

    # Sheet 1 - Master File | Sheet 2 - Common A Party | Sheet 3 - Common B Party | Sheet 4 - Common IMEI | Sheet 5 - Common Location
    # 12 Columns - Call Type | A Party | B Party | Date | Time | Duration | IMEI | LAC | CID | Location | LAT | LNG
    # No NETWORK Column, Sirf CDR Code, BTS Wala Kuch Nahi

    if selected_tab == 4 and st.session_state.mode == "CDR":
        st.html("<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:11px 14px;border-radius:10px;font-weight:800;font-size:16px;margin:2px 0 12px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📞 ALL CDR - Master File - 5 Sheets</div>")
        st.info("Ufone + Jazz + Telenor + Zong CDR Master File - 5 Sheets in One.")

        all_cdr_files = st.file_uploader("Upload All CDR Files - xlsx / xls / csv", type=["xlsx", "xls", "csv"], accept_multiple_files=True, key="all_cdr_master")

        import re as _re

        # --- A Party / B Party se 92 / 0 utarne wala purana formula ---
        def _clean_num(x):
            s = str(x).strip() if x is not None else ""
            if s.lower() in ["", "nan", "none"]:
                return ""
            if len(s) == 15 and s.isdigit():
                return s
            if len(s) == 14 and s.isdigit():
                return s    
            if any(c.isalpha() for c in s):
                return s
            if s.startswith("0092"):
                s = s[4:]
            elif s.startswith("+92"):
                s = s[3:]
            elif s.startswith("92") and len(s) > 10:
                s = s[2:]
            elif s.startswith("0") and len(s) > 10:
                s = s[1:]
            if s.startswith("640") and len(s) >= 13:
                s = s[3:13]
            elif s.startswith("380") and len(s) >= 13:
                s = s[3:13]
            if s.startswith("2") and len(s) == 11:
                s = s[1:]
            if len(s) > 10:
                mm = _re.search(r"3\d{9}", s)
                if mm:
                    s = mm.group(0)
                elif len(s) > 11:
                    mm2 = _re.search(r"03\d{9}", s)
                    if mm2:
                        s = mm2.group(0)
                    else:
                        s = s[-11:]
            return s

        def _make_call_type(raw_type, direction=""):
            t = str(raw_type).strip().lower()
            d = str(direction).strip().lower()
            if "data" in t or "gprs" in t or "data" in d: return "Data"
            if "sms" in t:
                if "incoming" in t or "incomming" in t or d in ["incoming", "incomming"]:
                    return "In SMS"
                if "outgoing" in t or "outcomming" in t or "out" in t or "out" in d:
                    return "Out SMS"
                return "In SMS"
            if "call" in t or "voice" in t:
                if "incoming" in t or "incomming" in t or d in ["incoming", "incomming"]:
                    return "In Call"
                if "outgoing" in t or "outcomming" in t or "out" in t or "out" in d or d in ["outgoing", "outcomming"]:
                    return "Out Call"
                return "In Call"
            if t in ["incoming", "incomming", "in"]:
                return "In Call"
            if t in ["outgoing", "outcomming", "out"]:
                return "Out Call"
            if d in ["outgoing", "outcomming", "1"]:
                return "Out Call"
            if d in ["incoming", "incomming", "2"]:
                return "In Call"
            if d in ["internet", "0", "gprs"]:
                return "Data"
            return "In Call"

        def _read_cdr_file(f):
            lname = f.name.lower()
            f.seek(0)
            if lname.endswith(".csv"):
                try:
                    df_raw = pd.read_csv(f, dtype=str, header=None, encoding="utf-8")
                except:
                    f.seek(0)
                    df_raw = pd.read_csv(f, dtype=str, header=None, encoding="latin1")
            elif lname.endswith(".txt"):
                try:
                    f.seek(0)
                    df_raw = pd.read_csv(f, dtype=str, header=None, encoding="utf-16", sep="\t")
                except:
                    f.seek(0)
                    df_raw = pd.read_csv(f, dtype=str, header=None, encoding="utf-8", sep="\t", errors="ignore")       
            else:
                try:
                    df_raw = _rx(f, dtype=str, header=None, sheet_name=0)
                except:
                    f.seek(0)
                    df_raw = _rx(f, dtype=str, header=None)
            h_row = 0
            for i in range(min(20, len(df_raw))):
                row = " ".join([str(x).lower() for x in df_raw.iloc[i].values])
                hits = sum([1 for kw in ["call_type", "calltype", "msisdn", "strt_tm", "bnumber", "aparty", "bparty", "a number", "call_org_num"] if kw in row])
                if hits >= 2:
                    h_row = i
                    break
            df = df_raw.iloc[h_row:].copy()
            df.columns = [str(x).strip() for x in df.iloc[0].values]
            df = df[1:].reset_index(drop=True)
            df = df.dropna(how="all")
            return df

        def _detect_cdr_network(df, filename):
            name = filename.lower()
            if "_ufone" in name or "ufone" in name:
                return "UFONE"
            if "_zong" in name or "zong" in name:
                return "ZONG"
            if "_jazz" in name or "jazz" in name or "mobilink" in name:
                return "JAZZ"
            if "_telenor" in name or "telenor" in name:
                return "TELENOR"
            cols = [str(c).strip().lower() for c in df.columns]
            colset = set(cols)
            if "strt_tm" in colset and "bnumber" in colset:
                return "ZONG"
            if "aparty" in colset and "sitelocation" in colset:
                return "JAZZ"
            if "a number" in colset and "cell sector" in colset:
                return "UFONE"
            if "msisdn" in colset and "start time" in colset:
                return "UFONE"    
            if "call_dialed_num" in colset and "call_start_dt_tm" in colset:
                return "TELENOR"
            if "sitelocation" in colset or "longitude and latitude" in colset:
                return "JAZZ"
            if "call_type" in colset and "msisdn" in colset:
                return "ZONG"
            if "call_org_num" in colset:
                return "TELENOR"
            return "UNKNOWN"

        # ---------- ZONG CDR ----------
        def _parse_zong_cdr(df):
            dt = pd.to_datetime(df["STRT_TM"], format="%m/%d/%Y %H:%M:%S", errors="coerce")
            _dt_fb = pd.to_datetime(df["STRT_TM"], errors="coerce", dayfirst=True)  # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai, is liye list se combine
            dt = pd.Series([_a if pd.notna(_a) else _b for _a, _b in zip(dt, _dt_fb)], index=dt.index)
            dt = pd.to_datetime(dt, errors="coerce")
            out = pd.DataFrame()
            out["Call Type"] = df["CALL_TYPE"].apply(lambda x: _make_call_type(x))
            out["A Party"] = df["MSISDN"].apply(_clean_num)
            out["B Party"] = df["BNUMBER"].apply(_clean_num)
            out["Date"] = dt.dt.strftime("%d-%m-%y")
            out["Time"] = dt.dt.strftime("%H:%M:%S")
            mins = pd.to_numeric(df["MINS"], errors="coerce").fillna(0)
            secs = pd.to_numeric(df["SECS"], errors="coerce").fillna(0)
            out["Duration"] = (mins * 60 + secs).astype(int)
            out["IMEI"] = df["IMEI"].apply(_clean_num) if "IMEI" in df.columns else ""
            out["LAC"] = df["LAC_ID"].apply(_clean_num) if "LAC_ID" in df.columns else ""
            out["CID"] = df["CELL_ID"].apply(_clean_num) if "CELL_ID" in df.columns else ""
            out["Location"] = df["SITE_ADDRESS"].apply(_clean_num) if "SITE_ADDRESS" in df.columns else ""
            out["LAT"] = df["LAT"].apply(_clean_num) if "LAT" in df.columns else ""
            out["LNG"] = df["LNG"].apply(_clean_num) if "LNG" in df.columns else ""
            return out

        #--------def_jazz_hex------
        def _jazz_hex_all_cdr(v):
            s = str(v).strip().upper()
            if not s or s == "NAN":
                return "", ""
            lac_hex = s[:4][::-1]
            cell_hex = s[4:8][::-1]
            try:
                lac = int(lac_hex, 16)
            except:
                lac = ""
            try:
                cellid = int(cell_hex, 16)
            except:
                cellid = ""
            return lac, cellid
        # ---------- JAZZ CDR ----------
        def _jazz_call_type(v):
            s = str(v).strip().upper()
            if "SMS" in s:
                if "OUT" in s:
                    return "Out SMS"
                if "IN" in s:
                    return "In SMS"
                return "SMS"
            if "OUT" in s:
                return "Out Call"
            if "IN" in s:
                return "In Call"
            return s.title()
        def _guess_dayfirst(_s):
            # Raw date ka format file ke data se pehchano: kisi row me pehla hissa >12 => DD/MM (day pehle),
            # doosra hissa >12 => MM/DD (month pehle), sab ambiguous => MM/DD (bataya hua format)
            _m = _s.astype(str).str.extract(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})")
            _a = pd.to_numeric(_m[0], errors="coerce")
            return bool((_a > 12).any())

        def _parse_jazz_cdr(df):
            _df1 = _guess_dayfirst(df["Datetime"])
            dt = pd.to_datetime(df["Datetime"], errors="coerce", dayfirst=_df1, format="mixed")  # file ka apna format (DD/MM ya MM/DD)
            _dt_fb = pd.to_datetime(df["Datetime"], errors="coerce", dayfirst=not _df1, format="mixed")  # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai, is liye list se combine
            dt = pd.Series([_a if pd.notna(_a) else _b for _a, _b in zip(dt, _dt_fb)], index=dt.index)
            dt = pd.to_datetime(dt, errors="coerce")
            out = pd.DataFrame()
            out["Call Type"] = df["CallType"].apply(lambda x: _make_call_type(x))
            out["A Party"] = df["Aparty"].apply(_clean_num)
            out["B Party"] = df["BParty"].apply(_clean_num)
            out["Date"] = dt.dt.strftime("%d-%m-%y")
            out["Time"] = dt.dt.strftime("%H:%M:%S")
            out["Duration"] = pd.to_numeric(df["Duration"], errors="coerce").fillna(0).astype(int)
            out["IMEI"] = df["Imei"].apply(_clean_num) if "Imei" in df.columns else ""
            _lac_cid = [_jazz_hex_all_cdr(v) for v in df["cellid"]] if "cellid" in df.columns else [("", "")] * len(df)
            out["LAC"] = [x[0] for x in _lac_cid]
            out["CID"] = [x[1] for x in _lac_cid]
            locs, lats, lngs = [], [], []
            for v in df["SiteLocation"].astype(str):
                parts = [p.strip() for p in v.split("|")]
                if len(parts) >= 3:
                    locs.append(parts[0])
                    lats.append(parts[1])
                    lngs.append(parts[2])
                elif len(parts) == 2:
                    locs.append(parts[0])
                    lats.append(parts[1])
                    lngs.append("")
                else:
                    locs.append(v.strip())
                    lats.append("")
                    lngs.append("")
            out["Location"] = locs
            out["LAT"] = lats
            out["LNG"] = lngs
            return out
        def _ufone_call_type(t, d):
            t = str(t).strip().upper()
            d = str(d).strip().upper()
            suf = "out" if "OUT" in d else "in" if "IN" in d else ""
            if "DATA" in t or "INTERNET" in t or "GPRS" in t:
                return ("Data " + suf).strip()
            if "SMS" in t:
                return ("SMS " + suf).strip()
            if "VOICE" in t or "CALL" in t or "MOC" in t or "MTC" in t:
                return ("Call " + suf).strip()
            return (t.title() + " " + suf).strip()
        def _ufone_split_cellid(v):
            s = str(v).strip()
            if not s or s == "NAN":
                return "", ""
            s = s.split(".")[0]
            n = len(s)
            half = n // 2
            return s[:half], s[half:]
        # ---------- UFONE CDR ----------
        def _parse_ufone_cdr(df):
            _dt_col = next((c for c in ["Start Time", "StartTime", "Date Time", "Datetime", "Call Time", "Date"] if c in df.columns), None)
            _df1 = _guess_dayfirst(df[_dt_col]) if _dt_col is not None else False
            dt = pd.to_datetime(df[_dt_col], errors="coerce", dayfirst=_df1, format="mixed") if _dt_col is not None else pd.Series(pd.NaT, index=df.index)  # file ka apna format (DD/MM ya MM/DD)
            if _dt_col is not None:
                _dt_fb = pd.to_datetime(df[_dt_col], errors="coerce", dayfirst=not _df1, format="mixed")  # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai, is liye list se combine
                dt = pd.Series([_a if pd.notna(_a) else _b for _a, _b in zip(dt, _dt_fb)], index=dt.index)
                dt = pd.to_datetime(dt, errors="coerce")
            out = pd.DataFrame()
            type_col = next((c for c in df.columns if "TYPE" in str(c).upper()), df.columns[3])
            dir_col = next((c for c in df.columns if "INBOUND" in str(c).upper() or "OUTBOUND" in str(c).upper() or "DIRECTION" in str(c).upper()), df.columns[12])
            out["Call Type"] = [_make_call_type(str(t).lower(), str(d).lower()) for t, d in zip(df[type_col].astype(str), df[dir_col].astype(str))]
            out["A Party"] = df["A Number"].apply(_clean_num)
            out["B Party"] = df["B Number"].apply(_clean_num)
            out["Date"] = dt.dt.strftime("%d-%m-%y")
            out["Time"] = dt.dt.strftime("%H:%M:%S")
            out["Duration"] = pd.to_numeric(df["Duration"], errors="coerce").fillna(0).astype(int)
            out["IMEI"] = df["IMEI"].apply(_clean_num) if "IMEI" in df.columns else ""
            _lac_cid = [_ufone_split_cellid(v) for v in df["Cell Id"]] if "Cell Id" in df.columns else [("", "")] * len(df)
            out["LAC"] = [x[0] for x in _lac_cid]
            out["CID"] = [x[1] for x in _lac_cid]
            out["Location"] = df["Location"] if "Location" in df.columns else ""
            out["LAT"] = df["Latitude"].apply(_clean_num) if "Latitude" in df.columns else ""
            out["LNG"] = df["Longitude"].apply(_clean_num) if "Longitude" in df.columns else ""
            return out

        # ---------- TELENOR CDR ----------
        def _parse_telenor_cdr(df):
            _raw_t = df["CALL_START_DT_TM"].astype(str).str.strip()
            _df1 = _guess_dayfirst(_raw_t)
            dt = pd.to_datetime(_raw_t, errors="coerce", dayfirst=_df1, format="mixed")  # file ka apna format (DD/MM ya MM/DD) - future date isi ghalat guess se banti thi
            _dt_fb = pd.to_datetime(_raw_t, errors="coerce", dayfirst=not _df1, format="mixed")  # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai, is liye list se combine
            dt = pd.Series([_a if pd.notna(_a) else _b for _a, _b in zip(dt, _dt_fb)], index=dt.index)
            dt = pd.to_datetime(dt, errors="coerce")
            out = pd.DataFrame()
            ctypes = []
            for ind, ct in zip(df["INBOUND_OUTBOUND_IND"].astype(str), df["CALL_TYPE"].astype(str) if "CALL_TYPE" in df.columns else ["CALL"]*len(df)):
                ctypes.append(_make_call_type(ct, ind))
            out["Call Type"] = ctypes
            out["A Party"] = df["MSISDN"].apply(_clean_num)
            b_list = []
            for _ind, d, o in zip(df["INBOUND_OUTBOUND_IND"].astype(str) if "INBOUND_OUTBOUND_IND" in df.columns else [""]*len(df), df["CALL_DIALED_NUM"].astype(str) if "CALL_DIALED_NUM" in df.columns else [""]*len(df), df["call_org_num"].astype(str) if "call_org_num" in df.columns else [""]*len(df)):
                if str(_ind).strip().upper() in ("INCOMING", "2"): b_list.append(_clean_num(o))
                else: b_list.append(_clean_num(d))
            out["B Party"] = b_list
            out["Date"] = dt.dt.strftime("%d-%m-%y")
            out["Time"] = dt.dt.strftime("%H:%M:%S")
            out["Duration"] = pd.to_numeric(df["Call_Network_Volume"], errors="coerce").fillna(0).astype(int)
            out["IMEI"] = df["IMEI"].apply(_clean_num) if "IMEI" in df.columns else ""
            out["LAC"] = df["Lac_Id"].apply(_clean_num) if "Lac_Id" in df.columns else ""
            out["CID"] = df["Site_Id"].apply(_clean_num) if "Site_Id" in df.columns else ""
            out["Location"] = df["location"].apply(_clean_num) if "location" in df.columns else ""
            out["LAT"] = df["lat"].apply(_clean_num) if "lat" in df.columns else ""
            out["LNG"] = df["longitude"].apply(_clean_num) if "longitude" in df.columns else ""
            return out

        if all_cdr_files:
            all_final = []
            _prog_all = st.progress(0)
            st.caption("⏳ Analysis in progress...")
            _file_rows = []  # Per-file lines - chhoti table ke liye
            _failed_files = []  # (file name, error) - error par likha aaye ke kis file me kya error hai
            for _fi, f in enumerate(all_cdr_files):
                try:
                    df_raw = _read_cdr_file(f)
                    net = _detect_cdr_network(df_raw, f.name)
                    if net == "ZONG":
                        clean = _parse_zong_cdr(df_raw)
                    elif net == "JAZZ":
                        clean = _parse_jazz_cdr(df_raw)
                    elif net == "UFONE":
                        clean = _parse_ufone_cdr(df_raw)
                    elif net == "TELENOR":
                        clean = _parse_telenor_cdr(df_raw)
                    else:
                        st.warning(f"{f.name} - Network not recognized, skipped")
                        continue
                    clean = clean[["Call Type", "A Party", "B Party", "Date", "Time", "Duration", "IMEI", "LAC", "CID", "Location", "LAT", "LNG"]]
                    # Common ke liye andar hi andar file ka naam - Master Sheet me nahi jayega
                    clean["_File"] = f.name
                    clean["_Net"] = net
                    all_final.append(clean)
                    # Start-End Date nikalna
                    try:
                        _clean_date = clean["Date"].astype(str).str.strip().str.replace(r'[./]', '-', regex=True)
                        _dates = pd.to_datetime(_clean_date, errors="coerce", format="%d-%m-%y").dropna()  # Date column DD-MM-YY hai - sab networks ke liye yahi format
                        _s = _dates.min().strftime("%d-%m-%Y") if len(_dates) else "?"
                        _e = _dates.max().strftime("%d-%m-%Y") if len(_dates) else "?"
                    except:
                        _s = _e = "?"
                    _file_rows.append((f.name, net, len(clean), _s, _e))
                    _prog_all.progress(int(((_fi+1)/len(all_cdr_files))*90))
                except Exception as e:
                    _failed_files.append((f.name, str(e)))
            # Error report - ek hi jagah saaf likha hua: kis file me kya error hai
            if _failed_files:
                st.error(f"⚠️ {_failed_files.__len__()} file(s) me error - ye files skip ho gayi:")
                for _fn, _fe in _failed_files:
                    st.error(f"❌ {_fn}  -  Error: {_fe}")
                st.caption(f"✅ {len(all_final)} files OK  |  ❌ {len(_failed_files)} files me error (skip ho gayi)")
            if not all_final:
                st.error("❌ Koi CDR parhi nahi gayi - oopar wali failed files dekhen, un ko theek karke dobara lagayen")

            _prog_all.progress(95)
            if all_final:
                full = pd.concat(all_final, ignore_index=True)
                full = full[full["A Party"].astype(str).str.strip() != ""]
                # B Party 13-cut TEZ (vectorized) - result bilkul waisa hi: khali/nan/none waisi hi, baaki pehle 13 chars
                _bp_s = full["B Party"].astype(str).str.strip()
                _bp_keep = _bp_s.str.lower().isin(["", "nan", "none"])
                full["B Party"] = full["B Party"].where(_bp_keep, _bp_s.str[:13])  # B Party - 13 se lambi value kaat do (tamam networks)
                master = full.drop(columns=["_File", "_Net"])

                # ---------- Sheet 2 - Common A Party ----------
                if "Network" not in full.columns:
                    full["Network"] = "ALL"
                if "_dt" not in full.columns:
                    full["_dt"] = pd.to_datetime(full["Date"], format="%d-%m-%y", errors="coerce")

                g_a = full.groupby("A Party").agg(
                    Total_Calls=("A Party", "count"),
                    Distinct_Files=("_File", "nunique"),
                    Distinct_B=("B Party", "nunique"),
                    Networks=("Network", lambda x: ", ".join(sorted(x.astype(str).unique()))),
                    First_Date=("_dt", "min"),
                    Last_Date=("_dt", "max"),
                    Total_Duration=("Duration", "sum"),
                ).reset_index()

                all_b_set = set(full["B Party"].astype(str).str.replace(" ", "").str[-10:].unique())
                common_a = g_a[g_a["A Party"].astype(str).str.replace(" ", "").str[-10:].isin(all_b_set)].copy()

                _a10_all = full["A Party"].astype(str).str.replace(" ", "").str[-10:]
                _b10_all = full["B Party"].astype(str).str.replace(" ", "").str[-10:]
                _a10_set = set(_a10_all.unique())
                _b10_by_a = {}
                for a10, b10 in zip(_a10_all, _b10_all):
                    _b10_by_a.setdefault(a10, set()).add(b10)

                # Intralink wali calls ki First / Last - Master File se
                _intra = full[full["B Party"].astype(str).str.replace(" ", "").str[-10:].isin(_a10_set)]
                _intra_dates = _intra.groupby("A Party").agg(First_Date=("_dt", "min"), Last_Date=("_dt", "max"))
                # fillna nahi - purane pandas me DatetimeArray -> float64 cast error deta hai - list se naya column bana kar purana drop karke assign
                # .map() purane pandas me DatetimeArray -> float64 cast error deta hai jab kuch A Party intralink me na hon - is liye merge
                common_a = common_a.merge(_intra_dates[["First_Date", "Last_Date"]].rename(columns={"First_Date": "_IF", "Last_Date": "_IL"}), left_on="A Party", right_index=True, how="left")
                _mapped_f = pd.to_datetime(common_a["_IF"], errors="coerce")
                _old_f = pd.to_datetime(common_a["First_Date"], errors="coerce")
                _new_f = pd.Series([_m if pd.notna(_m) else _o for _m, _o in zip(_mapped_f, _old_f)], index=common_a.index)
                _mapped_l = pd.to_datetime(common_a["_IL"], errors="coerce")
                _old_l = pd.to_datetime(common_a["Last_Date"], errors="coerce")
                _new_l = pd.Series([_m if pd.notna(_m) else _o for _m, _o in zip(_mapped_l, _old_l)], index=common_a.index)
                common_a = common_a.drop(columns=["First_Date", "Last_Date", "_IF", "_IL"])
                common_a["First_Date"] = pd.to_datetime(_new_f).dt.strftime("%d-%m-%y")
                common_a["Last_Date"] = pd.to_datetime(_new_l).dt.strftime("%d-%m-%y")
                common_a["Common A Party (intralink)"] = common_a["A Party"].apply(lambda a_num: ", ".join(sorted(_b10_by_a.get(str(a_num).replace(" ", "")[-10:], set()) & _a10_set - {str(a_num).replace(" ", "")[-10:]})))
                df_b = full[full["B Party"].astype(str).str.strip() != ""]; g_b = df_b.groupby("B Party").agg(Total_Calls=("B Party", "count"), Distinct_A_Party=("A Party", "nunique"), Distinct_Files=("_File", "nunique"), A_Party_List=("A Party", lambda x: ", ".join(sorted(set(x.astype(str)))[:6])), Networks=("_Net", lambda x: ", ".join(sorted(set(x.astype(str))))), First_Date=("Date", "min"), Last_Date=("Date", "max"), Total_Duration=("Duration", "sum")).reset_index(); common_b = g_b[(g_b["Distinct_A_Party"] >= 2) | (g_b["Distinct_Files"] >= 2)].sort_values("Total_Calls", ascending=False)
                _prog_all.progress(96)
                # ---------- Sheet 4 - Common IMEI ----------
                df_i = full[full["IMEI"].astype(str).str.strip() != ""]
                g_i = df_i.groupby("IMEI").agg(
                    Total_Calls=("IMEI", "count"),
                    Total_Distinct_A_Parties=("A Party", "nunique"),
                    Total_A_Parties=("_File", "nunique"),
                    A_Party_List=("A Party", lambda x: ", ".join(sorted(set(x.astype(str)))[:6])),
                    Networks=("_Net", lambda x: ", ".join(sorted(set(x.astype(str))))),
                    First_Date=("Date", "min"),
                    Last_Date=("Date", "max")
                ).reset_index()
                common_i = g_i[g_i["Total_Distinct_A_Parties"] >= 2].sort_values("Total_Calls", ascending=False)
                _prog_all.progress(97)

                # ---------- Sheet 5 - Common Location - NAYA RULE ----------
                # Common Location = 2+ A Parties, SAME DATE, 30 min ke andar, 100m radius, SAME tower
                # Warna common location NAHI. First_Time se Last_Time tak 30 min se zyada nahi.
                import math as _math
                def _hav(_la1, _lo1, _la2, _lo2):
                    try:
                        _r = 6371000.0
                        _p1 = _math.radians(float(_la1)); _p2 = _math.radians(float(_la2))
                        _dp = _p2 - _p1
                        _dl = _math.radians(float(_lo2) - float(_lo1))
                        _a = _math.sin(_dp / 2) ** 2 + _math.cos(_p1) * _math.cos(_p2) * _math.sin(_dl / 2) ** 2
                        return 2 * _r * _math.asin(_math.sqrt(_a))
                    except Exception:
                        return 999999.0
                _df_l = full[(full["LAT"].astype(str).str.strip() != "") & (full["LNG"].astype(str).str.strip() != "")].copy()
                _df_l["_DT"] = pd.to_datetime(_df_l["Date"].astype(str) + " " + _df_l["Time"].astype(str), format="%d-%m-%y %H:%M:%S", errors="coerce")
                _df_l["_LATn"] = pd.to_numeric(_df_l["LAT"], errors="coerce")
                _df_l["_LNGn"] = pd.to_numeric(_df_l["LNG"], errors="coerce")
                _df_l = _df_l.dropna(subset=["_DT", "_LATn", "_LNGn"]).sort_values(["Date", "_DT"])
                _loc_rows = []
                # Grid bucketing TEZ: 100m radius wala cluster sirf aas paas wali 9 cells me ho sakta hai (cell ~150m > 100m)
                # Is liye har record par sirf qareebi clusters check hote hain - pehla match insertion order me, result bilkul waisa hi
                _CS = 0.0015
                for _day, _grp in _df_l.groupby("Date"):
                    _clusters = []
                    _cell = {}
                    for _ap, _lc, _tm, _la, _lo in _grp[["A Party", "Location", "_DT", "_LATn", "_LNGn"]].values:
                        _placed = False
                        _ky = (int(_math.floor(float(_la) / _CS)), int(_math.floor(float(_lo) / _CS)))
                        _cand_idx = []
                        for _dla in (-1, 0, 1):
                            for _dlo in (-1, 0, 1):
                                _cand_idx.extend(_cell.get((_ky[0] + _dla, _ky[1] + _dlo), ()))
                        _cand_idx.sort()
                        for _ci in _cand_idx:
                            _c = _clusters[_ci]
                            if (_tm - _c["first"]).total_seconds() <= 1800 and _hav(_la, _lo, _c["la"], _c["lo"]) <= 100:
                                _c["last"] = _tm
                                _c["parties"].add(str(_ap))
                                _c["locs"].append(str(_lc))
                                _c["count"] += 1
                                _placed = True
                                break
                        if not _placed:
                            _clusters.append({"first": _tm, "last": _tm, "la": float(_la), "lo": float(_lo), "parties": {str(_ap)}, "locs": [str(_lc)], "count": 1})
                            _cell.setdefault(_ky, []).append(len(_clusters) - 1)
                    for _c in _clusters:
                        if len(_c["parties"]) >= 2 and (_c["last"] - _c["first"]).total_seconds() <= 1800:
                            _loc_rows.append({"Date": _day, "Location": max(set(_c["locs"]), key=_c["locs"].count), "LAT": _c["la"], "LNG": _c["lo"], "Distinct_A_Party": len(_c["parties"]), "A_Party_List": ", ".join(sorted(_c["parties"])[:6]), "Total_Calls": _c["count"], "First_Time": _c["first"].strftime("%H:%M:%S"), "Last_Time": _c["last"].strftime("%H:%M:%S")})
                _cols_l = ["Date", "Location", "LAT", "LNG", "Distinct_A_Party", "A_Party_List", "Total_Calls", "First_Time", "Last_Time"]
                common_l = pd.DataFrame(_loc_rows, columns=_cols_l) if _loc_rows else pd.DataFrame(columns=_cols_l)
                if not common_l.empty and "Date" in common_l.columns:
                    common_l["_DateSort"] = pd.to_datetime(common_l["Date"], format="%d-%m-%y", errors="coerce")
                    common_l = common_l.sort_values(["_DateSort", "Total_Calls"], ascending=[False, False]).drop(columns=["_DateSort"])
                _prog_all.progress(98)

                # Screen pe 5ro ka chhota hisaab dikhao - NEW CDR web view jaisa: pehle sirf dataframes banao, display Overview banne ke baad hoga (neeche)
                _prog_all.progress(99)
                # --- Files by Network + Sheets - dataframes (purani HTML table ki jagah, wahi maloomat, NEW CDR style me) ---
                def _f10(_nm):
                    _d = "".join(ch for ch in str(_nm) if ch.isdigit())
                    if len(_d) == 12 and _d.startswith("92"):
                        return _d[2:]
                    return _d[:10] if len(_d) > 10 else _d
                _fbn_rows = []
                for _nn in ["ZONG", "UFONE", "TELENOR", "JAZZ"]:
                    _fr = [r for r in _file_rows if str(r[1]).upper() == _nn]
                    _sub = full[full["_Net"] == _nn]
                    _nr = len(_sub)
                    if _nr:
                        _nd = pd.to_datetime(_sub["Date"], format="%d-%m-%y", errors="coerce")
                        _np = f"{_nd.min().strftime('%d-%m-%Y')} to {_nd.max().strftime('%d-%m-%Y')}" if _nd.notna().any() else "—"
                    else:
                        _np = "—"
                    _fbn_rows.append([_nn, len(_fr), _nr, _np])
                _fbn_df = pd.DataFrame(_fbn_rows, columns=["Network", "Files", "Rows", "Period"])
                _sheets_df = pd.DataFrame([
                    ["Sheet 1 - Master File", len(master)],
                    ["Sheet 2 - Common A Party", len(common_a)],
                    ["Sheet 3 - Common B Party", len(common_b)],
                    ["Sheet 4 - Common IMEI", len(common_i)],
                    ["Sheet 5 - Common Location", len(common_l)],
                    ["TOTAL - Master File (5 Sheets)", len(master)],
                ], columns=["Sheet", "Rows"])

                # ---------- Overview - Single CDR jaisa - Multi CDR ke hisaab se ----------
                def _all_map_type(v):
                    s=str(v).strip().lower()
                    if "in sms" in s: return "ISMS"
                    if "out sms" in s: return "OSMS"
                    if "in call" in s: return "IC"
                    if "out call" in s: return "OG"
                    if "gprs" in s or "data" in s: return "DATA"
                    return str(v).strip()
                _all_type = full["Call Type"].apply(_all_map_type)
                _all_dt = pd.to_datetime(full["Date"], format="%d-%m-%y", errors="coerce")
                _all_period = f"{_all_dt.min().strftime('%d-%m-%y')} to {_all_dt.max().strftime('%d-%m-%y')}" if _all_dt.notna().any() else ""
                _all_gen = _now_pkt("%d-%m-%y %H:%M")
                _all_ov_rows=[]
                _all_ov_rows.append([f"CDR Analysis - ALL CDR ({int(full['A Party'].nunique())} Numbers)",""])
                _all_ov_rows.append([f"Period: {_all_period}  |  Generated: {_all_gen}  |  Total CDRs: {int(full['_File'].nunique())}",""])
                _all_ov_rows.append(["",""])
                _all_ov_rows.append(["Summary",""])
                _all_ov_rows.append(["Total CDRs (Files)", int(full["_File"].nunique())])
                _all_ov_rows.append(["Total Records", int(len(full))])
                _all_ov_rows.append(["Distinct B Numbers", int(full["B Party"].nunique())])
                _all_ov_rows.append(["Distinct Locations", int(full["Location"].nunique())])
                _all_imei_nz = full[full["IMEI"].astype(str).str.strip() != ""]
                _all_ov_rows.append(["Distinct IMEIs", int(_all_imei_nz["IMEI"].nunique()) if len(_all_imei_nz) else 0])
                _all_ov_rows.append(["Total Talk Time (min)", int(pd.to_numeric(full["Duration"], errors="coerce").fillna(0).where(_all_type.isin(["IC","OG"]), 0).sum()//60)])
                _all_ov_rows.append(["Period", _all_period])
                _all_ov_rows.append(["",""])
                _all_ov_rows.append(["CDRs by Network",""]); _all_ov_rows.append(["Network","CDRs"])
                for _nn in ["ZONG","UFONE","TELENOR","JAZZ"]:
                    _sub = full[full["_Net"]==_nn]
                    _all_ov_rows.append([_nn, int(_sub["_File"].nunique())])
                _all_ov_rows.append(["",""])
                _all_ov_rows.append(["Common A Party",""]); _all_ov_rows.append(["A Party","Common With"])
                for _, _r in common_a.head(5).iterrows(): _all_ov_rows.append([_r["A Party"], _r["Common A Party (intralink)"]])
                _all_ov_rows.append(["",""]); _all_ov_rows.append(["Common B Party",""]); _all_ov_rows.append(["B Party","A Party"])
                for _, _r in common_b.head(5).iterrows(): _all_ov_rows.append([_r["B Party"], _r["A_Party_List"]])
                _all_ov_rows.append(["",""]); _all_ov_rows.append(["Common Location",""]); _all_ov_rows.append(["Location","A Party"])
                for _, _r in common_l.head(5).iterrows(): _all_ov_rows.append([_r["Location"], _r["A_Party_List"]])
                _all_ov_rows.append(["",""]); _all_ov_rows.append(["Top 10 A-Party by IMEI Used",""]); _all_ov_rows.append(["A Party","IMEI Used"])
                _imei_per_a = _all_imei_nz.groupby("A Party")["IMEI"].nunique().sort_values(ascending=False).head(10)
                for _ap, _cnt in _imei_per_a.items(): _all_ov_rows.append([_ap, int(_cnt)])
                _all_ov_rows.append(["",""]); _all_ov_rows.append(["Common IMEI",""]); _all_ov_rows.append(["IMEI","A Party"])
                for _, _r in common_i.head(10).iterrows(): _all_ov_rows.append([_r["IMEI"], _r["A_Party_List"]])
                _all_ov_rows.append(["",""]); _all_ov_rows.append(["Contents (click to open)",""])
                _all_ov_rows.append(["Master File","All CDRs merged - every record"])
                _all_ov_rows.append(["Common A Party","A Parties jo doosri CDR me B Party bhi hain"])
                _all_ov_rows.append(["Common B Party","B Parties jo 2+ A Parties / files me hain"])
                _all_ov_rows.append(["Common IMEI","IMEI jo 2+ A Parties me hai"])
                _all_ov_rows.append(["Common Location","2+ A Parties - same date, 30 min ke andar, 100m radius, same tower"])
                _all_ov = pd.DataFrame(_all_ov_rows, columns=["Item","Value"])
                # FIX: kisi row ki Value list ban jaye to Streamlit/pyarrow crash hota tha - list ko text banao (baaki values waisi hi)
                for _col_fix in ["Item", "Value"]:
                    _all_ov[_col_fix] = _all_ov[_col_fix].map(lambda v: ", ".join(str(x) for x in v) if isinstance(v, (list, tuple, set)) else v)
                # ---------- WEB PREVIEW - Company CDR Analyser jesa (safed cards, Duration MINUTES me) - analysis / Excel ko hath nahi lagaya ----------
                import urllib.parse as _upv
                # --- Title + Header: A PARTIES (poori list, har CDR ka duration start-to-end) | PERIOD | GENERATED ---
                st.html("<div style='font-size:24px;font-weight:900;color:#1F4E78;margin:2px 0 2px;letter-spacing:.3px'>ALL CDR - Overview</div><div style='height:3px;width:90px;background:linear-gradient(90deg,#1F4E78,#2E75B6);border-radius:3px;margin:0 0 12px'></div>")
                _ap_lines = []
                for _ap, _g in full.groupby("A Party"):
                    _dd = pd.to_datetime(_g["Date"], format="%d-%m-%y", errors="coerce")
                    _pp = f"{_dd.min().strftime('%d-%m-%y')} to {_dd.max().strftime('%d-%m-%y')}" if _dd.notna().any() else "—"
                    _ap_lines.append(f"<div style='font-size:12px;line-height:1.6'><b>{_ap}</b> &nbsp;•&nbsp; {_pp}</div>")
                _ap_html = "".join(_ap_lines)
                _all_gen_s = _now_pkt("%d-%m-%y %H:%M:%S")  # sirf header display ke liye, Excel wali _all_gen waisi hi
                st.html(f"<div style='background:linear-gradient(100deg,#163A5E,#1F4E78 55%,#2E75B6);padding:18px 20px;border-radius:16px;color:white;display:flex;gap:24px;flex-wrap:wrap;box-shadow:0 8px 22px rgba(31,78,120,.35);border:1px solid rgba(255,255,255,.25)'><div style='flex:2;min-width:230px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>A PARTIES — {int(full['A Party'].nunique())} CDRs</div>{_ap_html}</div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>PERIOD</div><div style='font-size:15px;font-weight:700'>{_all_period}</div></div><div style='flex:1;min-width:150px'><div style='font-size:11px;letter-spacing:1px;opacity:.85'>GENERATED TIME</div><div style='font-size:15px;font-weight:700'>{_all_gen_s}</div></div></div>")
                # --- 8 metric cards - safed cards, rang-birange label (Company CDR Analyser jese) ---
                _ns_dt = pd.to_datetime(full["Date"].astype(str) + " " + full["Time"].astype(str), errors="coerce", dayfirst=True)
                _night_n = int(((_ns_dt.dt.hour >= 3) & (_ns_dt.dt.hour < 6)).sum())
                _talk_min = int(pd.to_numeric(full["Duration"], errors="coerce").fillna(0).where(_all_type.isin(["IC","OG"]), 0).sum()//60)
                _cards_all = [
                    ("📁", "TOTAL CDRS", f"{int(full['_File'].nunique())}", "", "#64748B"),
                    ("#️⃣", "TOTAL RECORDS", f"{len(full):,}", "", "#64748B"),
                    ("📞", "DISTINCT B NUMBERS", f"{int(full['B Party'].nunique()):,}", "", "#64748B"),
                    ("📍", "DISTINCT LOCATIONS", f"{int(full['Location'].nunique()):,}", "", "#64748B"),
                    ("📱", "DISTINCT IMEIS", f"{int(_all_imei_nz['IMEI'].nunique()) if len(_all_imei_nz) else 0:,}", "", "#64748B"),
                    ("🕐", "TALK TIME (MIN)", f"{_talk_min:,}", "", "#64748B"),
                    ("🌙", "NIGHT STAY (03-06)", f"{_night_n:,}", "", "#64748B"),
                    ("📅", "DAYS", f"{int(_all_dt.dt.date.nunique())}", "", "#64748B"),
                ]
                _cards_html = "".join([f"<div style='background:white;border-radius:14px;padding:14px;border:1px solid #D9E6F2;border-top:4px solid #2E75B6;box-shadow:0 3px 10px rgba(31,78,120,0.12)'><div style='font-size:20px'>{_ic}</div><div style='font-size:11px;font-weight:700;letter-spacing:0.5px;color:{_cc}'>{_lb}</div><div style='font-size:26px;font-weight:800;color:#111827;line-height:1.2'>{_vl}</div>" + (f"<div style='font-size:11px;color:#6B7280'>{_st}</div>" if _st else "") + "</div>" for _ic, _lb, _vl, _st, _cc in _cards_all])
                st.html(f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:16px 0'>{_cards_html}</div>")
                # --- Top 15 side-by-side ---
                _cL, _cR = st.columns(2)
                with _cL:
                    st.html("<div style='font-weight:800;font-size:15px;margin-bottom:6px;color:#1F4E78'>Top 10 Locations</div>")
                    _top15 = full["Location"].value_counts().head(10).reset_index(); _top15.columns = ["Location", "Records"]
                    _lat_ok = ~full["LAT"].astype(str).str.strip().str.lower().isin(["", "nan", "none"])
                    _ll = full[_lat_ok].drop_duplicates("Location").set_index("Location")[["LAT", "LNG"]]
                    def _map_url_all(_loc):
                        try:
                            if str(_loc).strip() != "" and _loc in _ll.index:
                                _la, _lo = _ll.loc[_loc, "LAT"], _ll.loc[_loc, "LNG"]
                                return f"https://www.google.com/maps/search/?api=1&query={_la},{_lo}"
                        except Exception:
                            pass
                        return f"https://www.google.com/maps/search/?api=1&query={_upv.quote(str(_loc))}"
                    _rows_l = "".join([f"<tr style='background:{'#FFFFFF' if _i%2==0 else '#EFF6FF'}'><td style='padding:6px 7px'>{_r['Location']}</td><td style='padding:6px 7px;text-align:center'>{int(_r['Records']):,}</td><td style='padding:6px 7px;text-align:center'><a href='{_map_url_all(_r['Location'])}' target='_blank'>📍 Map</a></td></tr>" for _i, (_, _r) in enumerate(_top15.iterrows())])
                    st.html(f"<table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:12px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6)'><th style='text-align:left;padding:7px;color:white;font-weight:800;font-size:11.5px'>LOCATION</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>RECORDS</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>MAP</th></tr>{_rows_l}</table>")
                with _cR:
                    st.html("<div style='font-weight:800;font-size:15px;margin-bottom:6px;color:#1F4E78'>Top 15 B Numbers</div>")
                    _topb = full.groupby("B Party").agg(Records=("B Party", "size"), A_Parties=("A Party", "nunique")).reset_index().sort_values("Records", ascending=False).head(15)
                    _rows_b = "".join([f"<tr style='background:{'#FFFFFF' if _i%2==0 else '#EFF6FF'}'><td style='padding:6px 7px'>{_r['B Party']}</td><td style='padding:6px 7px;text-align:center'>Not Found</td><td style='padding:6px 7px;text-align:center'>{int(_r['Records']):,}</td></tr>" for _i, (_, _r) in enumerate(_topb.iterrows())])
                    st.html(f"<table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:12px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6)'><th style='text-align:left;padding:7px;color:white;font-weight:800;font-size:11.5px'>B PARTY</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>B NAME</th><th style='padding:7px;color:white;font-weight:800;font-size:11.5px'>RECORDS</th></tr>{_rows_b}</table>")
                # --- Files by Network + Sheets - side by side (parallel), chhote, neele header + white likhai ---
                def _df_table(_dframe, _title):
                    _hdr = "".join([f"<th style='text-align:left;padding:6px 8px;color:white;font-weight:800;font-size:11.5px;letter-spacing:.4px'>{str(_c).upper()}</th>" for _c in _dframe.columns])
                    _rows = ""
                    for _ri, (_, _r) in enumerate(_dframe.iterrows()):
                        _bg = "#FFFFFF" if _ri % 2 == 0 else "#EFF6FF"
                        _rows += f"<tr style='background:{_bg}'>" + "".join([f"<td style='padding:5px 8px;font-size:12px;color:#111827;border-bottom:1px solid #E2E8F0'>{_r[_c]}</td>" for _c in _dframe.columns]) + "</tr>"
                    return f"<div style='font-weight:800;font-size:14px;margin:0 0 6px;color:#1F4E78'>{_title}</div><table style='width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden;font-size:12px;box-shadow:0 2px 10px rgba(31,78,120,0.12);border:1px solid #DBEAFE'><tr style='background:linear-gradient(90deg,#1F4E78,#2E75B6)'>{_hdr}</tr>{_rows}</table>"
                st.html("<div style='height:10px'></div>")
                _cF, _cS = st.columns(2)
                with _cF:
                    st.html(_df_table(_fbn_df, "📁 Files by Network"))
                with _cS:
                    st.html(_df_table(_sheets_df, "📄 Sheets"))
                # --- Tabs - neelay ---
                st.html("<style>div[data-testid='stTabs'] div[data-testid='stTabList'] { gap:8px; border-bottom:2px solid #DBEAFE; padding:0 2px; } div[data-testid='stTabs'] div[data-testid='stTabList'] button, div[data-testid='stTabs'] button[role='tab'] { background:linear-gradient(180deg,#EAF3FC,#DCEAF9); color:#1F4E78; font-weight:800; font-size:14px; border-radius:12px 12px 0 0; padding:10px 18px; border:1px solid #BFDBFE; border-bottom:none; box-shadow:0 -2px 6px rgba(31,78,120,0.08); } div[data-testid='stTabs'] div[data-testid='stTabList'] button:hover, div[data-testid='stTabs'] button[role='tab']:hover { background:linear-gradient(180deg,#DCEAF9,#C3DDF7); color:#0B3D91; } div[data-testid='stTabs'] div[data-testid='stTabList'] button[aria-selected='true'], div[data-testid='stTabs'] button[role='tab'][aria-selected='true'] { background:linear-gradient(90deg,#1F4E78,#2E75B6); color:white; box-shadow:0 4px 12px rgba(31,78,120,0.35); }</style>")
                _all_ov_disp = _all_ov.copy(); _all_ov_disp["Value"] = _all_ov_disp["Value"].astype(str)  # sirf display ke liye str, Excel wali _all_ov waisi hi
                _tall = st.tabs(["Overview","Master File","Common A Party","Common B Party","Common IMEI","Common Location"])
                _all_sheets_disp = {"Overview": _all_ov_disp, "Master File": master, "Common A Party": common_a, "Common B Party": common_b, "Common IMEI": common_i, "Common Location": common_l}
                for _i, _name in enumerate(["Overview","Master File","Common A Party","Common B Party","Common IMEI","Common Location"]):
                    with _tall[_i]:
                        _disp = _all_sheets_disp[_name]
                        st.html(f"<div style='background:linear-gradient(90deg,#1F4E78,#2E75B6);color:white;padding:10px 14px;border-radius:10px;font-weight:800;font-size:14px;margin:0 0 10px;box-shadow:0 4px 10px rgba(31,78,120,.25)'>📋 {_name} — {len(_disp):,} records</div>")
                        if _name == "Common Location" and "LAT" in _disp.columns and "LNG" in _disp.columns and len(_disp):
                            _disp = _disp.copy()
                            import urllib.parse as _upn2
                            def _map_url_cl(_r):
                                try:
                                    _la, _lo = str(_r["LAT"]).strip(), str(_r["LNG"]).strip()
                                    if _la.lower() not in ("", "nan", "none") and _lo.lower() not in ("", "nan", "none"):
                                        return f"https://www.google.com/maps/search/?api=1&query={_la},{_lo}"
                                except Exception:
                                    pass
                                return f"https://www.google.com/maps/search/?api=1&query={_upn2.quote(str(_r['Location']))}"
                            _disp["Map"] = _disp.apply(_map_url_cl, axis=1)
                            try:
                                st.dataframe(_disp, use_container_width=True, column_config={"Map": st.column_config.LinkColumn("Map", display_text="🗺️ Open Map")})
                            except Exception:
                                st.dataframe(_disp, use_container_width=True)
                        else:
                            _show_disp(_disp)

                st.html("<div style='text-align:center;padding:12px;margin:18px 0 4px;background:#EFF6FF;border:1px solid #DBEAFE;border-radius:10px;color:#1F4E78;font-size:12px;font-weight:700;letter-spacing:.5px'>PUNJAB POLICE — IFC — RWP &nbsp;•&nbsp; OFFICIAL USE ONLY &nbsp;•&nbsp; CDR / BTS ANALYSIS SYSTEM</div>")
                # ---------- Download - 6 Sheets (Overview Pehle) ----------
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine="openpyxl") as writer:
                    _all_ov.to_excel(writer, index=False, sheet_name="Overview", header=False)
                    _master_x = master.copy(); _master_x["Map"] = [_map_link_excel(a, b) for a, b in zip(_master_x["LAT"], _master_x["LNG"])]
                    _master_x.to_excel(writer, index=False, sheet_name="Master File")
                    common_a.to_excel(writer, index=False, sheet_name="Common A Party")
                    common_b.to_excel(writer, index=False, sheet_name="Common B Party")
                    common_i.to_excel(writer, index=False, sheet_name="Common IMEI")
                    _cl_x = common_l.copy(); _cl_x.insert(_cl_x.columns.get_loc("LNG") + 1, "Map", [_map_link_excel(a, b) for a, b in zip(_cl_x["LAT"], _cl_x["LNG"])])
                    _cl_x.to_excel(writer, index=False, sheet_name="Common Location")
                    _all_tab_colors={"Overview":"1F4E78","Master File":"2E75B6","Common A Party":"548235","Common B Party":"BF8F00","Common IMEI":"7030A0","Common Location":"C00000"}
                    _style_merged_excel(writer, _all_tab_colors)
                    from openpyxl.styles import PatternFill as _PF3, Font as _FT3, Alignment as _AL3
                    _gen3 = _now_pkt("%Y-%m-%d %H:%M")
                    _counts3 = {"Overview": len(_all_ov), "Master File": len(master), "Common A Party": len(common_a), "Common B Party": len(common_b), "Common IMEI": len(common_i), "Common Location": len(common_l)}
                    # Contents ke links - click karne par us sheet par jayega
                    _ws_ov3 = writer.sheets["Overview"]
                    _in_contents3 = False
                    for _r3 in range(1, _ws_ov3.max_row + 1):
                        _v3 = _ws_ov3.cell(row=_r3, column=1).value
                        if _v3 == "Contents (click to open)":
                            _in_contents3 = True; continue
                        if _in_contents3 and _v3 in ("Master File","Common A Party","Common B Party","Common IMEI","Common Location"):
                            _c3 = _ws_ov3.cell(row=_r3, column=1)
                            _c3.hyperlink = f"#'{_v3}'!A1"
                            _c3.font = Font(underline="single", size=10)
                    _full_titles3 = {"Master File": "Master File \u2013 All CDRs Merged", "Common A Party": "Common A Party \u2013 In Every CDR", "Common B Party": "Common B Party \u2013 In Every CDR", "Common IMEI": "Common IMEI \u2013 In Every CDR", "Common Location": "Common Location \u2013 In Every CDR"}
                    for _ws in writer.sheets.values():
                        if _ws.title == "Overview":
                            _ws.freeze_panes = "A3"
                            continue
                        _mc3 = _ws.max_column; _mr3 = _ws.max_row
                        _ws.insert_rows(1, 2)
                        _ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=_mc3)
                        _c13 = _ws.cell(row=1, column=1); _c13.value = _full_titles3.get(_ws.title, _ws.title)
                        _hc3 = str(_all_tab_colors.get(_ws.title, "1F4E78"))
                        _c13.fill = _PF3("solid", fgColor=_hc3); _c13.font = _FT3(color="FFFFFF", bold=True, size=16); _c13.alignment = _AL3(horizontal="left", vertical="center")
                        _ws.row_dimensions[1].height = 30
                        _ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=_mc3)
                        _c23 = _ws.cell(row=2, column=1)
                        _cnt3 = _counts3.get(_ws.title, 0)
                        _c23.value = f"A Number: ALL CDR - Multiple A Parties  |  Period: {_all_period}  |  Generated: {_gen3}  |  Total: {_cnt3} records"
                        _c23.fill = _PF3("solid", fgColor=_light_tint(_hc3, 0.85)); _c23.font = _FT3(color=_hc3, bold=True, size=11); _c23.alignment = _AL3(horizontal="left", vertical="center")
                        _ws.row_dimensions[2].height = 20
                        for _tab3 in list(_ws.tables.values()):
                            try:
                                _old_ref3 = _tab3.ref
                                _last_col3 = _old_ref3.split(":")[1] if ":" in _old_ref3 else _old_ref3
                                _last_col3 = "".join([ch for ch in _last_col3 if ch.isalpha()])
                                _tab3.ref = f"A3:{_last_col3}{_mr3+2}"
                                if _tab3.autoFilter is not None:
                                    _tab3.autoFilter.ref = _tab3.ref
                            except Exception:
                                pass
                        _ws.freeze_panes = "A4"
                st.download_button("📥 Download Master File - 6 Sheets (Overview First)", data=output.getvalue(), file_name="Master_File_All_CDR.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                _prog_all.progress(100)
                st.caption("💾 The file will be saved in your browser's Download folder. If it goes to C:, set your browser's download location to Downloads (Chrome: Settings → Downloads → Location).")

