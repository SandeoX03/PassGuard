"""PassGuard: password checks and command-line tool."""
import hashlib
import math
import re
import secrets
import sys
from getpass import getpass
from pathlib import Path

import requests

PATTERNS = ["password", "qwerty", "123", "admin", "letmein",
            "welcome", "iloveyou", "ilove", "abc"]

WORD_FILE = Path(__file__).with_name("common.txt")
COMMON_WORDS = set()
if WORD_FILE.exists():
    COMMON_WORDS = set(WORD_FILE.read_text(encoding="utf-8", errors="ignore").lower().split())


LIST_PATH = Path(__file__).with_name("words.txt")


def load_words(path=LIST_PATH):
    """Read one word per line; the EFF list has a dice number before each word."""
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return sorted({line.split()[-1] for line in lines if line.strip()})


def make_passphrase(words, count=6):
    """Pick words with a cryptographically secure random generator."""
    if len(words) < 1000:
        raise ValueError("Word list is missing or too small")
    return "-".join(secrets.choice(words) for _ in range(count))


def breach_count(password):
    """Return the breach count, or None if the check could not be done."""
    digest = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]
    try:
        response = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}",
            headers={"Add-Padding": "true", "User-Agent": "PassGuard-student-project"},
            timeout=5)
        response.raise_for_status()
        for line in response.text.splitlines():
            found, count = line.split(":")
            if found == suffix:
                return int(count)
    except (requests.RequestException, ValueError):
        return None
    return 0


def check(password):
    """Analyse a password locally."""
    length = len(password)
    lower = any(c.islower() for c in password)
    upper = any(c.isupper() for c in password)
    digit = any(c.isdigit() for c in password)
    symbol = any(not c.isalnum() for c in password)
    rules = [("At least 12 characters", length >= 12),
             ("A lowercase letter", lower), ("An uppercase letter", upper),
             ("A digit", digit), ("A symbol", symbol)]
    score = sum(passed for _, passed in rules)
    pool = 26 * lower + 26 * upper + 10 * digit + 32 * symbol
    entropy = length * math.log2(pool) if pool else 0

    text = password.lower()
    warnings, rest = [], text
    for pattern in PATTERNS:
        if pattern in text:
            warnings.append(f"Contains a common pattern: {pattern}")
            rest = rest.replace(pattern, "")
    if re.search(r"(.)\1\1", password):
        warnings.append("Repeats the same character 3 or more times")
    common = bool(text) and (text in COMMON_WORDS
                             or text.rstrip("0123456789!@#$%") in COMMON_WORDS)
    if common:
        warnings.append("Based on a very common password")

    # A long passphrase can be strong without digits or capitals.
    words = {w for w in re.split(r"[- ]", text) if len(w) >= 3 and w.isalpha()}
    passphrase = length >= 20 and len(words) >= 4

    # A pattern is serious when little else is left without it.
    if common or length < 12 or score <= 2 or len(rest) < 8:
        rating = "Weak"
    elif warnings or (score <= 4 and not passphrase):
        rating = "Medium"
    else:
        rating = "Strong"
    return rules, score, entropy, warnings, rating


def main():
    if "--generate" in sys.argv:
        try:
            print(make_passphrase(load_words()))
        except ValueError as error:
            print(error)
        return
    password = getpass("Enter a password: ")
    if not password:
        print("No password entered.")
        return
    rules, score, entropy, warnings, rating = check(password)
    count = breach_count(password)
    if count:
        rating = "Weak"
    print(f"Rating: {rating} ({score}/5 rules, about {entropy:.0f} bits at most)")
    if not COMMON_WORDS:
        print("- common.txt missing: word list check is off")
    for name, passed in rules:
        if not passed:
            print("- Add:", name.lower())
    for warning in warnings:
        print("-", warning)
    if count is None:
        print("- Breach check unavailable")
    elif count:
        print(f"- Found {count:,} times in known breaches. Don't use it.")
    else:
        print("- Not found in known breaches")


if __name__ == "__main__":
    main()