import json, csv, io, base64, html, time, re
import streamlit.components.v1 as components
from pathlib import Path
from datetime import date
import streamlit as st

ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'program.json').read_text(encoding='utf-8'))
from supabase import create_client
st.set_page_config(page_title='Jacked Athlete | Christ First',page_icon=str(__import__('pathlib').Path(__file__).with_name('ja_icon.png')),layout='wide')

st.markdown('<style>\n.stApp{background:#0b1017;color:#f5f5f5} [data-testid="stHeader"]{background:#0b1017e8} [data-testid="stSidebar"]{background:#131e2a} .block-container{max-width:1000px;padding-top:3.5rem;padding-bottom:4rem} h1,h2,h3{letter-spacing:.025em;color:#f5f5f5} [data-testid="stMetric"]{background:#172330;border:1px solid #304153;border-left:4px solid #ff862c;padding:14px;border-radius:14px} .stButton button,.stFormSubmitButton button,.stDownloadButton button{border-radius:12px;min-height:46px;font-weight:700} .stButton button[kind="primary"],.stFormSubmitButton button{background:#ff862c;color:#101010;border:0} [data-testid="stForm"]{background:#131e2a;border:1px solid #304153;border-radius:16px;padding:16px} .ja-hero{background-size:cover;background-position:center;min-height:220px;border-radius:18px;padding:24px;display:flex;flex-direction:column;justify-content:center;border:1px solid #304153} .ja-kicker{color:#ff862c;font-size:12px;font-weight:800;letter-spacing:2px} .ja-title{font-size:clamp(24px,5vw,42px);font-weight:900;line-height:1.1;max-width:65%;color:white} .ja-sub{color:#d6e2ef;font-size:14px;max-width:65%} .ja-brand{font-size:25px;font-weight:900;line-height:1.1;color:white} .ja-card{background:#172330;border:1px solid #304153;border-radius:14px;padding:16px;margin:8px 0} [data-testid="stExpander"]{border:1px solid #304153;border-radius:12px} @media(max-width:600px){.block-container{padding-left:1rem;padding-right:1rem}.ja-hero{min-height:190px;padding:16px;background-position:65% center}.ja-title{max-width:70%}}\n</style>',unsafe_allow_html=True)
st.markdown('<style>[data-testid="stRadio"] label p,[data-testid="stWidgetLabel"] p,[data-testid="stMetricLabel"] p,[data-testid="stMetricValue"]{color:#f5f5f5!important}</style>',unsafe_allow_html=True)
st.markdown('<style>\n.stApp {background:radial-gradient(ellipse at 85% 0%,#182a3a 0%,#0b1017 48%);color:#f5f5f5} .block-container{max-width:1150px;padding-top:3rem} .ja-hero{min-height:280px;box-shadow:0 16px 40px #0005;margin-bottom:18px} .ja-title{letter-spacing:-1px} .ja-brand{font-size:32px;letter-spacing:-1px} .ja-card,[data-testid="stMetric"]{background:linear-gradient(135deg,#203141,#111b27);box-shadow:0 8px 24px #0003;border-radius:18px;padding:20px} [data-testid="stMetricValue"]{font-weight:800} [data-testid="stRadio"] [role="radiogroup"]{gap:8px;flex-wrap:wrap;padding:10px 0} [data-testid="stRadio"] label{background:#172330;border:1px solid #344657;border-radius:12px;padding:9px 12px} [data-testid="stRadio"] label:has(input:checked){border-color:#ff862c;background:#483020} [data-testid="stRadio"] label p{font-weight:700} .stButton button:hover{border-color:#ff862c;color:#ff862c} .ja-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:16px 0 24px} .ja-tile{background:linear-gradient(145deg,#223445,#111b27);border:1px solid #35485a;border-radius:18px;padding:18px;min-width:0;box-shadow:0 8px 20px #0004} .ja-icon{font-size:24px;color:#ff862c} .ja-label{color:#b6c7d8;font-size:11px;font-weight:800;letter-spacing:1px;text-transform:uppercase;margin-top:8px} .ja-value{color:white;font-size:clamp(22px,4vw,36px);font-weight:850;line-height:1.2;margin:8px 0;overflow-wrap:anywhere} .ja-detail{color:#aebed0;font-size:12px} .ja-activity{background:linear-gradient(110deg,#1b2a39,#121c28);border:1px solid #304153;border-radius:16px;padding:16px;margin:10px 0} .ja-activity h3{margin:4px 0 12px;font-size:18px} .ja-mini{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px} .ja-mini b{display:block;color:#fff;font-size:20px} .ja-track{background:#293746;border-radius:10px;height:9px;overflow:hidden;margin:8px 0 14px} .ja-fill{height:100%;border-radius:10px} .ja-ring{width:100px;height:100px;border-radius:50%;display:grid;place-items:center;margin:8px auto;background:conic-gradient(#ff862c var(--pct),#304153 0)} .ja-ring span{background:#172330;border-radius:50%;width:80px;height:80px;display:grid;place-items:center;color:white;font-weight:800;font-size:20px} @media(max-width:600px){.ja-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.ja-tile{padding:12px}.ja-hero{min-height:220px}.ja-brand{font-size:26px}.ja-mini b{font-size:17px}[data-testid="stRadio"] label{padding:6px 8px}}\n</style>',unsafe_allow_html=True)
st.markdown('<style>\n@import url(\'https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800;900&family=Barlow:wght@400;500;600;700;800;900&display=swap\');\n.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button {font-family: \'Barlow\', -apple-system, BlinkMacSystemFont, Arial, sans-serif;}\n.stApp p, .stApp label {font-weight:600;}\n[data-testid="stMarkdownContainer"] p, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] p, [data-testid="stSidebar"] label p {color:#dce6f0 !important;}\n.stApp h1,.stApp h2,.stApp h3,.ja-brand,.ja-title,.ja-value,.ja-ring span,.ja-mini b,[data-testid="stMetricValue"] {font-family:\'Barlow Condensed\',Impact,\'Arial Narrow\',sans-serif !important;font-weight:800 !important;}\n.stApp h1,.stApp h2,.stApp h3 {color:#fff;letter-spacing:.045em;text-transform:uppercase;}\n.ja-brand {font-size:clamp(34px,5vw,52px);font-weight:900!important;letter-spacing:.035em;}\n.ja-title {font-size:clamp(34px,5.5vw,62px);font-weight:900!important;letter-spacing:.015em;line-height:.98;}\n.ja-sub {color:#f0f5fa;font-weight:600;font-size:16px;margin-top:10px;}\n.ja-kicker,.ja-label {font-size:13px;font-weight:800;letter-spacing:1.5px;}\n.ja-label {color:#e2eaf2;}\n.ja-detail {color:#c9d7e5;font-size:14px;font-weight:600;}\n.ja-value {font-size:clamp(29px,4.5vw,49px);font-weight:900!important;line-height:1.05;}\n.ja-mini b {font-size:26px;}\n[data-testid="stMetricValue"] {font-size:42px;color:#fff!important;}\n[data-testid="stMetricLabel"] p {font-weight:800!important;color:#e2eaf2!important;}\n[data-testid="stRadio"] label p {font-size:15px;font-weight:800!important;color:#fff!important;}\n.stButton button,.stFormSubmitButton button,.stDownloadButton button {font-weight:800;letter-spacing:.04em;}\n.stButton button p,.stFormSubmitButton button p,.stDownloadButton button p {color:inherit!important;font-weight:800!important;}\n.stButton button[kind="primary"]:hover,.stFormSubmitButton button:hover {background:#ffad65;color:#101010;}\n[data-testid="stAlert"] p {color:inherit!important;}\n[data-testid="stExpander"] summary p {color:inherit!important;font-weight:700;}\n@media(max-width:600px){.ja-title{font-size:clamp(28px,8vw,42px)}.ja-brand{font-size:34px}.ja-label{font-size:11px;letter-spacing:.7px}.ja-value{font-size:clamp(25px,7vw,36px)}.ja-detail{font-size:12px}.ja-sub{font-size:14px}.ja-mini b{font-size:22px}}\n</style>',unsafe_allow_html=True)

st.markdown('<style>\n@property --sweep { syntax: \'<percentage>\'; inherits: false; initial-value: 0%; }\n@keyframes jaEnter {from{opacity:0;transform:translateY(12px) scale(.985)}to{opacity:1;transform:none}}\n@keyframes jaShine {0%,70%{transform:translateX(-180%) skewX(-25deg)}100%{transform:translateX(600%) skewX(-25deg)}}\n@keyframes jaFill {from{transform:scaleX(0)}to{transform:scaleX(1)}}\n@keyframes jaGauge {from{--sweep:0%}to{--sweep:var(--pct)}}\n.stApp{background:radial-gradient(ellipse at 85% 0%,#243c50 0%,transparent 42%),linear-gradient(145deg,#080d15,#101b29 65%,#080d15);}\n.ja-hero,.ja-tile,.ja-card,.ja-activity,[data-testid="stMetric"],[data-testid="stForm"]{position:relative;isolation:isolate;box-shadow:inset 0 1px 0 #ffffff20,0 5px 0 #070b12,0 15px 30px #0006;animation:jaEnter .48s ease-out both;}\n.ja-tile,.ja-card,.ja-activity,[data-testid="stMetric"]{background:linear-gradient(150deg,#2a4053 0%,#172634 36%,#0e1723 100%);border:1px solid #52687b;border-top-color:#8194a4;border-left:3px solid #ff862c;transition:transform .22s,box-shadow .22s;}\n.ja-tile:nth-child(2n){animation-delay:.06s}.ja-tile:nth-child(3n){animation-delay:.12s}\n.ja-hero{overflow:hidden;border:1px solid #607487;min-height:300px;box-shadow:0 8px 0 #080c12,0 24px 50px #0008;}\n.ja-hero:after{content:\'\';position:absolute;inset:0 auto 0 0;width:22%;background:linear-gradient(90deg,transparent,#ffffff18,transparent);pointer-events:none;animation:jaShine 9s ease-in-out infinite;}\n.ja-title,.ja-brand{text-shadow:0 3px 0 #0009,0 8px 22px #0009;}\n.ja-value{font-variant-numeric:tabular-nums;text-shadow:0 3px 0 #0008;}\n.ja-icon{filter:drop-shadow(0 0 7px #ff862c66)}\n.ja-ring{--sweep:var(--pct);background:conic-gradient(#ffb36b 0%,#ff862c var(--sweep),#304153 var(--sweep));animation:jaGauge 1.1s ease-out both;box-shadow:0 0 20px #ff862c30,inset 0 0 10px #0008;}\n.ja-ring span{box-shadow:inset 0 4px 10px #0008;background:linear-gradient(145deg,#24384b,#101925);}\n.ja-fill{transform-origin:left;animation:jaFill .9s ease-out both;box-shadow:0 0 12px #ff862c55;}\n.stButton button,.stFormSubmitButton button,.stDownloadButton button{box-shadow:0 4px 0 #080c12,0 8px 18px #0004;transition:transform .18s,box-shadow .18s;}\n.stButton button[kind="primary"],.stFormSubmitButton button{background:linear-gradient(120deg,#ff781e,#ffb46e);color:#101010;box-shadow:0 4px 0 #9a400c,0 8px 22px #ff862c25;}\n.stButton button:active,.stFormSubmitButton button:active{transform:translateY(3px);box-shadow:none;}\n[data-testid="stRadio"] label:has(input:checked){box-shadow:inset 0 0 15px #ff862c25,0 0 12px #ff862c22;}\n[data-testid="stAlert"]{animation:jaEnter .4s ease-out;}\n@media(hover:hover) and (pointer:fine){.ja-tile:hover,.ja-card:hover,.ja-activity:hover{transform:perspective(850px) rotateX(3deg) translateY(-4px);box-shadow:0 12px 30px #0009,0 0 18px #ff862c22;}}\n@media(max-width:600px){.ja-hero{min-height:220px}.ja-tile{padding:12px}.ja-grid{gap:12px}.ja-ring{width:88px;height:88px}.ja-ring span{width:70px;height:70px}}\n@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;}.ja-ring{--sweep:var(--pct)}}\n</style>',unsafe_allow_html=True)



_art=ROOT/"armor.jpg"
_art_uri="data:image/jpeg;base64,"+base64.b64encode(_art.read_bytes()).decode() if _art.exists() else ""
st.markdown("<style>"+'\n.stApp{background:#071019!important}.block-container{max-width:1450px;padding-top:2.6rem}\n.stApp:before{content:"";position:fixed;inset:0;background:linear-gradient(90deg,#07101988,#07101933),url("__ART__") right center/cover no-repeat;pointer-events:none;z-index:0}\n[data-testid="stMainBlockContainer"]{position:relative;z-index:1}\n.ja-brand,.ja-title{font-family:Impact,\'Barlow Condensed\',sans-serif!important;font-style:italic;font-weight:900!important;letter-spacing:.035em;background:linear-gradient(#fff 10%,#dce5ec 35%,#8294a5 49%,#f8fafc 54%,#b5c2cf 80%,#f6b16b);background-clip:text;-webkit-background-clip:text;color:transparent!important;text-shadow:none;filter:drop-shadow(0 4px 1px #000);}\n.ja-brand{font-size:clamp(38px,6vw,78px);border-bottom:2px solid #ff9a42;padding-bottom:12px;filter:drop-shadow(0 3px 3px #000)}\n.ja-hero{min-height:420px!important;background-size:cover!important;background-position:right center!important;border:1px solid #8c9baa;border-bottom:3px solid #ff963a;border-radius:4px 26px;box-shadow:0 0 32px #ff862c33,0 20px 40px #0009;padding:35px!important;justify-content:center;overflow:hidden}\n.ja-title{font-size:clamp(40px,6vw,85px);max-width:65%;line-height:1.05}.ja-kicker{color:#ffae5c!important;letter-spacing:3px;font-weight:900}.ja-sub{font-size:17px;color:#fff!important}\n.ja-warrior-word{display:block;color:#ff9b38;font-family:Impact,sans-serif;font-size:clamp(42px,7vw,100px);font-style:italic;line-height:1.05;text-shadow:0 0 18px #ff6b2688,0 4px #73330d;}\n[data-testid="stRadio"] [role="radiogroup"]{display:grid!important;grid-template-columns:repeat(9,minmax(0,1fr));gap:8px!important}\n[data-testid="stRadio"] label{min-width:0;justify-content:center;min-height:76px;background:linear-gradient(145deg,#354858,#0c1722 60%);border:1px solid #8a9bad;border-bottom:3px solid #ff862c;border-radius:3px 15px;box-shadow:0 5px 12px #000b;transform:skew(-5deg);padding:8px 3px!important}\n[data-testid="stRadio"] label>div:first-child{position:absolute;opacity:0;width:1px;height:1px;overflow:hidden}\n[data-testid="stRadio"] label p{font-size:clamp(12px,1.4vw,20px);text-transform:uppercase;font-weight:900!important;white-space:normal;text-align:center;transform:skew(5deg)}\n[data-testid="stRadio"] label:has(input:checked){background:linear-gradient(145deg,#ad470c,#3c1a08);border-color:#ffd19a;box-shadow:0 0 20px #ff862c99,inset 0 0 12px #ff862c55}\n[data-testid="stRadio"] label:focus-within{outline:2px solid white;outline-offset:2px}\n[data-testid="stForm"]{max-width:520px;background:linear-gradient(145deg,#182a3be8,#08121ce8);border:1px solid #9aa9b7;border-bottom:3px solid #ff862c;box-shadow:0 15px 40px #000a;backdrop-filter:blur(14px)}\n[data-testid="stTextInput"] input{background:#0b1622!important;color:white!important;border:1px solid #708496!important}\n.ja-armor{background:linear-gradient(135deg,#182a3bea,#08111bea);border:1px solid #aab5c2;border-left:3px solid #ff963a;padding:22px;border-radius:3px 20px;box-shadow:0 0 22px #ff862c33;margin:12px 0}.ja-armor b{color:#ffbd7c}.ja-armor p{border-bottom:1px solid #62788b55;padding:8px;margin:0}\n@keyframes emberRise{0%{transform:translateY(30px);opacity:0}25%{opacity:.8}100%{transform:translateY(-130px);opacity:0}}.ja-embers{position:absolute;inset:0;pointer-events:none;overflow:hidden}.ja-embers i{position:absolute;bottom:0;width:3px;height:3px;background:#ffb05a;border-radius:50%;box-shadow:0 0 10px 2px #ff792b;animation:emberRise 4s linear infinite}\n@media(max-width:900px){[data-testid="stRadio"] [role="radiogroup"]{grid-template-columns:repeat(3,minmax(0,1fr))}.ja-hero{min-height:340px!important;padding:20px!important}.ja-title{max-width:75%}.ja-brand{font-size:42px}}\n@media(max-width:600px){.ja-hero{background-position:72% center!important;min-height:320px!important}.ja-title{font-size:38px;max-width:78%}.ja-sub{max-width:75%}.ja-brand{font-size:36px}.ja-kicker{letter-spacing:1px}.ja-warrior-word{font-size:48px}}\n@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}\n'.replace("__ART__",_art_uri)+"</style>",unsafe_allow_html=True)

st.markdown('<style>\n.ja-hero{background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;backdrop-filter:none!important;}\n.ja-hero:before,.ja-hero:after{background:none!important;box-shadow:none!important;border:0!important;}\n.ja-hero .ja-sub,.ja-hero .ja-kicker{text-shadow:0 2px 6px #000,0 0 12px #000;}\n</style>',unsafe_allow_html=True)

st.markdown('<style>\n:root{--ja-gold:#ffb45e;--ja-edge:#8b6546;--ja-glass:rgba(9,20,31,.88)}\n.stApp [data-testid="stForm"],.stApp [data-testid="stExpander"]{background:linear-gradient(135deg,rgba(30,47,63,.94),rgba(6,14,23,.92))!important;border:1px solid #526577!important;border-left:3px solid #ff963d!important;border-radius:12px!important;box-shadow:0 12px 28px #0008,inset 0 1px #ffffff18;padding:1.2rem!important;backdrop-filter:blur(12px)}\n.stApp [data-baseweb="input"],.stApp [data-baseweb="textarea"],.stApp [data-baseweb="select"]>div{background:#0b1723!important;border:1px solid #526779!important;border-radius:7px!important;color:#fff!important;box-shadow:inset 0 3px 9px #0006}\n.stApp input,.stApp textarea,.stApp [data-baseweb="select"] span,.stApp [data-baseweb="select"] svg{color:#f4f8ff!important;background-color:transparent!important;caret-color:#ffad60}\n.stApp input::placeholder,.stApp textarea::placeholder{color:#9daec0!important}\n.stApp [data-testid="stWidgetLabel"] p{font-weight:800!important;letter-spacing:.09em;text-transform:uppercase;color:#e0eaf4!important;font-size:.85rem!important}\n.stApp [data-testid="stNumberInput"] button,.stApp [data-testid="stTextInput"] button{background:#233548!important;color:white!important}\n.stApp [data-testid="stFormSubmitButton"] button,.stApp [data-testid="stDownloadButton"] button{width:100%;background:linear-gradient(120deg,#ffb36b,#ed751e)!important;color:#10151d!important;font-weight:900!important;text-transform:uppercase;letter-spacing:.12em;border:1px solid #ffd09b!important;box-shadow:0 4px #8e400c,0 0 18px #ff862c30!important}\n.stApp [data-testid="stFormSubmitButton"] button p,.stApp [data-testid="stDownloadButton"] button p{color:#10151d!important;font-weight:900!important}\n.stApp h2,.stApp h3{font-family:\'Barlow Condensed\',Impact,sans-serif!important;font-weight:900!important;text-transform:uppercase;letter-spacing:.06em!important;color:#f4f7fa!important;text-shadow:0 3px 5px #000}\n.ja-section{margin:1.3rem 0 .5rem;padding:12px 16px;border-left:3px solid #ff963d;border-bottom:1px solid #ff963d55;background:linear-gradient(90deg,#203447e8,#101b2877);box-shadow:0 5px 14px #0005;color:#fff;font:900 25px \'Barlow Condensed\',Impact,sans-serif;letter-spacing:.06em;text-transform:uppercase}\n.ja-exercise{display:flex;align-items:center;gap:16px;padding:18px 14px;margin-top:20px;background:linear-gradient(110deg,#2c4054,#101b28);border:1px solid #5d7183;border-left:4px solid #ff963d;border-radius:8px;box-shadow:0 7px 15px #0006}.ja-index{font:900 36px \'Barlow Condensed\',Impact,sans-serif;color:#ffad60}.ja-exercise h3{margin:0!important;padding:0!important}.ja-exercise small{color:#ffd0a0;font-weight:700;letter-spacing:.07em}.ja-exercise p{margin:4px 0!important;color:#dbe8f5!important}\n.ja-guide{background:linear-gradient(120deg,#1c2e40ee,#0b1521ee);border-left:3px solid #ff963d;border-radius:8px;padding:18px;margin:10px 0;white-space:pre-wrap;color:#e8eff8;line-height:1.65;box-shadow:0 7px 18px #0006}\n.stApp [data-testid="stAlert"]{border:1px solid #6c8295;border-left:3px solid #ffad60;background:#142637ee!important;border-radius:8px}.stApp [data-testid="stAlert"] p{color:#f0f5ff!important}\n.stApp [data-testid="stDataFrame"]{border:1px solid #64788b;border-radius:10px;overflow:hidden;box-shadow:0 9px 24px #0008}.stApp [data-testid="stCheckbox"]{padding:9px;background:#17283acc;border-bottom:1px solid #455b70;border-radius:5px}.stApp [data-testid="stCaptionContainer"] p{color:#d3dfeb!important;text-shadow:0 1px 4px #000}\n@media(prefers-reduced-motion:no-preference){.ja-exercise,.ja-section,.ja-guide{animation:jaEnter .45s ease-out both}.ja-exercise:hover{border-color:#ffad60;box-shadow:0 0 18px #ff862c28}}\n@media(max-width:600px){.stApp [data-testid="stForm"]{padding:.65rem!important}.ja-exercise{gap:9px;padding:12px 9px}.ja-section{font-size:21px}.ja-hero{min-height:180px!important}}\n</style>',unsafe_allow_html=True)

def section(title):
    st.markdown(f'<div class="ja-section">{html.escape(title)}</div>',unsafe_allow_html=True)

st.markdown('<style>.ja-brand{display:flex;align-items:center;gap:.24em;background:none!important;color:#fff!important;}.ja-brand-text{background:linear-gradient(#fff 10%,#dce5ec 35%,#8294a5 49%,#f8fafc 54%,#b5c2cf 80%,#f6b16b);background-clip:text;-webkit-background-clip:text;-webkit-text-fill-color:transparent;}.ja-cross{width:.72em;height:.88em;flex:none;filter:drop-shadow(0 0 5px #ff862c88);}@media(max-width:600px){.ja-brand{font-size:clamp(24px,7.8vw,36px)!important;}}</style>',unsafe_allow_html=True)

st.markdown("""<style>
.ja-set-row{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:12px;margin:5px 0;background:linear-gradient(120deg,#233445,#101923);border-left:3px solid #ff942f;border-radius:6px;color:#e5edf5;font-variant-numeric:tabular-nums}.ja-set-row span:first-child{font-size:.75rem;color:#ffb46d;letter-spacing:.08em}.ja-set-row span:last-child{color:#86efac}.ja-set-row strong{font-size:1.15rem}.stApp [data-testid="stSelectbox"] [data-baseweb="select"]>div{min-height:52px;border:1px solid #8b6546;background:#152331;color:#fff;font-weight:800;border-radius:8px}.stApp [data-testid="stSelectbox"] label{letter-spacing:.07em;font-weight:800}
</style>""",unsafe_allow_html=True)
def esc(v): return html.escape(str(v))
def tile(icon,label,value,detail=''):
    return f'<div class="ja-tile"><div class="ja-icon">{esc(icon)}</div><div class="ja-label">{esc(label)}</div><div class="ja-value">{esc(value)}</div><div class="ja-detail">{esc(detail)}</div></div>'
def tiles(items):
    st.markdown('<div class="ja-grid">'+''.join(tile(*x) for x in items)+'</div>',unsafe_allow_html=True)
def ring(label,n,total):
    pct=max(0,min(100,100*n/total))
    return f'<div class="ja-tile"><div class="ja-label">{esc(label)}</div><div class="ja-ring" style="--pct:{pct:.2f}%"><span>{n}/{total}</span></div><div class="ja-detail">{pct:.0f}% complete</div></div>'
def pace_text(v):
    if v is None: return '—'
    sec=round(v*60)
    return f'{sec//60}:{sec%60:02d}'
def hero(kicker, title, subtitle):
    headline=esc(title)
    if title in ('JACKED ATHLETE','BUILT WITH PURPOSE.'):
        headline='BUILD A FAITH-BASED<span class="ja-warrior-word">WARRIOR</span>'
        kicker='EPHESIANS 6:10–18 / '+kicker
    embers=''.join(f'<i style="left:{(i*17)%100}%;animation-delay:{i*.37}s"></i>' for i in range(12))
    st.markdown(f'<div class="ja-hero"><div class="ja-embers">{embers}</div><div class="ja-kicker">{esc(kicker)}</div><div class="ja-title">{headline}</div><div class="ja-sub">{esc(subtitle)}</div></div>',unsafe_allow_html=True)
def go(page, day=None):
    st.session_state.page=page
    st.session_state.ja_scroll_top=True
    if day is not None: st.session_state.lift_day=day

if 'db_client' not in st.session_state:
    st.session_state.db_client=create_client(st.secrets['supabase']['url'],st.secrets['supabase']['key'])
db=st.session_state.db_client
if not st.session_state.get('signed_in'):
    st.markdown('<div class="ja-brand"><svg class="ja-cross" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 48" aria-hidden="true"><path d="M15 2H25V15H38V25H25V46H15V25H2V15H15Z" fill="#ffb36b" stroke="#fff0d5" stroke-width="1.5"/></svg><span class="ja-brand-text">JACKED ATHLETE</span></div><div class="ja-kicker">CHRIST FIRST / ARMOR OF GOD</div>',unsafe_allow_html=True)
    hero('CHRIST FIRST • TRAINING HQ','JACKED ATHLETE','Faith. Discipline. Relentless execution.')
    with st.form('login'):
        email=st.text_input('Email')
        password=st.text_input('Password',type='password')
        submit=st.form_submit_button('Sign in')
    if submit:
        try:
            result=db.auth.sign_in_with_password({'email':email,'password':password})
            if result.session and result.user:
                st.session_state.signed_in=True
                st.rerun()
        except Exception:
            st.error('Sign in failed. Check your credentials and try again.')
    st.stop()
if st.sidebar.button('Sign out'):
    try:
        db.auth.sign_out()
    finally:
        st.session_state.clear()
        st.rerun()
try:
    user=db.auth.get_user().user
    if not user:
        raise ValueError('No user')
except Exception:
    st.session_state.clear()
    st.error('Session unavailable. Reload to sign in again.')
    st.stop()
def table(name):
    return db.table(name)
def read(name, fields='*', filters=None, order=None):
    q=table(name).select(fields).eq('user_id',user.id)
    for k,v in (filters or {}).items():
        q=q.eq(k,v)
    if order:
        q=q.order(order,desc=True)
    return q.execute().data
def write(name, data, conflict=None):
    data=dict(data,user_id=user.id)
    q=table(name)
    return (q.upsert(data,on_conflict=conflict) if conflict else q.insert(data)).execute()
def garmin_dashboard():
    import requests
    from datetime import timedelta, datetime
    from zoneinfo import ZoneInfo
    hero('GARMIN / PERFORMANCE INTELLIGENCE','KNOW YOUR ENGINE.','Recovery, endurance and training activity.')
    # A personal API key belongs to one Garmin account, not every app user.
    owner = str(st.secrets['garmin'].get('owner_email','')).strip().lower()
    if not owner or (user.email or '').lower() != owner:
        st.warning('Garmin access requires the configured owner_email in Streamlit secrets.')
        return
    today = datetime.now(ZoneInfo('America/New_York')).date()
    d = st.date_input('Garmin report date', today, max_value=today)
    ds = str(d); start = str(d-timedelta(days=6))
    base = 'https://personal.connectapi.garmin.com'
    if st.button('Sync Garmin Data', type='primary'):
        st.session_state.pop('garmin_snapshot',None)
        try:
            r=requests.post(base+'/personalapitoken-service/personal-api/personal-api-key/token',headers={'Authorization':'ApiKey '+st.secrets['garmin']['api_key']},timeout=30)
            r.raise_for_status(); token=r.text.strip()
            if token.count('.') != 2: raise ValueError('Unexpected token format')
        except Exception:
            st.error('Garmin authentication failed. Check your API key and connection.'); return
        endpoints={
            'Sleep':('/sleep-service/sleep/dailySleep',{'date':ds}),
            'Heart Rate':('/wellness-service/wellness/dailyHeartRate',{'date':ds}),
            'HRV':('/hrv-service/hrv/'+ds,{}),
            'Body Battery':('/wellness-service/wellness/bodyBattery/reports/daily',{'startDate':ds,'endDate':ds,'chunks':24}),
            'VO2 Max':('/metrics-service/metrics/maxmet/daily/'+start+'/'+ds,{}),
            'Activities':('/activitylist-service/activities/search/activities',{'start':0,'limit':30})}
        data={}; errors={}
        with st.spinner('Retrieving Garmin reports...'):
            for name,(path,params) in endpoints.items():
                try:
                    r=requests.get(base+path,params=params,headers={'Authorization':'Bearer '+token},timeout=30)
                    if r.ok: data[name]=r.json()
                    else: errors[name]=f'HTTP {r.status_code}'
                except Exception: errors[name]='Request or response error'
        st.session_state.garmin_snapshot=(user.id,ds,data,errors)
    snap=st.session_state.get('garmin_snapshot')
    if not snap or snap[:2]!=(user.id,ds):
        st.info('Select a date and sync to view Garmin measurements.'); return
    _,_,data,errors=snap
    for name,error in errors.items(): st.warning(f'{name}: {error}')
    def obj(v): return v if isinstance(v,dict) else {}
    def num(v): return v if isinstance(v,(int,float)) and not isinstance(v,bool) else None
    def fmt(v,suffix=''): return f'{v:g}{suffix}' if num(v) is not None else 'Unavailable'
    sleep=obj(data.get('Sleep')); sleep=obj(sleep.get('dailySleepDTO',sleep))
    hr=obj(data.get('Heart Rate')); hrv=obj(obj(data.get('HRV')).get('hrvSummary'))
    battery=data.get('Body Battery'); battery=obj(battery[0]) if isinstance(battery,list) and battery else obj(battery)
    vo=data.get('VO2 Max'); candidates=[obj(obj(x).get('generic')) for x in vo] if isinstance(vo,list) else []
    candidates=[x for x in candidates if num(x.get('vo2MaxValue')) is not None]; latest=max(candidates,key=lambda x:x.get('calendarDate') or '',default={})
    seconds=num(sleep.get('sleepTimeSeconds'))
    tiles([
        ('☾','Sleep',f'{seconds/3600:.1f} h' if seconds is not None else 'No data','Reported sleep duration'),
        ('♥','Resting HR',fmt(hr.get('restingHeartRate'),' bpm'),'Daily measurement'),
        ('∿','Last night HRV',fmt(hrv.get('lastNightAvg'),' ms'),'Overnight measurement'),
        ('∿','7-day HRV',fmt(hrv.get('weeklyAvg'),' ms'),'Rolling average'),
        ('＋','Energy charged',fmt(battery.get('charged')),'Body Battery points'),
        ('−','Energy drained',fmt(battery.get('drained')),'Body Battery points'),
        ('↗','VO₂ Max',fmt(latest.get('vo2MaxValue')),'Recorded '+str(latest.get('calendarDate') or '—'))])
    section('Activity intelligence / Recent missions')
    activities=data.get('Activities'); activities=activities if isinstance(activities,list) else []
    rows=[]
    for x in activities:
        x=obj(x); distance=num(x.get('distance')); duration=num(x.get('duration')); kind=obj(x.get('activityType')).get('typeKey','')
        miles=distance/1609.344 if distance is not None else None
        pace=duration/60/miles if duration is not None and miles and 'running' in kind else None
        rows.append({'Date':x.get('startTimeLocal'),'Activity':x.get('activityName'),'Type':kind,'Miles':round(miles,2) if miles is not None else None,'Minutes':round(duration/60,1) if duration is not None else None,'Pace min/mi':round(pace,2) if pace is not None else None,'Avg HR':x.get('averageHR'),'Sets':x.get('totalSets'),'Reps':x.get('totalReps')})
    if rows:
        for row in rows[:8]:
            running='running' in row['Type']
            stats=[('Miles',row['Miles']),('Pace / mi',pace_text(row['Pace min/mi'])),('Avg BPM',row['Avg HR'])] if running else [('Minutes',row['Minutes']),('Sets',row['Sets']),('Reps',row['Reps'])]
            mini=''.join(f'<div class="ja-detail">{esc(k)}<b>{esc(v if v is not None else "—")}</b></div>' for k,v in stats)
            st.markdown(f'<div class="ja-activity"><div class="ja-kicker">{esc(row["Date"])} · {esc(row["Type"].replace("_"," "))}</div><h3>{esc(row["Activity"])}</h3><div class="ja-mini">{mini}</div></div>',unsafe_allow_html=True)
        with st.expander('All synced activities'):
            st.dataframe(rows,use_container_width=True)
        i=st.selectbox('Activity details',range(len(rows)),format_func=lambda i:f"{rows[i]['Date']} — {rows[i]['Activity']}")
        x=obj(activities[i]); zones=[num(x.get(f'hrTimeInZone_{j}')) for j in range(1,6)]
        if any(v is not None for v in zones):
            section('Heart rate zone analysis')
            total=sum(max(0,v) for v in zones if v is not None)
            for j,v in enumerate(zones):
                pct=100*max(0,v)/total if total and v is not None else 0
                color=['#8196ac','#56b8fa','#53d6a0','#ffad54','#ff6464'][j]
                label=f'{v/60:.1f} min · {pct:.0f}%' if v is not None else 'No data'
                st.markdown(f'<div class="ja-detail">ZONE {j+1} · {esc(label)}</div><div class="ja-track"><div class="ja-fill" style="width:{pct:.2f}%;background:{color}"></div></div>',unsafe_allow_html=True)
            st.caption('Zone durations assume seconds; percentages use the sum of reported zones.')
    else: st.info('No recent activities returned.')
    st.caption('Distance and duration conversions assume meters and seconds; compare against Garmin Connect. Missing measurements are not zero. Recent activities are independent of the report date. Garmin data is held in this session only; manual logs remain separate.')

st.markdown('<div class="ja-brand"><svg class="ja-cross" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 48" aria-hidden="true"><path d="M15 2H25V15H38V25H25V46H15V25H2V15H15Z" fill="#ffb36b" stroke="#fff0d5" stroke-width="1.5"/></svg><span class="ja-brand-text">JACKED ATHLETE</span></div><div class="ja-kicker">CHRIST FIRST / TRAINING HQ · V4</div>',unsafe_allow_html=True)
pages=['Dashboard','Lift','Running','Mobility & recovery','Faith','Strength records','Program guide','Garmin','Export']
if 'page' not in st.session_state: st.session_state.page='Dashboard'
# Native controls remain usable on mobile and require no new dependency.
# Navigation and audio share one browser component, so audio is triggered directly by a tap.
nav_component = components.declare_component('ja_navigation', path=str(ROOT / 'ja_navigation'))
event = nav_component(page=st.session_state.page, key='ja_audio_nav', default=None)
if isinstance(event, dict) and event.get('id') != st.session_state.get('ja_last_nav_event'):
    st.session_state.ja_last_nav_event = event.get('id')
    if event.get('page') in pages:
        st.session_state.page = event['page']
        st.session_state.ja_scroll_top = True
        st.rerun()
nav = st.session_state.page
if st.session_state.pop('ja_scroll_top',False):
    components.html("""<script>try{const d=parent.document;function top(){parent.scrollTo(0,0);for(const e of d.querySelectorAll('[data-testid=stMain], [data-testid=stAppViewContainer], section.main'))e.scrollTop=0;}top();requestAnimationFrame(top);setTimeout(top,250);}catch(e){}</script>""",height=0)
st.markdown('<div class="ja-screen-label">V4 SCREEN EDITION / '+esc(nav)+'</div><style>.ja-screen-label{font-size:11px;color:#ffad60;letter-spacing:2px;font-weight:800}</style>',unsafe_allow_html=True)
if nav != 'Dashboard':
    canvas = 'html body .stApp.stApp:before{display:none!important;background:none!important;content:none!important;} html body .stApp.stApp,html body [data-testid="stMain"]{background:#08090b!important;background-image:none!important;}'
    st.markdown('<style>'+canvas+"""
    .ja-hero{min-height:unset!important;padding:22px 0!important;margin-bottom:12px!important;}
    .ja-hero .ja-title,.ja-hero .ja-sub{max-width:100%!important;}
    .ja-embers{display:none!important;}
    [data-testid="stSelectbox"] [data-baseweb="select"] > div{background:#161a20!important;border:1px solid #68717c!important;border-radius:10px!important;min-height:52px;}
    .stButton button[kind="primary"]{background:linear-gradient(120deg,#ff862c,#ffb46e)!important;color:#111!important;}
    @media(max-width:600px){.ja-hero{min-height:unset!important;padding:16px 0!important;}.ja-title{font-size:clamp(28px,8vw,42px)!important;}}
    </style>""",unsafe_allow_html=True)

week=st.sidebar.slider('Training week',1,12,1)
sessions=[s for s in P['sessions'] if s['week']==week]
if nav=='Dashboard':
    hero(f"WEEK {week:02d} / {sessions[0]['phase']}", 'BUILT WITH PURPOSE.', 'Faith. Discipline. Relentless execution.')
    st.markdown('<div class="ja-armor"><div class="ja-kicker">EPHESIANS 6:10–18</div><h2>PUT ON THE ARMOR OF GOD</h2><p><b>Helmet of salvation</b> · v.17</p><p><b>Breastplate of righteousness</b> · v.14</p><p><b>Belt of truth</b> · v.14</p><p><b>Shield of faith</b> · v.16</p><p><b>Readiness from the gospel of peace</b> · v.15</p><p><b>Sword of the Spirit</b> · v.17</p><p><b>Prayer and perseverance</b> · v.18</p></div>',unsafe_allow_html=True)
    completed=read('workouts','week,day',{'done':True})
    done=len(completed); wd=sum(r['week']==week for r in completed)
    st.markdown('<div class="ja-grid">'+ring('Training progress',done,60)+ring('This week',wd,5)+tile('↗','5K mission','25:00','Target finish time')+'</div>',unsafe_allow_html=True)
    finished={r['day'] for r in completed if r['week']==week}
    pending=next((s for s in sessions if s['day'] not in finished),None)
    if pending:
        st.markdown(f'<div class="ja-card"><div class="ja-kicker">NEXT MISSION</div><h3>{html.escape(pending["day"])}</h3>{len(pending["exercises"])} exercises</div>',unsafe_allow_html=True)
        st.button('START WORKOUT',type='primary',use_container_width=True,on_click=go,args=('Lift',pending['day']))
    else: st.success('All sessions for this week are complete.')
    st.subheader('Strength mission')
    records=read('strength_records','lift,weight,reps')
    for lift in ['Bench','Squat','Deadlift']:
        vals=[r for r in records if r['lift']==lift]
        if vals:
            best=max(vals,key=lambda r:(r['weight'],r['reps']))
            st.write(f"**{lift}** · {best['weight']:g} lb × {best['reps']}")
            st.progress(min(1.0,best['weight']/405))
        else: st.caption(f'{lift} — no saved record yet')
    st.caption('Goal: 405 lb × 5. Bars compare weight only.')
    st.subheader('Endurance mission'); st.metric('5K target','25:00')
    st.subheader('Christ First'); st.info(sessions[0]['faith'])
    with st.expander('Weekly schedule'):
        for s in sessions: st.write(('✓ ' if s['day'] in finished else '○ ')+s['day'])
    st.caption('Run Monday, Wednesday and Saturday. Follow Garmin intensity; adjust leg work after hard runs.')
elif nav=='Lift':
    options=[s['day'] for s in sessions]
    if st.session_state.get('lift_day') not in options: st.session_state.lift_day=options[0]
    day=st.selectbox('Session',options,key='lift_day'); s=next(s for s in sessions if s['day']==day)
    hero(f'WEEK {week:02d} / TRAINING',day,'Execute every set with purpose.'); st.write(s['description']); st.info(s['faith'])
    old=read('workouts','date,done,logs,notes',{'week':week,'day':day}); old=tuple(old[0][k] for k in ['date','done','logs','notes']) if old else (str(date.today()),False,{},''); logs=old[2] or {}; key=f'{week}-{day}'
    labels={'CS':'Compound strength','CH':'Compound hypertrophy','IH':'Isolation hypertrophy','AP':'Athletic performance','MR':'Mobility / recovery'}
    rest_seconds={'CS':120,'CH':60,'IH':60,'AP':45,'MR':0}
    timer_key='rest-'+key
    def start_rest(exercise, seconds):
        st.session_state[timer_key]={'exercise':exercise,'seconds':seconds,'end':time.time()+seconds}
    def log_set(i, exercise, seconds):
        field=key+str(i)
        existing=st.session_state.get(field,'') or ''
        weight=st.session_state['weight-'+field]
        reps=st.session_state['reps-'+field]
        rpe=st.session_state['rpe-'+field]
        entry=f'{weight:g} × {reps}' + (f' @ {rpe:g}' if rpe else '')
        st.session_state[field]=(existing.rstrip()+'\n' if existing.strip() else '')+entry
        st.session_state.pop('rest-error-'+key,None)
        start_rest(exercise,seconds)
    timer=st.session_state.get(timer_key)
    if timer:
        remaining=max(0,timer['end']-time.time())
        timer_html="""<style>body{margin:0;font:700 15px system-ui;color:white}.panel{background:linear-gradient(145deg,#24384b,#101925);border:1px solid #8b9baa;border-bottom:3px solid #ff862c;border-radius:4px 18px;padding:15px;text-align:center}.clock{font-size:48px;font-weight:900;color:#ff862c;font-variant-numeric:tabular-nums}.track{height:7px;background:#344454;border-radius:8px;overflow:hidden}#bar{height:100%;background:#ff862c;transition:width .2s}</style><div class="panel"><div>TACTICAL REST / __EXERCISE__</div><div id="clock" class="clock" role="timer"></div><div class="track"><div id="bar"></div></div><div id="status">RECOVER FOR THE NEXT SET</div></div><script>const end=Date.now()+__REMAINING__*1000,total=__TOTAL__;function tick(){const n=Math.max(0,Math.ceil((end-Date.now())/1000));document.getElementById('clock').textContent=String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0');document.getElementById('bar').style.width=(100*n/Math.max(1,total))+'%';if(!n){document.getElementById('status').textContent='REST COMPLETE / READY';document.getElementById('clock').style.color='#86efac';}}tick();setInterval(tick,200);</script>"""
        components.html(timer_html.replace('__EXERCISE__',esc(timer['exercise'])).replace('__REMAINING__',str(remaining)).replace('__TOTAL__',str(timer['seconds'])),height=170)
        st.button('Skip / clear rest',key='clear-'+key,on_click=lambda:st.session_state.pop(timer_key,None))
    else:
        st.caption('AUTO REST • CS 2:00 / CH & IH 1:00 / AP 0:45')
    if st.session_state.get('rest-error-'+key): st.warning(st.session_state['rest-error-'+key])
    d=st.date_input('Date',date.fromisoformat(old[0]),key='date-'+key); new={}
    for i,e in enumerate(s['exercises']):
        seconds=rest_seconds[e['type']]; field=key+str(i)
        st.markdown(f'<div class="ja-exercise"><div class="ja-index">{i+1:02d}</div><div><small>{esc(labels[e["type"]])} · REST {seconds//60}:{seconds%60:02d}</small><h3>{esc(e["exercise"])}</h3><p>{esc(e["sets"])} SETS × {esc(e["reps"])} REPS · TARGET {esc(e["target"])}</p></div></div>',unsafe_allow_html=True)
        if field not in st.session_state: st.session_state[field]=str(logs.get(str(i),'') or '')
        with st.container(border=True):
            history=st.session_state[field]
            count=len([line for line in history.splitlines() if line.strip()])
            st.markdown(f'<div class="ja-kicker">SET {count+1:02d} / {esc(e["sets"])} · PERFORMANCE INPUT</div>',unsafe_allow_html=True)
            last=re.findall(r'(\d+(?:\.\d+)?)\s*[×xX]\s*(\d+)',history)
            weights=[n*2.5 for n in range(321)]
            default_weight=float(last[-1][0]) if last else 0.0
            if default_weight not in weights: weights=sorted(set(weights+[default_weight]))
            default_reps=int(last[-1][1]) if last else 1
            reps_options=list(range(1,max(50,default_reps)+1))
            # Button-only controls: no editable text or searchable dropdown.
            wk,rk,ek='weight-'+field,'reps-'+field,'rpe-'+field
            if wk not in st.session_state:
                target=re.search(r'(\d+(?:\.\d+)?)\s*lb',str(e['target']),re.I)
                st.session_state[wk]=default_weight if last else (float(target.group(1)) if target else 0.0)
            if rk not in st.session_state:
                target=re.search(r'\d+',str(e['reps']))
                st.session_state[rk]=default_reps if last else (int(target.group()) if target else 1)
            if ek not in st.session_state: st.session_state[ek]=0
            def adjust(k,delta,lo,hi):
                st.session_state[k]=max(lo,min(hi,st.session_state[k]+delta))
            def choose(k,value): st.session_state[k]=value
            st.markdown(f'<div class="ja-card"><div class="ja-kicker">WEIGHT / LB</div><div class="ja-value">{st.session_state[wk]:g}</div></div>',unsafe_allow_html=True)
            for col,delta in zip(st.columns(4),[-10,-2.5,2.5,10]):
                col.button(f'{delta:+g}',key=f'{wk}-{delta}',on_click=adjust,args=(wk,delta,0,800),use_container_width=True)
            with st.expander('Select weight from list'):
                for start in range(0,801,100):
                    if st.button(f'{start} lb',key=f'{wk}-jump-{start}',on_click=choose,args=(wk,float(start)),use_container_width=True): pass
            st.markdown(f'<div class="ja-card"><div class="ja-kicker">REPETITIONS</div><div class="ja-value">{st.session_state[rk]}</div></div>',unsafe_allow_html=True)
            for col,delta in zip(st.columns(2),[-1,1]):
                col.button(f'{delta:+d} REP',key=f'{rk}-{delta}',on_click=adjust,args=(rk,delta,1,50),use_container_width=True)
            st.caption('EFFORT / RPE (optional)')
            for col,value in zip(st.columns(4),[0,7,8,9]):
                col.button(('—' if not value else str(value))+(' ✓' if st.session_state[ek]==value else ''),key=f'{ek}-{value}',on_click=choose,args=(ek,value),use_container_width=True)
            for col,value in zip(st.columns(3),[5,6,10]):
                col.button(str(value)+(' ✓' if st.session_state[ek]==value else ''),key=f'{ek}-{value}',on_click=choose,args=(ek,value),use_container_width=True)
            st.button('LOG SET + START REST',key='log-'+field,on_click=log_set,args=(i,e['exercise'],seconds),use_container_width=True,type='primary')
            if history.strip():
                for j,line in enumerate(history.splitlines(),1):
                    if line.strip(): st.markdown(f'<div class="ja-set-row"><span>SET {j:02d}</span><strong>{esc(line)}</strong><span>✓</span></div>',unsafe_allow_html=True)
            with st.expander('Edit set history'):
                new[str(i)]=st.text_area('Recorded sets',key=field,height=100)
    notes=st.text_area('Session notes',old[3] or '',key='notes-'+key); done=st.checkbox('Session completed',bool(old[1]),key='done-'+key); save=st.button('Save workout',type='primary')
    if save:
        write('workouts',dict(week=week,day=day,date=str(d),done=done,logs=new,notes=notes),'user_id,week,day'); st.success('Workout saved')
    st.caption('Log sets to start rest; save workout to persist your entries. Take extra recovery if needed, especially before heavy or explosive sets.')
    st.write('\n'.join(line for line in s['notes'].splitlines() if not line.startswith('Rest:')))
elif nav=='Running':
    hero('ENDURANCE / ROAD TO SUB-25','BUILD YOUR ENGINE.','Running log and pace tracking.'); st.caption('Manual run log. Imported Garmin activities are available in the Garmin tab.')
    section('01 / Log your mission')
    with st.form('run'):
        d=st.date_input('Date'); miles=st.number_input('Miles',min_value=0.01,value=3.1); minutes=st.number_input('Elapsed minutes (decimal)',min_value=0.1,value=30.0); hr=st.number_input('Average HR (0 if unknown)',0,250,0); notes=st.text_area('Effort / notes'); save=st.form_submit_button('Save run')
    if save: write('runs',dict(date=str(d),miles=miles,minutes=minutes,hr=hr,notes=notes)); st.success('Run saved')
    section('02 / Running history')
    st.dataframe([{'Date':d,'Miles':m,'Minutes':t,'Pace min/mi':round(t/m,2),'HR':h or None,'Notes':n} for d,m,t,h,n in [tuple(x[k] for k in ['date','miles','minutes','hr','notes']) for x in read('runs','date,miles,minutes,hr,notes',order='date')]],use_container_width=True)
elif nav=='Mobility & recovery':
    hero('RECOVERY / DAILY MOBILITY','RESET. REBUILD.','Your daily ten-minute mobility mission.'); d=st.date_input('Recovery date'); old=read('recovery','checks,notes',{'date':str(d)}); old=(old[0]['checks'],old[0]['notes']) if old else ([], ''); previous=old[0] or []; moves=['Ankle knee-to-wall / 1 min','90/90 hip switches / 2 min','Adductor rock-back / 1 min','Half-kneeling hip flexor / 1 min','Cat-cow / 1 min','Open book / 1 min','Wall slides / 1 min','Wrist circles / 1 min','Supported deep squat / 1 min']
    tiles([('✓','Mobility completed',f'{len(previous)}/{len(moves)}','Saved daily checklist'),('◷','Daily mission','10 MIN','Mobility and recovery')])
    section('01 / Recovery protocol')
    with st.form('recovery-'+str(d)):
        checks=[m for m in moves if st.checkbox(m,m in previous)]; notes=st.text_area('Sleep, soreness, range of motion and reflection',old[1]); save=st.form_submit_button('Save recovery')
    if save: write('recovery',dict(date=str(d),checks=checks,notes=notes),'user_id,date'); st.success('Recovery saved')
    for p in P['recovery'][1:]: st.markdown(p.strip())
elif nav=='Faith':
    hero('CHRIST FIRST / FAITH','PURPOSE OVER PERFORMANCE.','Train with discipline. Walk in faith.')
    st.markdown('<div class="ja-armor"><div class="ja-kicker">EPHESIANS 6:10–18</div><h2>PUT ON THE ARMOR OF GOD</h2><p><b>Helmet of salvation</b> · v.17</p><p><b>Breastplate of righteousness</b> · v.14</p><p><b>Belt of truth</b> · v.14</p><p><b>Shield of faith</b> · v.16</p><p><b>Readiness from the gospel of peace</b> · v.15</p><p><b>Sword of the Spirit</b> · v.17</p><p><b>Prayer and perseverance</b> · v.18</p></div>',unsafe_allow_html=True)
    section('Weekly spiritual mission'); st.info(sessions[0]['faith']); st.markdown(P['recovery'][0].strip()); st.caption('Weekly reflection can be recorded in Mobility & recovery.')
elif nav=='Strength records':
    hero('STRENGTH / ROAD TO 405','EARN EVERY REP.','Bench. Squat. Deadlift.')
    st.caption('Starting performances: bench 365 × 2; squat 315 × 5; deadlift 385 × 2. Estimated maxes are not tested maxes.')
    section('01 / Record your strength')
    with st.form('pr'):
        d=st.date_input('Date'); lift=st.selectbox('Lift',['Bench','Squat','Deadlift']); weight=st.selectbox('Weight (lb)',[n*2.5 for n in range(1,321)],index=53,format_func=lambda w:f'{w:g} lb'); reps=st.selectbox('Reps',list(range(1,51)),index=2); save=st.form_submit_button('Save lift')
    if save: write('strength_records',dict(date=str(d),lift=lift,weight=weight,reps=reps)); st.success('Lift saved')
    rows=[{'Date':d,'Lift':l,'Weight':w,'Reps':r,'Estimated 1RM':round(w*(1+r/30),1) if r>1 else w} for d,l,w,r in [tuple(x[k] for k in ['date','lift','weight','reps']) for x in reversed(read('strength_records','date,lift,weight,reps',order='date'))]]; section('02 / Strength history'); st.dataframe(rows,use_container_width=True)
    for l in ['Bench','Squat','Deadlift']:
        vals=[r['Estimated 1RM'] for r in rows if r['Lift']==l]; st.write(l)
        if vals: st.line_chart(vals)
elif nav=='Garmin':
    garmin_dashboard()
elif nav=='Program guide':
    hero('FIELD MANUAL / TRAINING DOCTRINE','MASTER YOUR CRAFT.','Your guide to purposeful training.')
    for i,p in enumerate(P['overview'],1):
        section(f'FIELD MANUAL / {i:02d}')
        with st.container(border=True): st.markdown(p.strip())
else:
    hero('DATA / PERSONAL ARCHIVE','OWN YOUR PROGRESS.','Export your personal logs. Keep backups private.')
    section('Secure personal exports')
    for name, fields in {'workouts':'week,day,date,done,logs,notes','runs':'date,miles,minutes,hr,notes','recovery':'date,checks,notes','strength_records':'date,lift,weight,reps'}.items():
        out=io.StringIO()
        writer=csv.DictWriter(out,fieldnames=fields.split(','))
        writer.writeheader()
        for row in read(name,fields):
            writer.writerow({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in row.items()})
        st.download_button('Download '+name,out.getvalue(),name+'.csv','text/csv')
