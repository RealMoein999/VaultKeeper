# 🔐 VaultKeeper

**A secure, local personal data vault built with Python and Tkinter.**  
Store usernames, passwords, IDs, signatures, contracts, voice notes, images, and files – all encrypted behind one master password.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

---

## ✨ Features

- **AES‑256 encryption** – all data is encrypted using Fernet (symmetric encryption) with a key derived from your master password via PBKDF2.
- **bcrypt master password** – your master password is hashed and never stored in plain text.
- **Universal search** – type a keyword like “instagram” and instantly see matching usernames, passwords, or entries.
- **Change master password** – re‑encrypt the entire vault with a new password without losing data.
- **Reset vault** – wipe all stored data permanently with a double‑confirmation safety net.
- **Modern GUI** – themed ttk interface with a menu bar, password visibility toggle, status bar, and a table‑view search.
- **Portable & offline** – everything stays on your machine. No internet, no cloud.

---
