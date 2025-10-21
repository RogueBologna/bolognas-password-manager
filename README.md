# 🔒 Bologna's Password Manager

**Secure AES-256 Encrypted Desktop Password Manager** built with Python, PyQt5, and Cryptography. Features multi-user support, strong password generation, and zero plaintext storage.

## ✨ **Key Features**
- 🔐 **Triple AES-256 Encryption** - All data hidden in `~/.bologna_vault`
- 👤 **Multi-User Support** - Separate vaults per user
- 🎲 **Secure Password Generator** - Custom length, characters
- 🌙 **Dark/Light Mode** - Modern UI
- 🔍 **Search & Edit** - Easy vault management
- 💾 **Hidden Data Folder** - No visible files

## 📱 **Demo Screenshots**
![Login Screen](screenshots/login.png)  
![Main Vault](screenshots/vault.png)  
![Password Generator](screenshots/generator.png)

## 🚀 **Quick Start**
1. **Download** the EXE from Releases
2. **Run** `Bologna's Password Manager.exe`
3. **Create Account** → Username + Master Password
4. **Add Entries** → Generate/Save passwords
5. **Secure** - All data encrypted locally

## 🔧 **Installation (Developers)**
```bash
pip install pyqt5 cryptography pathlib
python bolognas_password_manager.py
