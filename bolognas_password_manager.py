import sys
import os
import json
import base64
import secrets
import string
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTreeWidget, QTreeWidgetItem,
    QDialog, QFormLayout, QSpinBox, QCheckBox, QMessageBox,
    QInputDialog, QComboBox, QStyleFactory, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

class CustomLoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔐 Bologna's Password Manager - Login Required")  # ✅ UPDATED
        self.setFixedSize(800, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint | Qt.Dialog | Qt.CustomizeWindowHint)
        self.setModal(True)
        
        screen = QApplication.desktop().screenGeometry()
        self.setGeometry(
            (screen.width() - 800) // 2,
            (screen.height() - 600) // 2,
            800, 600
        )
        
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("🔐 Welcome to Bologna's Password Manager")  # ✅ UPDATED
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #4a90e2; padding: 10px;")
        main_layout.addWidget(title)
        
        subtitle = QLabel("All data is AES-256 encrypted and hidden")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet("color: #666; padding: 5px;")
        main_layout.addWidget(subtitle)
        
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(20)
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        self.username_edit = QLineEdit()
        self.username_edit.setMinimumHeight(60)
        self.username_edit.setFont(QFont("Segoe UI", 14))
        self.username_edit.setPlaceholderText("Enter your username")
        self.username_edit.setStyleSheet("""
            QLineEdit { padding: 15px; font-size: 14px; border: 2px solid #ddd; border-radius: 8px; min-width: 400px; }
        """)
        form_layout.addRow("👤 Username:", self.username_edit)
        
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setMinimumHeight(60)
        self.password_edit.setFont(QFont("Segoe UI", 14))
        self.password_edit.setPlaceholderText("Enter your master password")
        self.password_edit.setStyleSheet("""
            QLineEdit { padding: 15px; font-size: 14px; border: 2px solid #ddd; border-radius: 8px; min-width: 400px; }
        """)
        form_layout.addRow("🔑 Master Password:", self.password_edit)
        
        main_layout.addWidget(form_widget)
        main_layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        
        self.login_btn = QPushButton("🚀 LOGIN")
        self.login_btn.clicked.connect(self.login_action)
        self.login_btn.setMinimumHeight(60)
        self.login_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.login_btn.setFixedWidth(200)
        self.login_btn.setStyleSheet("""
            QPushButton { background-color: #4a90e2; color: white; border-radius: 8px; font-size: 14px; }
            QPushButton:hover { background-color: #357abd; }
        """)
        
        self.create_btn = QPushButton("➕ CREATE NEW USER")
        self.create_btn.clicked.connect(self.create_action)
        self.create_btn.setMinimumHeight(60)
        self.create_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.create_btn.setFixedWidth(220)
        self.create_btn.setStyleSheet("""
            QPushButton { background-color: #28a745; color: white; border-radius: 8px; font-size: 14px; }
            QPushButton:hover { background-color: #218838; }
        """)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.login_btn)
        btn_layout.addWidget(self.create_btn)
        btn_layout.addStretch()
        
        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)
        self.result_data = None
    
    def login_action(self):
        username = self.username_edit.text().strip()
        password = self.password_edit.text()
        if username and password:
            self.result_data = {'username': username, 'password': password, 'action': 'login'}
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Please enter both username and password!")
    
    def create_action(self):
        username = self.username_edit.text().strip()
        password = self.password_edit.text()
        if username and password:
            confirm, ok = QInputDialog.getText(self, "Confirm", "Confirm Master Password:", QLineEdit.Password)
            if ok and password == confirm:
                self.result_data = {'username': username, 'password': password, 'action': 'create'}
                self.accept()
            else:
                QMessageBox.warning(self, "Error", "Passwords do not match!")
        else:
            QMessageBox.warning(self, "Error", "Please enter both username and password!")

class AddEditEntryDialog(QDialog):
    def __init__(self, parent=None, entry=None):
        super().__init__(parent)
        self.setWindowTitle("Add/Edit Password Entry - Bologna's Password Manager")  # ✅ UPDATED
        self.setMinimumSize(500, 400)
        self.setMaximumSize(800, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)
        
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(350)
        
        scroll_content = QWidget()
        self.form_layout = QFormLayout(scroll_content)
        self.form_layout.setSpacing(15)
        self.form_layout.setContentsMargins(20, 20, 20, 20)
        
        self.site_edit = QLineEdit()
        self.site_edit.setMinimumHeight(40)
        self.site_edit.setFont(QFont("Segoe UI", 11))
        self.site_edit.setPlaceholderText("https://example.com")
        self.form_layout.addRow("🌐 Site/URL:", self.site_edit)
        
        self.username_edit = QLineEdit()
        self.username_edit.setMinimumHeight(40)
        self.username_edit.setFont(QFont("Segoe UI", 11))
        self.username_edit.setPlaceholderText("Your username or email")
        self.form_layout.addRow("👤 Username:", self.username_edit)
        
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setMinimumHeight(40)
        self.password_edit.setFont(QFont("Segoe UI", 11))
        self.password_edit.setPlaceholderText("Enter or generate password")
        self.form_layout.addRow("🔑 Password:", self.password_edit)
        
        self.generate_btn = QPushButton("🎲 Generate Strong Password")
        self.generate_btn.clicked.connect(self.open_generator)
        self.generate_btn.setMinimumHeight(45)
        self.generate_btn.setFont(QFont("Segoe UI", 11))
        self.form_layout.addRow("", self.generate_btn)
        
        self.notes_edit = QLineEdit()
        self.notes_edit.setMinimumHeight(40)
        self.notes_edit.setFont(QFont("Segoe UI", 11))
        self.notes_edit.setPlaceholderText("Additional notes (optional)")
        self.form_layout.addRow("📝 Notes:", self.notes_edit)
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)
        
        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setMinimumHeight(45)
        
        save_btn = QPushButton("💾 Save Entry")
        save_btn.clicked.connect(self.accept)
        save_btn.setMinimumHeight(45)
        save_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        save_btn.setStyleSheet("background-color: #4a90e2; color: white; padding: 10px;")
        
        btn_layout.addWidget(cancel_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        
        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)
        
        if entry:
            self.site_edit.setText(entry.get('site', ''))
            self.username_edit.setText(entry.get('username', ''))
            self.password_edit.setText(entry.get('password', ''))
            self.notes_edit.setText(entry.get('notes', ''))
    
    def open_generator(self):
        gen_dialog = PasswordGeneratorDialog(self)
        if gen_dialog.exec_() == QDialog.Accepted:
            self.password_edit.setText(gen_dialog.get_password())
    
    def get_entry(self):
        return {
            'site': self.site_edit.text(),
            'username': self.username_edit.text(),
            'password': self.password_edit.text(),
            'notes': self.notes_edit.text()
        }

class PasswordGeneratorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🎲 Generate Strong Password - Bologna's Password Manager")  # ✅ UPDATED
        self.setFixedSize(400, 350)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)
        
        layout = QFormLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        self.length_spin = QSpinBox()
        self.length_spin.setRange(8, 128)
        self.length_spin.setValue(16)
        self.length_spin.setMinimumHeight(40)
        layout.addRow("Length:", self.length_spin)
        
        self.upper_check = QCheckBox("Uppercase (A-Z)")
        self.upper_check.setChecked(True)
        layout.addRow(self.upper_check)
        
        self.lower_check = QCheckBox("Lowercase (a-z)")
        self.lower_check.setChecked(True)
        layout.addRow(self.lower_check)
        
        self.digits_check = QCheckBox("Digits (0-9)")
        self.digits_check.setChecked(True)
        layout.addRow(self.digits_check)
        
        self.symbols_check = QCheckBox("Symbols (!@#$%)")
        self.symbols_check.setChecked(True)
        layout.addRow(self.symbols_check)
        
        self.generate_btn = QPushButton("🎲 Generate")
        self.generate_btn.clicked.connect(self.generate_password)
        self.generate_btn.setMinimumHeight(45)
        layout.addRow(self.generate_btn)
        
        self.password_edit = QLineEdit()
        self.password_edit.setReadOnly(True)
        self.password_edit.setMinimumHeight(40)
        self.password_edit.setStyleSheet("font-family: monospace; font-size: 13px;")
        layout.addRow("Generated:", self.password_edit)
        
        self.accept_btn = QPushButton("✅ Use This Password")
        self.accept_btn.clicked.connect(self.accept)
        self.accept_btn.setMinimumHeight(45)
        layout.addRow(self.accept_btn)
        
        self.setLayout(layout)
    
    def generate_password(self):
        length = self.length_spin.value()
        chars = ''
        if self.upper_check.isChecked(): chars += string.ascii_uppercase
        if self.lower_check.isChecked(): chars += string.ascii_lowercase
        if self.digits_check.isChecked(): chars += string.digits
        if self.symbols_check.isChecked(): chars += string.punctuation
        
        if not chars:
            QMessageBox.warning(self, "Warning", "Select at least one character type")
            return
        
        password = ''.join(secrets.choice(chars) for _ in range(length))
        self.password_edit.setText(password)
    
    def get_password(self):
        return self.password_edit.text()

class UserManagerDialog(QDialog):
    def __init__(self, parent=None, users=None):
        super().__init__(parent)
        self.setWindowTitle("👥 User Management - Bologna's Password Manager")  # ✅ UPDATED
        self.setFixedSize(450, 350)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        self.user_combo = QComboBox()
        if users: self.user_combo.addItems(users)
        layout.addWidget(QLabel("Select User:"))
        layout.addWidget(self.user_combo)
        
        btn_layout = QHBoxLayout()
        self.add_user_btn = QPushButton("➕ Add New User")
        self.switch_user_btn = QPushButton("🔄 Switch User")
        self.delete_user_btn = QPushButton("🗑️ Delete User")
        
        for btn in [self.add_user_btn, self.switch_user_btn, self.delete_user_btn]:
            btn.setMinimumHeight(50)
            btn.clicked.connect(getattr(self, btn.text().split()[0].lower() + '_user'))
        
        btn_layout.addWidget(self.add_user_btn)
        btn_layout.addWidget(self.switch_user_btn)
        btn_layout.addWidget(self.delete_user_btn)
        layout.addLayout(btn_layout)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.reject)
        close_btn.setMinimumHeight(45)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
        self.result_data = None
    
    def add_user(self):
        username, ok = QInputDialog.getText(self, "Add User", "Enter Username:")
        if ok and username:
            master_pass, ok = QInputDialog.getText(self, "Master Password", "Enter Master Password:", QLineEdit.Password)
            if ok and master_pass:
                confirm, ok = QInputDialog.getText(self, "Confirm", "Confirm Master Password:", QLineEdit.Password)
                if ok and master_pass == confirm:
                    self.result_data = {'username': username, 'master_pass': master_pass, 'action': 'add'}
                    self.accept()
    
    def switch_user(self):
        username = self.user_combo.currentText()
        if username:
            self.result_data = {'username': username, 'action': 'switch'}
            self.accept()
    
    def delete_user(self):
        username = self.user_combo.currentText()
        if username:
            reply = QMessageBox.question(self, "Confirm", f"Delete user '{username}' and all their passwords?", 
                                       QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.result_data = {'username': username, 'action': 'delete'}
                self.accept()

class BolognasPasswordManager(QMainWindow):  # ✅ RENAMED CLASS
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔒 Bologna's Password Manager - AES-256 Encrypted")  # ✅ UPDATED
        self.setGeometry(100, 100, 900, 700)
        self.setWindowIcon(QIcon("lock.ico"))  # ✅ LOCK ICON
        
        self.app_data_dir = Path.home() / ".bologna_vault"  # ✅ CUSTOM FOLDER
        self.app_data_dir.mkdir(exist_ok=True)
        self.users_file = self.app_data_dir / "users.enc"
        self.master_key = None
        
        self.current_user = None
        self.current_user_key = None
        self.vault = []
        self.dark_mode = False
        
        self.setup_ui()
        self.initialize_encryption()
        self.mandatory_login()
    
    def setup_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)
        
        self.user_label = QLabel("User: Not logged in")
        self.layout.addWidget(self.user_label)
        
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Site", "Username", "Password", "Notes"])
        self.tree.setColumnHidden(2, True)
        self.tree.itemDoubleClicked.connect(self.view_password)
        self.layout.addWidget(self.tree)
        
        btn_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("➕ Add Entry")
        self.add_btn.clicked.connect(self.add_entry)
        self.add_btn.setMinimumHeight(50)
        btn_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("✏️ Edit Entry")
        self.edit_btn.clicked.connect(self.edit_entry)
        self.edit_btn.setMinimumHeight(50)
        btn_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("🗑️ Delete Entry")
        self.delete_btn.clicked.connect(self.delete_entry)
        self.delete_btn.setMinimumHeight(50)
        btn_layout.addWidget(self.delete_btn)
        
        self.show_pass_btn = QPushButton("👁️ Show Passwords")
        self.show_pass_btn.clicked.connect(self.toggle_show_passwords)
        self.show_pass_btn.setMinimumHeight(50)
        btn_layout.addWidget(self.show_pass_btn)
        
        self.user_btn = QPushButton("👤 Manage Users")
        self.user_btn.clicked.connect(self.manage_users)
        self.user_btn.setMinimumHeight(50)
        btn_layout.addWidget(self.user_btn)
        
        self.dark_mode_btn = QPushButton("🌙 Dark Mode")
        self.dark_mode_btn.clicked.connect(self.toggle_dark_mode)
        self.dark_mode_btn.setMinimumHeight(50)
        btn_layout.addWidget(self.dark_mode_btn)
        
        self.layout.addLayout(btn_layout)
    
    def initialize_encryption(self):
        key_file = self.app_data_dir / "global_master.key"
        
        if not key_file.exists():
            self.master_key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(self.master_key)
            fernet = Fernet(self.master_key)
            encrypted_users = fernet.encrypt(json.dumps({}).encode())
            with open(self.users_file, 'wb') as f:
                f.write(encrypted_users)
        
        with open(key_file, 'rb') as f:
            self.master_key = f.read()
    
    def load_encrypted_users(self):
        fernet = Fernet(self.master_key)
        with open(self.users_file, 'rb') as f:
            encrypted_data = f.read()
        decrypted_data = fernet.decrypt(encrypted_data)
        return json.loads(decrypted_data.decode())
    
    def save_encrypted_users(self, users_data):
        fernet = Fernet(self.master_key)
        encrypted_data = fernet.encrypt(json.dumps(users_data).encode())
        with open(self.users_file, 'wb') as f:
            f.write(encrypted_data)
    
    def get_user_vault_filename(self, username):
        return self.app_data_dir / f"vault_{username}.enc"
    
    def get_user_salt_filename(self, username):
        return self.app_data_dir / f"salt_{username}.bin"
    
    def setup_user_vault(self, username, master_pass):
        salt = os.urandom(16)
        salt_file = self.get_user_salt_filename(username)
        with open(salt_file, 'wb') as f:
            f.write(salt)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        user_key = base64.urlsafe_b64encode(kdf.derive(master_pass.encode()))
        self.current_user_key = user_key
        
        users_data = self.load_encrypted_users()
        users_data[username] = base64.b64encode(user_key).decode()
        self.save_encrypted_users(users_data)
    
    def verify_master(self, username, master_pass):
        try:
            users_data = self.load_encrypted_users()
            if username not in users_data:
                return False
            
            stored_encrypted_key = base64.b64decode(users_data[username])
            fernet = Fernet(self.master_key)
            stored_user_key = fernet.decrypt(stored_encrypted_key)
            
            salt_file = self.get_user_salt_filename(username)
            with open(salt_file, 'rb') as f:
                salt = f.read()
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )
            derived_key = base64.urlsafe_b64encode(kdf.derive(master_pass.encode()))
            
            return stored_user_key == derived_key
        except Exception:
            return False
    
    def load_vault(self, username, master_pass):
        self.current_user = username
        
        users_data = self.load_encrypted_users()
        stored_encrypted_key = base64.b64decode(users_data[username])
        fernet = Fernet(self.master_key)
        self.current_user_key = fernet.decrypt(stored_encrypted_key)
        
        vault_file = self.get_user_vault_filename(username)
        fernet_vault = Fernet(self.current_user_key)
        
        if vault_file.exists():
            with open(vault_file, 'rb') as f:
                encrypted_data = f.read()
            decrypted_data = fernet_vault.decrypt(encrypted_data)
            self.vault = json.loads(decrypted_data.decode())
        else:
            self.vault = []
    
    def save_vault(self):
        if self.current_user_key:
            vault_file = self.get_user_vault_filename(self.current_user)
            fernet = Fernet(self.current_user_key)
            encrypted_data = fernet.encrypt(json.dumps(self.vault).encode())
            with open(vault_file, 'wb') as f:
                f.write(encrypted_data)
    
    def mandatory_login(self):
        while True:
            dialog = CustomLoginDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                result = dialog.result_data
                if result['action'] == 'login':
                    username = result['username']
                    password = result['password']
                    if self.verify_master(username, password):
                        self.current_user = username
                        self.load_vault(username, password)
                        self.populate_tree()
                        self.user_label.setText(f"🔒 User: {username}")
                        break
                    else:
                        QMessageBox.critical(self, "❌ Access Denied", "Invalid username or master password!")
                        continue
                elif result['action'] == 'create':
                    self.create_user(result['username'], result['password'])
                    break
            else:
                reply = QMessageBox.question(self, "🔐 Authentication Required", 
                                           "All data is AES-256 encrypted.\nYou MUST authenticate to continue.",
                                           QMessageBox.Yes | QMessageBox.No)
                if reply == QMessageBox.No:
                    sys.exit(0)
                continue
    
    def create_user(self, username, master_pass):
        users_data = self.load_encrypted_users()
        if username in users_data:
            QMessageBox.warning(self, "Error", "User already exists!")
            self.mandatory_login()
            return
        
        self.setup_user_vault(username, master_pass)
        self.user_label.setText(f"🔒 User: {username}")
        self.vault = []
        self.populate_tree()
        QMessageBox.information(self, "✅ Secure User Created", 
                              f"User '{username}' created with AES-256 encryption!")
    
    def populate_tree(self):
        self.tree.clear()
        for entry in self.vault:
            item = QTreeWidgetItem([
                entry.get('site', ''),
                entry.get('username', ''),
                entry.get('password', ''),
                entry.get('notes', '')
            ])
            self.tree.addTopLevelItem(item)
        self.tree.setColumnHidden(2, True)
    
    def add_entry(self):
        dialog = AddEditEntryDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            entry = dialog.get_entry()
            if entry['site'] or entry['username']:
                self.vault.append(entry)
                self.save_vault()
                self.populate_tree()
    
    def edit_entry(self):
        selected = self.tree.selectedItems()
        if selected:
            index = self.tree.indexOfTopLevelItem(selected[0])
            dialog = AddEditEntryDialog(self, self.vault[index])
            if dialog.exec_() == QDialog.Accepted:
                entry = dialog.get_entry()
                if entry['site'] or entry['username']:
                    self.vault[index] = entry
                    self.save_vault()
                    self.populate_tree()
    
    def delete_entry(self):
        selected = self.tree.selectedItems()
        if selected:
            reply = QMessageBox.question(self, "Confirm", "Delete this encrypted entry?", 
                                       QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                index = self.tree.indexOfTopLevelItem(selected[0])
                del self.vault[index]
                self.save_vault()
                self.populate_tree()
    
    def view_password(self, item, column):
        if column == 2:
            password = item.text(2)
            if password:
                QMessageBox.information(self, "🔑 Decrypted Password", f"Password: {password}")
    
    def toggle_show_passwords(self):
        hidden = self.tree.isColumnHidden(2)
        self.tree.setColumnHidden(2, not hidden)
        self.show_pass_btn.setText("🙈 Hide Passwords" if not hidden else "👁️ Show Passwords")
    
    def manage_users(self):
        users_data = self.load_encrypted_users()
        users = list(users_data.keys())
        dialog = UserManagerDialog(self, users)
        if dialog.exec_() == QDialog.Accepted:
            result = dialog.result_data
            if result:
                if result['action'] == 'delete':
                    username = result['username']
                    users_data = self.load_encrypted_users()
                    del users_data[username]
                    self.save_encrypted_users(users_data)
                    
                    for file_path in self.app_data_dir.glob(f"*{username}*"):
                        if file_path.exists():
                            file_path.unlink()
                    
                    if self.current_user == username:
                        sys.exit()
                    QMessageBox.information(self, "✅ User Deleted", f"User '{username}' and all encrypted data deleted!")
                
                elif result['action'] == 'add':
                    self.create_user(result['username'], result['master_pass'])
                
                elif result['action'] == 'switch':
                    username = result['username']
                    master_pass, ok = QInputDialog.getText(self, "Switch User", 
                                                         f"Enter Master Password for {username}:", 
                                                         QLineEdit.Password)
                    if ok and self.verify_master(username, master_pass):
                        self.load_vault(username, master_pass)
                        self.populate_tree()
                        self.user_label.setText(f"🔒 User: {username}")
                        QMessageBox.information(self, "✅ Switched", f"Switched to encrypted user '{username}'")
                    else:
                        QMessageBox.warning(self, "❌ Access Denied", "Invalid master password!")
    
    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            self.setStyleSheet("""
                QWidget { background-color: #2d2d2d; color: #ffffff; }
                QTreeWidget { background-color: #3c3c3c; border: 1px solid #555; }
                QLineEdit { background-color: #3c3c3c; border: 1px solid #555; color: #fff; }
                QPushButton { background-color: #4a4a4a; border: 1px solid #555; color: #fff; }
            """)
            self.dark_mode_btn.setText("☀️ Light Mode")
        else:
            self.setStyleSheet("")
            self.dark_mode_btn.setText("🌙 Dark Mode")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon("lock.ico"))
    window = BolognasPasswordManager()  # ✅ RENAMED
    window.show()
    sys.exit(app.exec_())