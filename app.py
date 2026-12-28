import hashlib
import math
import re
from pathlib import Path

import requests
import streamlit as st

st.set_page_config(page_title="PassGuard", page_icon="🔐", layout="wide")

COMMON = ["password", "qwerty", "123", "admin", "letmein",
          "welcome", "iloveyou", "ilove", "abc"]

LIST_FILE = Path(__file__).with_name("common.txt")
LEAKED = set()
if LIST_FILE.exists():
    LEAKED = set(LIST_FILE.read_text(encoding="utf-8", errors="ignore").lower().split())


def breach_count(password):
    """Send only the first 5 characters of the SHA-1 hash, never the password."""
    digest = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]
    try:
        response = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}", timeout=5)
        response.raise_for_status()
    except requests.RequestException:
        return None
    for line in response.text.splitlines():
        found, count = line.split(":")
        if found == suffix:
            return int(count)
    return 0


def check(password):
    length = len(password)
    lower = any(c.islower() for c in password)
    upper = any(c.isupper() for c in password)
    digit = any(c.isdigit() for c in password)
    symbol = any(not c.isalnum() for c in password)

    rules = [
        ("At least 12 characters", length >= 12),
        ("A lowercase letter", lower),
        ("An uppercase letter", upper),
        ("A digit", digit),
        ("A symbol", symbol),
    ]
    score = sum(passed for _, passed in rules)

    pool = 26 * lower + 26 * upper + 10 * digit + 32 * symbol
    entropy = length * math.log2(pool) if pool else 0

    warnings = [f"Contains a common pattern: {word}"
                for word in COMMON if word in password.lower()]
    if re.search(r"(.)\1\1", password):
        warnings.append("Repeats the same character 3 or more times")

    base = password.lower().rstrip("0123456789!@#$%")
    if password.lower() in LEAKED or base in LEAKED:
        warnings.append("Based on a very common password")

    if warnings or length < 12 or score <= 2:
        rating = "Weak"
    elif score <= 4:
        rating = "Medium"
    else:
        rating = "Strong"
    return rules, score, entropy, warnings, rating


st.markdown("""
<style>
.stApp {background: #0f1b2d; color: #e8eef7;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 960px; padding-top: 3rem;}
.stApp h1, .stApp h3, .stApp label p {color: #e8eef7;}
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


if not LEAKED:
    st.warning("common.txt is missing or empty, so the word list check is off.")

password = st.text_input("Password to check", type="password",
                         placeholder="Type a made-up password, then press Enter")

RED, AMBER, GREEN = "#f87171", "#fbbf24", "#34d399"

if password:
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

st.caption("Your password is not saved. The breach check sends only part of its hash. "
           "A strong rating is not a guarantee of safety.")