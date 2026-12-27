from base64 import b64encode
from pathlib import Path
import streamlit as st

def illustration(svg, css):
    data = b64encode(svg.encode()).decode()
    return f'<img alt="" class="{css}" src="data:image/svg+xml;base64,{data}">'


MARK = """<svg xmlns="http://www.w3.org/2000/svg" width="38" height="38" viewBox="0 0 40 40">
<rect width="40" height="40" rx="12" fill="#6349d7"/>
<path fill="white" d="M6 12Q13 11 19 16V31Q12 26 6 27M34 12Q27 11 21 16V31Q28 26 34 27"/>
<path fill="#ffdc80" d="M20 3Q21 9 26 9Q21 10 20 15Q19 10 14 9Q19 9 20 3"/></svg>"""
LOGO = f'<div class="brand">{illustration(MARK, "mark")}StudyWell</div>'
ART = illustration(Path(__file__).with_name("desk.svg").read_text(encoding="utf-8"), "desk")


def navigate(page):
    st.session_state.tour_step = None
    st.session_state.page = page


SCENE = illustration(Path(__file__).with_name("sunset.svg").read_text(encoding="utf-8"), "sunset")


def apply():
    st.html("""<style>
    .stMainBlockContainer{max-width:1250px;padding:3.8rem 4% 4rem}
    h1,h2,h3,.brand,.headline{letter-spacing:-.035em;line-height:1.13}
    h1{font-size:2.3rem} h2{font-size:1.55rem} h3{font-size:1.21rem}
    .brand{display:flex;align-items:center;gap:10px;font-size:1.6rem;font-weight:780}
    .stAppHeader{background:transparent}
    .stMain [data-testid="stVerticalBlock"][data-test-scroll-behavior="normal"]{min-width:0}
    .stMain [data-testid="stVerticalBlockBorderWrapper"],.stMain [data-testid="stVerticalBlock"][style*="border: 1px"]{background:white}
    .stMain [data-testid="stMetric"]{background:white;border:1px solid #e6e2f1;padding:17px 21px;border-radius:18px}
    .stMain button[kind*="primary" i],.stMain button[kind*="secondary" i]{min-height:44px}
    button p{font-weight:600}
    .stSidebar [class*="st-key-nav_"] button{justify-content:flex-start;gap:12px;padding:10px 15px;border:none}
    .stSidebar [class*="st-key-nav_"] button[kind=primary]{background:#eee9ff;color:#5738c5}
    .stSidebar [class*="st-key-nav_"] button:hover{background:#f2effb}
    .stSidebar [data-testid="stVerticalBlock"]{gap:.38rem}
    .stSidebar hr{margin:1rem 0}
    .st-key-welcome{background:white;border-radius:30px;overflow:hidden;box-shadow:0 22px 70px #45387c14;border:1px solid #e7e3f3}
    .stMainBlockContainer:has(.st-key-welcome){max-width:1210px;padding-block:6vh;min-height:100svh;display:flex;flex-direction:column;justify-content:center}
    .st-key-welcome [data-testid=stHorizontalBlock]{gap:0;align-items:stretch}
    .st-key-welcome [data-testid=stColumn]{align-self:stretch;justify-content:center}
    .mark{width:38px;height:38px}
    .st-key-access h1,.st-key-summary h1{margin:6px 0 !important;line-height:1.15}
    .stMain h3{font-size:1.28rem;padding:4px 0}
    .stSidebar [data-testid=stSidebarUserContent]{padding-top:1rem}
    .stMain [class*="st-key-panel"]{background:white;border-radius:16px}
    .st-key-welcome [data-testid=stColumn]:first-child{background:linear-gradient(148deg,#f1eeff,#dcd5ff)}
    .intro{padding:clamp(30px,3vw,48px) 9% 0}
    .headline{font-size:clamp(40px,4vw,62px);font-weight:760;margin:34px 0 14px;line-height:1.04}
    .headline span{color:#6044cd}
    .intro p,.muted{color:#65617d;font-size:1.04rem;line-height:1.55}
    .desk{width:100%;display:block;margin:0 auto}
    .st-key-access{padding:34px 12%}
    .st-key-access h1{padding:0 0 6px;font-size:2.2rem}
    .st-key-access [data-baseweb=input]{background:#fcfbff;min-height:48px}
    .st-key-access button[kind*=primary i]{min-height:48px;margin-top:6px}
    .st-key-access button[kind=tertiary]{color:#6044cd}
    .divider{display:flex;align-items:center;gap:14px;font-size:.85rem;color:#78748c}
    .divider:before,.divider:after{content:"";height:1px;background:#e8e4f1;flex:1}
    @media(max-width:760px){
    .stMainBlockContainer:has(.st-key-welcome){padding:22px 14px}
    .st-key-welcome [data-testid=stColumn]{min-width:100%}
    .intro{padding:24px 7%}.headline,.intro p,.desk{display:none}
    .st-key-access{padding:30px 7%}
    }
    </style>""")
    st.html(f"<style>{Path(__file__).with_name('workspace.css').read_text(encoding='utf-8')}</style>")
