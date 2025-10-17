# =============================================================================
# AI Party Hub (Fun Streamlit Games) — 2025
# =============================================================================
# 3 Mini-Games:
#   1) Emoji Guessr: Guess item from emoji hint (movies/songs/countries).
#   2) Roast or Toast: Playful roasts/compliments with tone control.
#   3) Story Spinner: Turn a prompt into a tiny 3-scene story & storyboard.
#
# Notes:
# - لا يعتمد على أي API خارجي. "ذكاء" خفيف عبر قوالب + تشابه نصي.
# - جاهز للترقية: ضع مكان الدوال المولِّدة اتصالك بـ OpenAI/HF لاحقًا.
# - تصميم بسيط حديث + تعليقات توضيحية على كل جزء.
# =============================================================================

import streamlit as st
import random
import re
from typing import List, Tuple

# حاول استعمال Levenshtein للتشابه (أدق)، وإلا نستخدم تشابه بسيط
try:
    from Levenshtein import ratio as levenshtein_ratio
except Exception:
    levenshtein_ratio = None

# -----------------------------------------------------------------------------
# 1) Page Config
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Party Hub 🎉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2) Theme CSS — خفيف مع لمسة زجاجية
# -----------------------------------------------------------------------------
BASE_CSS = """
<style>
:root{
  --bg:#0b0f19; --panel:#0f172a; --card:rgba(255,255,255,.06);
  --bd:rgba(255,255,255,.12); --txt:#e5e9f0; --acc1:#22d3ee; --acc2:#60a5fa;
}
.stApp{
  background: radial-gradient(1200px 700px at 15% -10%, #111827 10%, var(--bg) 45%, #000 100%) fixed!important;
  color: var(--txt)!important; font-family:'Inter',system-ui,Segoe UI,Roboto,Arial;
}
.block-container{padding-top:16px; padding-bottom:18px;}
.card{background:var(--card); border:1px solid var(--bd); border-radius:16px; padding:16px; box-shadow:0 16px 40px rgba(0,0,0,.25)}
.h1{font-size:2.2rem; font-weight:900; letter-spacing:.18em; text-align:center;
    background: linear-gradient(90deg,var(--acc1),var(--acc2));
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;}
.sub{color:#9cc9ff; text-align:center; font-weight:800; margin-top:-8px;}
.badge{display:inline-block; padding:6px 10px; border-radius:999px; border:1px solid var(--bd);
       background:rgba(255,255,255,.06); font-weight:800; color:#9cc9ff;}
.stButton>button{background:linear-gradient(90deg,var(--acc1),var(--acc2)); color:#08111f!important;
       border:none; border-radius:10px!important; font-weight:900; box-shadow:0 10px 26px #06b6d433}
.stButton>button:hover{transform:translateY(-1px) scale(1.02)}
input,textarea,.stTextArea textarea{border-radius:10px!important; background:#0b1220!important; color:#e5e9f0!important; border:1.6px solid #23314b}
input:focus,textarea:focus{border:2px solid var(--acc1)!important; background:#0f172a!important}
.kpill{display:inline-block; padding:6px 10px; border-radius:999px; border:1px dashed var(--bd); font-weight:800; opacity:.9;}
</style>
"""
st.markdown(BASE_CSS, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3) Helper: نص نظيف + تشابه بسيط عند عدم وجود Levenshtein
# -----------------------------------------------------------------------------
def normalize(s: str) -> str:
    """تنظيف نص للمقارنة."""
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9\u0600-\u06FF\s]", "", s)  # ابقِ حروف/أرقام/عربي
    s = re.sub(r"\s+", " ", s)
    return s

def simple_similarity(a: str, b: str) -> float:
    """تشابه بسيط يعتمد على تقاطع الكلمات عند عدم توفر Levenshtein."""
    A = set(normalize(a).split())
    B = set(normalize(b).split())
    if not A or not B: 
        return 0.0
    return len(A & B) / len(A | B)

def similarity(a: str, b: str) -> float:
    """اختيار أفضل متاح: Levenshtein أو بسيط."""
    if levenshtein_ratio:
        return levenshtein_ratio(normalize(a), normalize(b))
    return simple_similarity(a, b)

# -----------------------------------------------------------------------------
# 4) Data: بنك إيموجي بسيط (قابل للتوسعة)
# -----------------------------------------------------------------------------
EMOJI_BANK = {
    "movies": [
        ("Titanic", "🚢🧊💑🌊"),
        ("The Lion King", "🦁👑🌅"),
        ("The Matrix", "🕶️💊💚"),
        ("Jurassic Park", "🦖🌴😱"),
        ("La La Land", "💃🎹🌙✨"),
        ("Inception", "🛏️💤🌀🧠"),
    ],
    "songs": [
        ("Shape of You", "👤🫵❤️‍🔥"),
        ("Despacito", "🐢⏳🔥💃"),
        ("Hello", "📞👋😢"),
        ("Bad Guy", "😈🕶️"),
        ("Blinding Lights", "😵‍💫💡🌃"),
    ],
    "countries": [
        ("Egypt", "🛕🐫🌞"),
        ("Turkey", "🦃🌙⭐️🍽️"),  # :) للتشويق
        ("Brazil", "🏖️⚽️🌴"),
        ("Japan", "⛩️🍣🎌"),
        ("France", "🗼🥖🍷"),
    ]
}

# -----------------------------------------------------------------------------
# 5) Generators: Roast/Toast/Story
# -----------------------------------------------------------------------------
ROAST_TEMPLATES = [
    "يا {name}, حتى الـ Wi-Fi بيهرب لما يشوف أفكارك 😂",
    "{name}، انت نسخة تجريبية لسه ما نزلها التحديث!",
    "لو كان التأجيل بطولة، {name} عنده ذهبية كل سنة 🥇",
    "أجوبتك مستوحاة من زر الـ Snooze 😴 يا {name}",
]
TOAST_TEMPLATES = [
    "{name} أسلوبك دايمًا مميز 👏",
    "يا {name}، حضورك يضبط المود فورًا ✨",
    "{name} روح إيجابية تمشي على الأرض 🌟",
    "إبداعك يلهمنا يا {name} — استمر! 🚀",
]

def generate_roast_or_toast(name: str, mode: str, spice: int) -> str:
    """
    مولّد “Roast/Toast” بسيط:
    - mode: 'Roast' أو 'Toast'
    - spice: 1..5 (يؤثر بإضافة ذيل/لهجة)
    """
    name = name or "Legend"
    base = random.choice(ROAST_TEMPLATES if mode == "Roast" else TOAST_TEMPLATES)
    out = base.format(name=name)
    tails = {
        "Roast": [" ما تزعل 😂", " بمزح معك 🙈", " لا تاخدها بجد 😅", " كوميديّا بس 🤡"],
        "Toast": [" واصل يا بطل 💪", " فخورين فيك 🙌", " دايمًا للأفضل 🌈", " الله عليك! 🔥"]
    }
    out += " " + " ".join(random.sample(tails[mode], k=min(spice, len(tails[mode]))))
    return out

def generate_story(prompt: str) -> Tuple[str, List[str]]:
    """
    توليد قصة قصيرة من 3 مشاهد مع Storyboard نصّي.
    - هنا مجرد قوالب —بدّلها لاحقًا باستدعاء نموذج نصّي فعلي.
    """
    p = prompt.strip() or "مغامرة لذيذة في سوق شعبي"
    title = f"حكاية: {p[:25]}..."
    scenes = [
        f"المشهد 1 — البداية: {p}، بطلنا يكتشف شيئًا غير مألوف ✨",
        f"المشهد 2 — العقدة: عقبة/لغز مفاجئ، وقرار صعب! 🤔",
        f"المشهد 3 — الحل: فكرة مبتكرة ونهاية لطيفة 🎉",
    ]
    return title, scenes

# -----------------------------------------------------------------------------
# 6) Header
# -----------------------------------------------------------------------------
st.markdown("<div class='h1'>AI Party Hub</div>", unsafe_allow_html=True)
st.markdown("<div class='sub'>Games • Laughs • Tiny Stories</div>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center;margin:6px 0;'><span class='badge'>No external APIs — plug in your LLM later</span></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 7) Tabs
# -----------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["🎯 Emoji Guessr", "🔥 Roast or 🥂 Toast", "📖 Story Spinner"])

# =============================================================================
# TAB 1 — Emoji Guessr
# =============================================================================
with tab1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    # اختيار بنك الأسئلة
    cat = st.radio("Choose a category", ["movies", "songs", "countries"], horizontal=True, index=0)
    bank = EMOJI_BANK[cat]

    # اختيار عشوائي / ثابت
    if "eg_idx" not in st.session_state:
        st.session_state.eg_idx = 0

    ctop1, ctop2 = st.columns([1, 1])
    if ctop1.button("🎲 New Random"):
        st.session_state.eg_idx = random.randint(0, len(bank)-1)
    if ctop2.button("➡️ Next"):
        st.session_state.eg_idx = (st.session_state.eg_idx + 1) % len(bank)

    answer, hint = bank[st.session_state.eg_idx]
    st.markdown(f"<div class='kpill'>Hint: {hint}</div>", unsafe_allow_html=True)

    guess = st.text_input("Your guess")
    if st.button("Check"):
        score = similarity(guess, answer)
        msg = f"✅ Correct! “{answer}” — score: {score:.2f}" if score >= 0.75 else f"❌ Not quite. Target was “{answer}” — score: {score:.2f}"
        st.info(msg)

    st.markdown("</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 2 — Roast / Toast
# =============================================================================
with tab2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    mode = st.radio("Mode", ["Roast", "Toast"], horizontal=True)
    spice = st.slider("Spice level", 1, 5, 2, help="Higher = more sauce 😅")
    name = st.text_input("Name (optional)", placeholder="Karim / Your friend")

    # توليد دفعة
    if st.button("Generate line"):
        line = generate_roast_or_toast(name, mode, spice)
        st.success(line)

    # توليد 5 دفعات مرة واحدة
    if st.button("Generate 5 lines"):
        lines = [generate_roast_or_toast(name, mode, spice) for _ in range(5)]
        st.code("\n".join(lines), language="text")

    st.markdown("</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 3 — Story Spinner
# =============================================================================
with tab3:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    prompt = st.text_area("Give me a seed (topic/characters/setting)", height=120,
                          placeholder="طفل يضيع في متاهة مكتبة قديمة ويجد كتابًا سحريًا...")
    title, scenes = generate_story(prompt)

    c1, c2 = st.columns([1,1])
    if c1.button("🎬 Spin my story"):
        st.subheader(title)
        for s in scenes:
            st.write("- " + s)

        # Storyboard نصّي (مكان مناسب لاحقًا لوضع صور AI)
        st.markdown("##### Storyboard (text placeholders)")
        story_panels = [f"Panel {i+1}: [{scene}]" for i, scene in enumerate(scenes)]
        st.code("\n".join(story_panels), language="text")

    # حفظ القصة كنص
    if c2.button("⬇️ Export last story"):
        content = title + "\n\n" + "\n".join(scenes)
        st.download_button("Download story.txt", data=content.encode("utf-8"),
                           file_name="story.txt", mime="text/plain", key="dl-story")

    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 8) Footer
# -----------------------------------------------------------------------------
st.markdown("<div style='text-align:center;margin:16px 0;opacity:.9;'>✦ Have fun • Extend with your favorite LLM later ✦</div>", unsafe_allow_html=True)
