"""DentaMatch — شغّله بالأمر:  streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from config import APP_NAME_AR, APP_NAME_EN, DEFAULT_LANG
from engine import PRIORITY_KEYS, Case
from knowledge_base import INFO, MATERIALS, PROPERTIES, REGIONS, RESTORATIONS, SCORES
from predictor import load_meta, load_model, recommend
from translations import PROPERTY_NAMES, REGION_NAMES, RESTORATION_NAMES, TEXTS

st.set_page_config(page_title="DentaMatch", page_icon="🦷", layout="wide",
                   initial_sidebar_state="collapsed")

MODEL_DIR = Path(__file__).parent / "model"


@st.cache_resource(show_spinner=False)
def get_model():
    return load_model()


# ---------------- اللغة ----------------
if "lang" not in st.session_state:
    st.session_state["lang"] = DEFAULT_LANG
lang = st.session_state["lang"]
L = 0 if lang == "ar" else 1
t = TEXTS[lang]
app_name = APP_NAME_AR if lang == "ar" else APP_NAME_EN

# ---------------- الشكل ----------------
rtl = "direction: rtl; text-align: right;" if lang == "ar" else ""
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
html, body, .stApp, .stMarkdown, button, label, p, h1, h2, h3, h4, li, span, div {{ font-family: 'IBM Plex Sans Arabic', 'Segoe UI', sans-serif; }}
[data-testid="stSidebar"], [data-testid="collapsedControl"], footer, #MainMenu {{ display: none !important; }}
[data-testid="stHeader"] {{ background: transparent; height: 2.6rem; }}
.block-container {{ max-width: 1180px; padding-top: 4.2rem !important; {rtl} }}
[data-testid="stSlider"] {{ direction: ltr; }}
.topbar {{ display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.2rem 0 .6rem; }}
.brand {{ display:flex; align-items:center; gap:.7rem; }}
.brand .logo {{ width:46px; height:46px; border-radius:14px; background:#0E8F8A; display:flex; align-items:center; justify-content:center; font-size:1.6rem; }}
.brand .name {{ font-size:1.5rem; font-weight:700; color:#0B5F63; line-height:1.1; }}
.brand .tag {{ font-size:.85rem; color:#5B7B80; }}
.hero {{ background:#E3F4F1; border:1px solid #BFE3DE; border-radius:20px; padding:1.4rem 1.6rem; margin-bottom:1.2rem; }}
.hero h1 {{ margin:0 0 .3rem; font-size:1.9rem; color:#0B5F63; }}
.hero p {{ margin:0; color:#35585D; font-size:1.05rem; }}
.card {{ background:#fff; border:1px solid #DCEBE8; border-radius:18px; padding:1.1rem 1.3rem; margin-bottom:1rem; box-shadow:0 1px 3px rgba(11,95,99,.06); }}
.step {{ display:inline-block; background:#0E8F8A; color:#fff; border-radius:999px; padding:.15rem .8rem; font-weight:600; font-size:.9rem; margin-bottom:.6rem; }}
.rank-card {{ background:#fff; border:1px solid #DCEBE8; border-radius:18px; padding:1.1rem 1.3rem; margin-bottom:.9rem; border-inline-start:8px solid #9CCFC9; }}
.rank-card.first {{ border-inline-start-color:#F59E0B; background:#FFFDF6; border-color:#F6DDA2; }}
.rank-head {{ display:flex; align-items:center; justify-content:space-between; gap:.8rem; flex-wrap:wrap; }}
.rank-title {{ font-size:1.2rem; font-weight:700; color:#12343B; }}
.badge {{ display:inline-block; border-radius:999px; padding:.15rem .75rem; font-size:.8rem; font-weight:600; }}
.badge.gold {{ background:#FDE8B4; color:#7A4B00; }}
.badge.teal {{ background:#D6EFEB; color:#0B5F63; }}
.badge.gray {{ background:#ECF1F2; color:#496166; }}
.meter {{ height:10px; background:#E6EEEF; border-radius:999px; overflow:hidden; margin:.5rem 0 .2rem; }}
.meter > div {{ height:100%; background:linear-gradient(90deg,#0E8F8A,#3DBFB6); border-radius:999px; }}
.small {{ color:#5B7B80; font-size:.88rem; }}
.chips span {{ display:inline-block; background:#E3F4F1; color:#0B5F63; border-radius:8px; padding:.12rem .6rem; margin:.15rem .2rem .15rem 0; font-size:.85rem; font-weight:500; }}
.warn {{ background:#FFF4E5; border:1px solid #F6D3A0; color:#6B4300; border-radius:10px; padding:.35rem .7rem; margin:.3rem 0; font-size:.9rem; }}
table.grid {{ width:100%; border-collapse:collapse; font-size:.92rem; direction:ltr; }}
table.grid th, table.grid td {{ border:1px solid #E1EEEC; padding:.4rem .5rem; text-align:center; }}
table.grid th {{ background:#F0F8F7; color:#0B5F63; }}
table.grid td.lbl {{ text-align:start; font-weight:600; background:#FAFDFC; }}
.wrap-x {{ overflow-x:auto; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.4rem; flex-wrap:wrap; }}
.stTabs [data-baseweb="tab"] {{ background:#fff; border:1px solid #DCEBE8; border-radius:12px; padding:.45rem 1rem; }}
.stTabs [aria-selected="true"] {{ background:#0E8F8A !important; color:#fff !important; }}
.stTabs [aria-selected="true"] p {{ color:#fff !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none; }}
.stButton > button[kind="primary"], .stFormSubmitButton > button {{ background:#0E8F8A; border:none; color:#fff; border-radius:12px; font-weight:600; padding:.55rem 1.2rem; width:100%; }}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover {{ background:#0B7A76; color:#fff; }}
</style>
""",
    unsafe_allow_html=True,
)


def N(d, key):           # اسم حسب اللغة
    return d[key][L]


def color_cell(v):
    shades = {1: "#FBE3DF", 2: "#FDEFD3", 3: "#FFF9D9", 4: "#DDF1E4", 5: "#BFE6CF"}
    return shades[v]


def disclaimer():
    st.markdown(f'<div class="warn">{t["disclaimer"]}</div>', unsafe_allow_html=True)


# ---------------- الرأس ----------------
c1, c2 = st.columns([4, 1.4])
with c1:
    st.markdown(
        f'<div class="topbar"><div class="brand"><div class="logo">🦷</div><div>'
        f'<div class="name">{app_name}</div><div class="tag">{t["tagline"]}</div></div></div></div>',
        unsafe_allow_html=True)
with c2:
    choice = st.radio("lang", ["العربية", "English"], index=0 if lang == "ar" else 1,
                      horizontal=True, label_visibility="collapsed", key="lang_radio")
    new_lang = "ar" if choice == "العربية" else "en"
    if new_lang != lang:
        st.session_state["lang"] = new_lang
        st.rerun()

tab_sel, tab_lib, tab_model, tab_about = st.tabs(
    [t["tab_select"], t["tab_library"], t["tab_model"], t["tab_about"]])


# ---------------- تبويب الاختيار ----------------
def render_result(case: Case):
    model, status = get_model()
    recs = recommend(case, model)
    allowed = [r for r in recs if r["allowed"]]
    excluded = [r for r in recs if not r["allowed"]]
    if not allowed:
        st.error(t["no_result"])
        return

    note = {"saved": "ml_note_saved", "retrained": "ml_note_retrained"}.get(status, "ml_note_none")
    st.markdown(f'<div class="small">{t[note]}</div>', unsafe_allow_html=True)
    st.write("")

    top = allowed[:3]
    for i, r in enumerate(top, 1):
        m = r["material"]
        info = INFO[m]
        pct = round(r["rule_score"] * 100)
        badge = f'<span class="badge gold">⭐ {t["best"]}</span>' if i == 1 else f'<span class="badge gray">#{i}</span>'
        ml_html = ""
        if "ml_agrees" in r:
            ml_html = (f'<span class="badge teal">{t["ml_agree"]}</span>' if r["ml_agrees"] else "")
        props = "".join(f"<span>{N(PROPERTY_NAMES, p)}</span>" for p in r["top_props"])
        why = f'<div class="small" style="margin-top:.5rem">{t["why_props"]}</div><div class="chips">{props}</div>' if props else ""
        pros = "".join(f"<li>{x}</li>" for x in info["pros"][L])
        cons = "".join(f"<li>{x}</li>" for x in info["cons"][L])
        cautions = "".join(f'<div class="warn">⚠ {c[1 + L]}</div>' for c in r["cautions"])
        st.markdown(
            f"""
<div class="rank-card {'first' if i == 1 else ''}">
  <div class="rank-head"><div class="rank-title">{info['name'][L]}</div><div>{badge} {ml_html}</div></div>
  <div class="small" style="margin-top:.2rem">{info['desc'][L]}</div>
  <div class="meter"><div style="width:{pct}%"></div></div>
  <div class="small">{t['suitability']}: <b>{pct}%</b></div>
  {why}
  {cautions}
</div>""",
            unsafe_allow_html=True)
        with st.expander(f"{t['pros']} / {t['cons']} — {info['name'][L]}", expanded=(i == 1)):
            a, b = st.columns(2)
            a.markdown(f"**{t['pros']}**\n\n" + "\n".join(f"- {x}" for x in info["pros"][L]))
            b.markdown(f"**{t['cons']}**\n\n" + "\n".join(f"- {x}" for x in info["cons"][L]))

    # جدول المقارنة
    st.markdown(f"#### {t['compare']}")
    head = "".join(f"<th>{INFO[r['material']]['name'][L].split(' (')[0]}</th>" for r in top)
    rows = ""
    for p in PROPERTIES:
        cells = "".join(
            f'<td style="background:{color_cell(SCORES[r["material"]][p])}">{SCORES[r["material"]][p]}</td>'
            for r in top)
        rows += f'<tr><td class="lbl">{N(PROPERTY_NAMES, p)}</td>{cells}</tr>'
    st.markdown(f'<div class="wrap-x"><table class="grid"><tr><th></th>{head}</tr>{rows}</table></div>',
                unsafe_allow_html=True)

    with st.expander(t["excluded"]):
        if not excluded:
            st.write(t["excluded_none"])
        for r in excluded:
            st.markdown(f"- **{INFO[r['material']]['name'][L]}** — {r['reason'][L]}")
    st.write("")
    disclaimer()


with tab_sel:
    st.markdown(f'<div class="hero"><h1>{t["hero_title"]}</h1><p>{t["hero_sub"]}</p></div>',
                unsafe_allow_html=True)
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        with st.form("case_form"):
            st.markdown(f'<span class="step">{t["step1"]}</span>', unsafe_allow_html=True)
            rest = st.selectbox(t["restoration"], RESTORATIONS, key="f_rest",
                                format_func=lambda k: N(RESTORATION_NAMES, k))
            region = st.selectbox(t["region"], REGIONS, key="f_region",
                                  format_func=lambda k: N(REGION_NAMES, k))
            st.markdown(f'<span class="step">{t["step2"]}</span>', unsafe_allow_html=True)
            st.caption(t["priority_help"])
            vals = {k: st.slider(N(PROPERTY_NAMES, k), 1, 5, 3, key="f_" + k) for k in PRIORITY_KEYS}
            st.markdown(f'<span class="step">{t["step3"]}</span>', unsafe_allow_html=True)
            brux = st.checkbox(t["bruxism"], key="f_brux")
            allergy = st.checkbox(t["metal_allergy"], key="f_allergy")
            cons = st.checkbox(t["conservative"], key="f_cons")
            disc = st.checkbox(t["discolored"], key="f_disc")
            go = st.form_submit_button(t["btn"])
        if go:
            st.session_state["case"] = Case(rest, region, **vals, bruxism=brux, metal_allergy=allergy,
                                            conservative=cons, discolored=disc)
    with right:
        if "case" in st.session_state:
            render_result(st.session_state["case"])
        else:
            st.markdown(f'<div class="card small">{t["hero_sub"]}</div>', unsafe_allow_html=True)
            disclaimer()


# ---------------- مكتبة المواد ----------------
with tab_lib:
    st.markdown(f"## {t['lib_title']}")
    st.write(t["lib_sub"])
    head = "".join(f"<th>{N(PROPERTY_NAMES, p)}</th>" for p in PROPERTIES)
    rows = ""
    for m in MATERIALS:
        cells = "".join(f'<td style="background:{color_cell(SCORES[m][p])}">{SCORES[m][p]}</td>' for p in PROPERTIES)
        rows += f'<tr><td class="lbl">{INFO[m]["name"][L].split(" (")[0]}</td>{cells}</tr>'
    st.markdown(f"#### {t['lib_heat']}")
    st.markdown(f'<div class="wrap-x"><table class="grid"><tr><th></th>{head}</tr>{rows}</table></div>',
                unsafe_allow_html=True)
    st.markdown(f"#### {t['lib_details']}")
    for m in MATERIALS:
        info = INFO[m]
        with st.expander(info["name"][L]):
            st.write(info["desc"][L])
            a, b = st.columns(2)
            a.markdown(f"**{t['pros']}**\n\n" + "\n".join(f"- {x}" for x in info["pros"][L]))
            b.markdown(f"**{t['cons']}**\n\n" + "\n".join(f"- {x}" for x in info["cons"][L]))
    disclaimer()


# ---------------- النموذج والتقييم ----------------
with tab_model:
    st.markdown(f"## {t['model_title']}")
    st.write(t["model_sub"])
    meta = load_meta()
    if not meta:
        st.info(t["m_missing"])
    else:
        a, b, c, d = st.columns(4)
        a.metric(t["m_acc"], f"{meta['test_accuracy'] * 100:.1f}%")
        b.metric(t["m_top3"], f"{meta['top3_accuracy'] * 100:.1f}%")
        c.metric(t["m_samples"], f"{meta['n_samples']:,}")
        d.metric(t["m_algo"], "Random Forest")
        st.caption(f"{t['m_date']}: {meta['trained_on']}")
        st.info(t["m_honest"])
        x, y = st.columns(2)
        if (MODEL_DIR / "confusion_matrix.png").exists():
            x.markdown(f"**{t['m_cm']}**")
            x.image(str(MODEL_DIR / "confusion_matrix.png"))
        if (MODEL_DIR / "feature_importance.png").exists():
            y.markdown(f"**{t['m_fi']}**")
            y.image(str(MODEL_DIR / "feature_importance.png"))


# ---------------- عن المشروع ----------------
with tab_about:
    st.markdown(f"## {t['about_title']}")
    st.write(t["about_intro"])
    st.markdown(f"#### {t['about_how_title']}")
    st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(t["about_how"], 1)))
    st.markdown(f"#### {t['about_kb_title']}")
    st.write(t["about_kb"])
    st.markdown(f"#### {t['about_limits_title']}")
    st.markdown("\n".join(f"- {s}" for s in t["about_limits"]))
    disclaimer()
