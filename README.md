# 🔐 PassGuard

### Password Strength & Security Assessment Tool

PassGuard is a web-based password security assessment application built with Python and Streamlit. It evaluates password strength, identifies common password patterns, estimates password entropy, and checks whether passwords have appeared in known data breaches.

## ✨ Features

- **Password Strength Assessment** – Evaluates password length and character diversity.
- **Password Complexity Checklist** – Checks lowercase, uppercase, digits, and symbols.
- **Common Password Detection** – Identifies common password patterns.
- **Repeated Character Detection** – Detects repeated character sequences.
- **Breach Detection** – Checks passwords against the Have I Been Pwned database.
- **Entropy Estimation** – Estimates password complexity.
- **Interactive Dashboard** – Displays security findings and password ratings.

## 🛠️ Technologies Used

- Python
- Streamlit
- Requests
- Hashlib
- Regular Expressions

## 🚀 Installation and Usage

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/PassGuard.git
cd PassGuard
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
streamlit run app.py
```

## 🔒 Privacy and Security

- Passwords are not intentionally stored by the application.
- The breach-checking feature uses the Have I Been Pwned k-anonymity model.
- Only the first five characters of the SHA-1 password hash are sent to the API.
- An internet connection is required for breach checking.

## 📁 Project Structure

```text
PassGuard/
├── app.py
├── common.txt
├── requirements.txt
├── .gitignore
└── README.md
```

## 🌐 API Reference

[Have I Been Pwned – Pwned Passwords API](https://haveibeenpwned.com/API/v3#PwnedPasswords)

## ⚠️ Disclaimer

PassGuard provides an indicative password security assessment. A strong rating does not guarantee complete password security.
