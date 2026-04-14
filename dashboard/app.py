import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd

from main import analyze_repository

# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Repo Reader",
    page_icon="./favicon.ico" if os.path.exists("favicon.ico") else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# THEME STATE
# ---------------------------------------------------------------------------
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True  # default: dark


def toggle_theme():
    st.session_state.dark_mode = not st.session_state.dark_mode


# ---------------------------------------------------------------------------
# THEME VARIABLES
# ---------------------------------------------------------------------------
if st.session_state.dark_mode:
    BG          = "#0f1117"
    SURFACE     = "#1a1d27"
    SURFACE2    = "#22263a"
    BORDER      = "#2e3250"
    TEXT        = "#e8eaf6"
    TEXT_MUTED  = "#8b90b0"
    ACCENT      = "#7c83f5"
    ACCENT2     = "#4ade80"
    WARN        = "#facc15"
    BADGE_BG    = "#1e2235"
    ROADMAP_BG  = "#1e2a1e"
    ROADMAP_BDR = "#4ade80"
    ROADMAP_TXT = "#d4f7d4"
    CHIP_BG     = "#252a45"
    CHIP_TXT    = "#a5b4fc"
else:
    BG          = "#f5f6fa"
    SURFACE     = "#ffffff"
    SURFACE2    = "#eef0f8"
    BORDER      = "#d1d5e8"
    TEXT        = "#1a1d2e"
    TEXT_MUTED  = "#5a5f7a"
    ACCENT      = "#4f56e0"
    ACCENT2     = "#16a34a"
    WARN        = "#d97706"
    BADGE_BG    = "#eef0fb"
    ROADMAP_BG  = "#f0fdf4"
    ROADMAP_BDR = "#16a34a"
    ROADMAP_TXT = "#14532d"
    CHIP_BG     = "#e0e7ff"
    CHIP_TXT    = "#3730a3"

# ---------------------------------------------------------------------------
# GLOBAL CSS
# ---------------------------------------------------------------------------
st.markdown(f"""
<style>
    /* ---- page background ---- */
    .stApp {{ background-color: {BG}; }}
    .block-container {{ padding: 1.2rem 2.5rem 2rem 2.5rem !important; }}

    .rr-header-copy {{
        display: flex;
        flex-direction: column;
        line-height: 1.1;
    }}
    .rr-header-title {{
        font-size: 3.1rem;
        font-weight: 900;
        color: {ACCENT};
        margin-bottom: 3px;
        line-height: 1.1;
    }}
    .rr-header-subtitle {{
        font-size: 0.95rem;
        color: {TEXT_MUTED};
        text-transform: uppercase;
        letter-spacing: 0.14em;
        line-height: 1.1;
    }}

    /* ---- hide default streamlit chrome ---- */
    #MainMenu, footer, header {{ visibility: hidden; }}

    /* ---- typography ---- */
    html, body, [class*="css"] {{
        color: {TEXT};
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }}

    /* ---- card ---- */
    .rr-card {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1rem;
    }}

    /* ---- section header ---- */
    .rr-section-title {{
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: {TEXT_MUTED};
        margin-bottom: 0.7rem;
    }}

    /* ---- big score ---- */
    .rr-score-number {{
        font-size: 4.5rem;
        font-weight: 900;
        line-height: 1;
        color: {ACCENT};
    }}
    .rr-score-denom {{
        font-size: 1.5rem;
        color: {TEXT_MUTED};
        font-weight: 400;
    }}
    .rr-badge {{
        display: inline-block;
        background: {BADGE_BG};
        color: {ACCENT};
        border: 1px solid {ACCENT};
        border-radius: 20px;
        padding: 3px 14px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-top: 6px;
    }}

    /* ---- language chips ---- */
    .rr-chip {{
        display: inline-block;
        background: {CHIP_BG};
        color: {CHIP_TXT};
        border-radius: 20px;
        padding: 3px 11px;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 2px 3px 2px 0;
    }}

    /* ---- stat boxes ---- */
    .rr-stat {{
        background: {SURFACE2};
        border-radius: 8px;
        padding: 0.7rem 1rem;
        text-align: center;
    }}
    .rr-stat-val {{
        font-size: 1.5rem;
        font-weight: 800;
        color: {ACCENT};
    }}
    .rr-stat-label {{
        font-size: 0.72rem;
        color: {TEXT_MUTED};
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }}

    /* ---- score row ---- */
    .rr-score-row {{
        display: flex;
        align-items: center;
        margin-bottom: 0.65rem;
        gap: 10px;
    }}
    .rr-score-label {{
        width: 180px;
        font-size: 0.85rem;
        color: {TEXT};
        flex-shrink: 0;
    }}
    .rr-score-bar-wrap {{
        flex: 1;
        background: {SURFACE2};
        border-radius: 6px;
        height: 8px;
        overflow: hidden;
    }}
    .rr-score-bar-fill {{
        height: 8px;
        border-radius: 6px;
        background: linear-gradient(90deg, {ACCENT} 0%, {ACCENT2} 100%);
    }}
    .rr-score-val {{
        width: 48px;
        text-align: right;
        font-size: 0.85rem;
        font-weight: 600;
        color: {TEXT};
        flex-shrink: 0;
    }}

    /* ---- summary box ---- */
    .rr-summary {{
        background: {SURFACE2};
        border-left: 4px solid {ACCENT};
        border-radius: 0 8px 8px 0;
        padding: 1rem 1.2rem;
        font-size: 0.92rem;
        line-height: 1.65;
        color: {TEXT};
    }}

    /* ---- ROADMAP CARDS — high contrast ---- */
    .rr-roadmap-item {{
        background: {ROADMAP_BG} !important;
        border: 1.5px solid {ROADMAP_BDR} !important;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.6rem;
        display: flex;
        align-items: flex-start;
        gap: 10px;
    }}
    .rr-roadmap-num {{
        background: {ROADMAP_BDR};
        color: #fff;
        border-radius: 50%;
        width: 22px;
        height: 22px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.72rem;
        font-weight: 800;
        flex-shrink: 0;
        margin-top: 1px;
    }}
    .rr-roadmap-text {{
        font-size: 0.88rem;
        line-height: 1.55;
        color: {ROADMAP_TXT} !important;
        font-weight: 500;
    }}

    /* ---- section table ---- */
    .rr-section-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 5px 0;
        border-bottom: 1px solid {BORDER};
        font-size: 0.84rem;
        color: {TEXT};
    }}
    .rr-section-row:last-child {{ border-bottom: none; }}

    /* ---- divider ---- */
    .rr-divider {{
        border: none;
        border-top: 1px solid {BORDER};
        margin: 1.5rem 0;
    }}

    /* ---- Expander — locked background in all states ---- */
    [data-testid="stExpander"] {{
        background: {SURFACE} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stExpander"] summary {{
        color: {TEXT} !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        background: {SURFACE} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stExpander"] summary:hover,
    [data-testid="stExpander"] summary:focus,
    [data-testid="stExpander"] summary:active {{
        background: {SURFACE} !important;
        color: {ACCENT} !important;
    }}
    /* expander body — same surface, never turns dark */
    [data-testid="stExpander"] > div:last-child {{
        background: {SURFACE} !important;
        border-radius: 0 0 10px 10px !important;
    }}
    [data-testid="stExpander"] svg {{
        fill: {TEXT} !important;
        stroke: {TEXT} !important;
    }}

    /* ---- Analyze button ---- */
    .stButton > button {{
        background: {ACCENT} !important;
        color: #fff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.2rem !important;
    }}
    .stButton > button:hover {{
        opacity: 0.88 !important;
    }}

    /* ---- SVG theme toggle ---- */
    .rr-toggle-wrap {{
        display: flex;
        align-items: center;
        justify-content: flex-end;
        padding-top: 8px;
    }}
    .rr-toggle-track {{
        width: 58px;
        height: 30px;
        border-radius: 15px;
        background: {SURFACE2};
        border: 2px solid {BORDER};
        position: relative;
        display: flex;
        align-items: center;
        padding: 0 3px;
        cursor: pointer;
    }}
    .rr-toggle-thumb {{
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: {ACCENT};
        display: flex;
        align-items: center;
        justify-content: center;
        transition: transform 0.25s cubic-bezier(.4,0,.2,1);
        transform: translateX({'28px' if st.session_state.dark_mode else '0px'});
        flex-shrink: 0;
    }}

    /* ---- input ---- */
    .stTextInput > div > div > input {{
        background: {SURFACE} !important;
        color: {TEXT} !important;
        border: 1px solid {BORDER} !important;
        border-radius: 8px !important;
        font-size: 0.95rem !important;
    }}

    /* ---- metric override ---- */
    [data-testid="stMetricValue"] {{
        color: {ACCENT} !important;
        font-weight: 800 !important;
    }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# HEADER BAR
# ---------------------------------------------------------------------------
import streamlit.components.v1 as components

IS_DARK  = st.session_state.dark_mode
THUMB_X  = "28" if IS_DARK else "2"

SUN_ICON = """
  <circle cx="12" cy="12" r="4.5" stroke="white" stroke-width="2"/>
  <line x1="12" y1="2"  x2="12" y2="5"  stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="12" y1="19" x2="12" y2="22" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="2"  y1="12" x2="5"  y2="12" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="19" y1="12" x2="22" y2="12" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="4.5"  y1="4.5"  x2="6.5"  y2="6.5"  stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="17.5" y1="17.5" x2="19.5" y2="19.5" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="4.5"  y1="19.5" x2="6.5"  y2="17.5" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <line x1="17.5" y1="6.5"  x2="19.5" y2="4.5"  stroke="white" stroke-width="2" stroke-linecap="round"/>
"""
MOON_ICON = """
  <path d="M21 12.79A9 9 0 1 1 11.21 3a7 7 0 0 0 9.79 9.79z"
    fill="white" stroke="white" stroke-width="1.5"
    stroke-linecap="round" stroke-linejoin="round"/>
"""
ICON = MOON_ICON if IS_DARK else SUN_ICON

col_logo, col_toggle = st.columns([9, 1])
with col_logo:
    st.markdown(
        f'<div class="rr-header-copy">'
        f'<span class="rr-header-title">Repo Reader</span>'
        f'<span class="rr-header-subtitle">GitHub Repository Quality Analyzer</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
with col_toggle:
    # Self-contained HTML component — the SVG pill IS the button.
    # Clicking it posts a message to the parent page which clicks
    # the hidden st.button below via DOM query.
    components.html(f"""
    <div style="display:flex;justify-content:flex-end;padding-top:6px;">
      <div id="rr-track"
           title="Toggle light / dark mode"
           style="
             width:58px;height:30px;border-radius:15px;
             background:{SURFACE2};border:2px solid {BORDER};
             display:flex;align-items:center;padding:0 2px;
             cursor:pointer;box-sizing:border-box;
           ">
        <div style="
               width:24px;height:24px;border-radius:50%;
               background:{ACCENT};
               display:flex;align-items:center;justify-content:center;
               transform:translateX({THUMB_X}px);
               transition:transform 0.25s cubic-bezier(.4,0,.2,1);
               flex-shrink:0;pointer-events:none;
             ">
          <svg width="13" height="13" viewBox="0 0 24 24"
               fill="none" xmlns="http://www.w3.org/2000/svg"
               style="pointer-events:none;">
            {ICON}
          </svg>
        </div>
      </div>
    </div>
   <script>
      document.getElementById('rr-track').addEventListener('click', function() {{
        var doc = window.parent ? window.parent.document : document;
        var buttons = doc.querySelectorAll('button');
        for (var i = 0; i < buttons.length; i++) {{
          if (buttons[i].innerText.trim() === 'rr-theme') {{
            buttons[i].click();
            break;
          }}
        }}
      }});
    </script>
    """, height=46, scrolling=False)

# Hidden trigger button — clicked by the JS above
_tog = st.button("rr-theme", key="rr-theme-btn", on_click=toggle_theme)
# Hide the rr-theme trigger button via JS (CSS selector can't target by text)
components.html("""
<script>
  function hideThemeBtn() {
    var doc = window.parent ? window.parent.document : document;
    var btns = doc.querySelectorAll('button');
    for (var i = 0; i < btns.length; i++) {
      if (btns[i].innerText.trim() === 'rr-theme') {
        var wrapper = btns[i].closest('div[data-testid="stButton"]') || btns[i].parentElement;
        wrapper.style.cssText = 'position:absolute!important;width:0!important;height:0!important;overflow:hidden!important;opacity:0!important;pointer-events:none!important;margin:0!important;padding:0!important;';
        break;
      }
    }
  }
  // Run immediately and after a short delay (Streamlit renders async)
  hideThemeBtn();
  setTimeout(hideThemeBtn, 300);
  setTimeout(hideThemeBtn, 800);
</script>
""", height=0)
st.markdown("""
<style>
  /* Completely hide the trigger button — it must stay in the DOM */
  [data-testid="rr-theme-btn"],
  div:has(> [data-testid="rr-theme-btn"]) {
    position: absolute !important;
    width: 0 !important; height: 0 !important;
    overflow: hidden !important; opacity: 0 !important;
    pointer-events: none !important; margin: 0 !important;
    padding: 0 !important;
  }
  button[aria-label="rr-theme"] {
    position: absolute !important;
    width: 0 !important; height: 0 !important;
    overflow: hidden !important; opacity: 0 !important;
    pointer-events: none !important;
  }
</style>
""", unsafe_allow_html=True)

st.markdown(f'<hr class="rr-divider">', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# INPUT ROW
# ---------------------------------------------------------------------------
col_url, col_btn = st.columns([5, 1])
with col_url:
    repo_url = st.text_input(
        "url",
        placeholder="https://github.com/owner/repository",
        label_visibility="collapsed",
    )
with col_btn:
    analyze_btn = st.button("Analyze", use_container_width=True)

st.markdown(f'<hr class="rr-divider">', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
def score_color(v: float) -> str:
    if v >= 70:
        return ACCENT2
    elif v >= 40:
        return ACCENT
    return WARN


def score_bar(label: str, value: float):
    color = score_color(value)
    st.markdown(f"""
    <div class="rr-score-row">
        <span class="rr-score-label">{label}</span>
        <div class="rr-score-bar-wrap">
            <div class="rr-score-bar-fill" style="width:{value}%;background:{color};"></div>
        </div>
        <span class="rr-score-val">{value:.1f}</span>
    </div>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# ANALYSIS
# ---------------------------------------------------------------------------
if analyze_btn and repo_url:
    with st.spinner("Fetching repository data and running analysis..."):
        try:
            result = analyze_repository(repo_url)
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            st.stop()

    scores   = result["scores"]
    dims     = scores["dimensions"]
    metadata = result["metadata"]

    # ---- ROW 1: Score card + Repo info ----
    col_score, col_info = st.columns([1, 2], gap="large")

    with col_score:
        st.markdown(f'<div class="rr-card" style="text-align:center;">', unsafe_allow_html=True)
        st.markdown('<div class="rr-section-title">Overall Score</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="rr-score-number">{scores["final_score"]}'
            f'<span class="rr-score-denom">/100</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="rr-badge">{scores["badge"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_info:
        st.markdown(f'<div class="rr-card">', unsafe_allow_html=True)
        st.markdown(
            f'<div style="font-size:1.25rem;font-weight:800;color:{TEXT}">'
            f'{metadata.get("name","Repository")}</div>',
            unsafe_allow_html=True,
        )
        desc = metadata.get("description") or "No description provided."
        st.markdown(f'<div style="color:{TEXT_MUTED};font-size:0.88rem;margin:4px 0 10px 0">{desc}</div>', unsafe_allow_html=True)

        langs = list(result.get("languages", {}).keys())
        chips = "".join(f'<span class="rr-chip">{l}</span>' for l in langs[:8])
        st.markdown(chips, unsafe_allow_html=True)

        st.markdown('<div style="margin-top:1rem;"></div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        for col, label, val in [
            (s1, "Stars",   metadata.get("stars", 0)),
            (s2, "Forks",   metadata.get("forks", 0)),
            (s3, "Commits", result.get("commit_count", 0)),
            (s4, "Files",   result.get("file_count", 0)),
        ]:
            col.markdown(
                f'<div class="rr-stat"><div class="rr-stat-val">{val}</div>'
                f'<div class="rr-stat-label">{label}</div></div>',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<hr class="rr-divider">', unsafe_allow_html=True)

    # ---- ROW 2: Score breakdown ----
    st.markdown(
        f'<div class="rr-section-title">Score Breakdown</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="rr-card">', unsafe_allow_html=True)
    dim_labels = {
        "code_quality":        "Code Quality",
        "documentation":       "Documentation",
        "commit_consistency":  "Commit Consistency",
        "project_structure":   "Project Structure",
        "real_world_relevance":"Real-World Relevance",
    }
    for key, label in dim_labels.items():
        score_bar(label, dims[key])
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<hr class="rr-divider">', unsafe_allow_html=True)

    # ---- ROW 3: Summary | README sections ----
    col_sum, col_readme = st.columns([3, 2], gap="large")

    with col_sum:
        st.markdown('<div class="rr-section-title">AI Summary</div>', unsafe_allow_html=True)
        st.markdown('<div class="rr-card">', unsafe_allow_html=True)
        summary_text = result.get("summary", "No summary available.")
        st.markdown(f'<div class="rr-summary">{summary_text}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_readme:
        st.markdown('<div class="rr-section-title">README Coverage</div>', unsafe_allow_html=True)
        st.markdown('<div class="rr-card">', unsafe_allow_html=True)
        sections = result.get("readme_analysis", {}).get("sections_found", {})
        if sections:
            for sec, present in sections.items():
                icon  = f'<span style="color:{ACCENT2};font-weight:700">Yes</span>' if present \
                        else f'<span style="color:{WARN};font-weight:700">No</span>'
                st.markdown(
                    f'<div class="rr-section-row"><span>{sec.title()}</span>{icon}</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(f'<span style="color:{TEXT_MUTED}">No README found.</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<hr class="rr-divider">', unsafe_allow_html=True)

    # ---- ROW 4: Improvement Roadmap ----
    st.markdown('<div class="rr-section-title">Improvement Roadmap</div>', unsafe_allow_html=True)
    st.markdown('<div class="rr-card">', unsafe_allow_html=True)
    roadmap = result.get("roadmap", [])
    if roadmap:
        for i, step in enumerate(roadmap, 1):
            st.markdown(f"""
            <div class="rr-roadmap-item">
                <div class="rr-roadmap-num">{i}</div>
                <div class="rr-roadmap-text">{step}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div style="color:{WARN};font-size:0.9rem">'
            f'Roadmap could not be generated. Check your GROQ_API_KEY.</div>',
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<hr class="rr-divider">', unsafe_allow_html=True)

    # ---- Expander: raw data ----
    with st.expander("Raw Repository Details"):
        c1, c2 = st.columns(2)
        with c1:
            st.write("Metadata")
            st.json(metadata)
        with c2:
            st.write("Languages")
            st.json(result.get("languages", {}))

elif analyze_btn and not repo_url:
    st.warning("Please enter a GitHub repository URL first.")

else:
    # Landing placeholder
    st.markdown(f"""
    <div style="text-align:center;padding:4rem 2rem;color:{TEXT_MUTED};">
        <div style="font-size:3rem;font-weight:900;color:{ACCENT};margin-bottom:0.5rem;">
            Repo Reader
        </div>
        <div style="font-size:1.05rem;margin-bottom:0.4rem;">
            Enter a public GitHub repository URL above and click Analyze.
        </div>
        <div style="font-size:0.88rem;">
            Evaluates code quality, documentation, commit patterns,
            project structure, and real-world relevance.
        </div>
    </div>
    """, unsafe_allow_html=True)