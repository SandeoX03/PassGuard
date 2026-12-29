import streamlit as st

from passguard import COMMON_WORDS, breach_count, check, load_words, make_passphrase

st.set_page_config(page_title="PassGuard", page_icon="🔐", layout="wide")

st.markdown("""
<style>
.stApp {background: #0f1b2d; color: #e8eef7;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 960px; padding-top: 3rem;}
.stApp h1, .stApp h3, .stApp label p, .stApp [data-testid='stCaptionContainer'] {color: #e8eef7;}
.hero {background: linear-gradient(120deg, #1d4ed8, #0f766e); padding: 28px 32px;
       border-radius: 16px; margin-bottom: 20px;}
.hero h1 {margin: 0; padding: 0; color: white;}
.hero p {margin: 6px 0 0; color: #e0f2fe;}
.meter {display: flex; gap: 8px; margin: 10px 0 18px;}
.meter div {flex: 1; height: 12px; border-radius: 6px; background: #2b3b55;}
.tile {background: #182741; border-radius: 12px; padding: 14px 18px; margin-bottom: 12px;}
.tile b {display: block; font-size: 1.8rem;}
.row {background: #182741; border-radius: 10px; padding: 10px 14px; margin-bottom: 8px;
      border-left: 5px solid;}
</style>
<div class="hero"><h1>🔐 PassGuard</h1>
<p>Test a password against strength rules, common patterns and known breaches.</p></div>
""", unsafe_allow_html=True)


def box(text, color):
    st.markdown(f'<div class="row" style="border-color:{color}">{text}</div>',
                unsafe_allow_html=True)


if not COMMON_WORDS:
    st.warning("common.txt is missing or empty, so the word list check is off.")

with st.form("checker"):
    password = st.text_input("Password to check", type="password",
                             placeholder="Type a made-up password")
    submitted = st.form_submit_button("Check password")
st.caption("Checked by this app. Only 5 characters of its hash go to Have I Been Pwned.")
if submitted and not password:
    st.info("Enter a password first.")

RED, AMBER, GREEN = "#f87171", "#fbbf24", "#34d399"

if submitted and password:
    rules, score, entropy, warnings, rating = check(password)
    count = breach_count(password)
    if count:
        rating = "Weak"
    color, filled = {"Weak": (RED, 1), "Medium": (AMBER, 2), "Strong": (GREEN, 3)}[rating]

    bars = "".join(f'<div style="background:{color}"></div>' if i < filled else "<div></div>"
                   for i in range(3))
    st.markdown(f'<h3 style="color:{color}">{rating} password</h3>'
                f'<div class="meter">{bars}</div>', unsafe_allow_html=True)

    for col, label, value in zip(st.columns(3),
                                 ["Length", "Rules passed", "Entropy (upper estimate)"],
                                 [len(password), f"{score}/5", f"{entropy:.0f} bits"]):
        col.markdown(f'<div class="tile">{label}<b>{value}</b></div>', unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Security findings")
        for warning in warnings:
            box(warning, AMBER)
        if count is None:
            box("Breach check unavailable. This rating does not include it.", AMBER)
        elif count:
            box(f"Found {count:,} times in known breaches. Don't use it.", RED)
        else:
            box("Not found in known breaches.", GREEN)
    with right:
        st.subheader("Checklist")
        for name, passed in rules:
            box(("✓ " if passed else "✗ ") + name, GREEN if passed else RED)

st.divider()
st.subheader("Passphrase generator")
size = st.slider("Number of words", 5, 8, 6)
if st.button("Generate passphrase"):
    try:
        st.code(make_passphrase(load_words(), size), language=None)
    except ValueError as error:
        st.warning(f"{error}. Add words.txt to the app folder.")

st.caption("Your password is not saved. The breach check sends only part of its hash. "
           "A strong rating is not a guarantee of safety.")