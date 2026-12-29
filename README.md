# 🔐 PassGuard

A password security checker and passphrase generator built with Python and Streamlit, with both a web page and a command-line tool.

## ⚖️ Legal and Ethical Use

PassGuard is an educational, defensive project. Only test passwords you own or have permission to test, and only test systems you own or have written permission to test. Do not use it to check other people's passwords without consent. Use made-up passwords for demos.

## ✨ Features

- Strength rating (Weak, Medium, Strong) with a rules checklist
- Common password, pattern and repeated character detection
- Entropy estimate
- Breach check using Have I Been Pwned
- Passphrase generator using Python's `secrets` module

## 🚀 Installation and Usage

```bash
git clone https://github.com/SandeoX03/PassGuard
cd PassGuard
python -m pip install -r requirements.txt
```

| Task | Command |
|---|---|
| Web app | `python -m streamlit run app.py` |
| Check a password in the terminal | `python passguard.py` |
| Generate a passphrase | `python passguard.py --generate` |
| Run the tests | `python -m pytest -v` |

## 🔒 Privacy and k-Anonymity

```text
password → SHA-1 hash (on the computer running PassGuard)
             ↓ send only the first 5 characters
Have I Been Pwned → returns many matching hash endings
             ↓
PassGuard looks for your ending in that list
```

- The password and its full hash are not sent to Have I Been Pwned.
- PassGuard does not save or log passwords.
- In a hosted web version, the password travels to the server running the app. Do not enter real passwords into a demo.
- The breach check needs an internet connection.

## ⚠️ Limitations

- A rating is a guide, not a guarantee. "Not found" does not mean safe.
- The word and pattern lists do not cover every predictable password.
- Entropy assumes random characters, so it overstates the strength of words and passphrases.
- The checker cannot tell whether a passphrase was chosen randomly.

## 📁 Project Structure

```text
PassGuard/
├── app.py
├── passguard.py
├── test_passguard.py
├── common.txt
├── words.txt
├── requirements.txt
├── .gitignore
└── README.md
```

## 📚 Credits

- [Have I Been Pwned: Pwned Passwords API](https://haveibeenpwned.com/API/v3#PwnedPasswords)
- `common.txt` from [SecLists](https://github.com/danielmiessler/SecLists) (MIT License)
- `words.txt` is the [EFF Large Wordlist](https://www.eff.org/dice) (CC BY)