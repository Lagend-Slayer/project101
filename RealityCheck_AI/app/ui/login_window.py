from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QStackedWidget, QMessageBox, QSpacerItem, QSizePolicy)
from PySide6.QtCore import Qt, Signal
from app.core.auth import AuthService
from app.ui.styles import DARK_THEME

class LoginWindow(QWidget):
    login_successful = Signal(str)

    def __init__(self):
        super().__init__()
        self.auth_service = AuthService()
        self.setWindowTitle("RealityCheck AI - Access Terminal")
        self.resize(400, 500)
        self.setStyleSheet(DARK_THEME)
        
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("RealityCheck AI")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Subtitle
        subtitle = QLabel("Secure Access Terminal")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #a0aab5;")
        main_layout.addWidget(subtitle)
        
        main_layout.addSpacing(30)
        
        # Stack for Login/Register
        self.stack = QStackedWidget()
        
        self.login_widget = self.create_login_widget()
        self.register_widget = self.create_register_widget()
        
        self.stack.addWidget(self.login_widget)
        self.stack.addWidget(self.register_widget)
        
        main_layout.addWidget(self.stack)
        
    def create_login_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.login_user_input = QLineEdit()
        self.login_user_input.setPlaceholderText("Username")
        layout.addWidget(self.login_user_input)
        
        self.login_pass_input = QLineEdit()
        self.login_pass_input.setPlaceholderText("Password")
        self.login_pass_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.login_pass_input)
        
        layout.addSpacing(20)
        
        login_btn = QPushButton("LOGIN")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)
        
        layout.addStretch()
        
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Don't have an account?")
        switch_btn = QPushButton("Register")
        switch_btn.setStyleSheet("background-color: transparent; color: #00ffcc; text-decoration: underline;")
        switch_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        switch_layout.addWidget(switch_label)
        switch_layout.addWidget(switch_btn)
        switch_layout.addStretch()
        
        layout.addLayout(switch_layout)
        return widget

    def create_register_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.reg_user_input = QLineEdit()
        self.reg_user_input.setPlaceholderText("New Username")
        layout.addWidget(self.reg_user_input)
        
        self.reg_pass_input = QLineEdit()
        self.reg_pass_input.setPlaceholderText("New Password")
        self.reg_pass_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.reg_pass_input)
        
        layout.addSpacing(20)
        
        reg_btn = QPushButton("REGISTER")
        reg_btn.clicked.connect(self.handle_register)
        layout.addWidget(reg_btn)
        
        layout.addStretch()
        
        switch_layout = QHBoxLayout()
        switch_label = QLabel("Already have an account?")
        switch_btn = QPushButton("Login")
        switch_btn.setStyleSheet("background-color: transparent; color: #00ffcc; text-decoration: underline;")
        switch_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        switch_layout.addWidget(switch_label)
        switch_layout.addWidget(switch_btn)
        switch_layout.addStretch()
        
        layout.addLayout(switch_layout)
        return widget

    def handle_login(self):
        username = self.login_user_input.text()
        password = self.login_pass_input.text()
        
        success, msg = self.auth_service.login(username, password)
        if success:
            self.login_successful.emit(username)
        else:
            QMessageBox.warning(self, "Login Failed", msg)

    def handle_register(self):
        username = self.reg_user_input.text()
        password = self.reg_pass_input.text()
        
        success, msg = self.auth_service.register(username, password)
        if success:
            QMessageBox.information(self, "Success", msg)
            self.stack.setCurrentIndex(0)
            self.login_user_input.setText(username)
            self.login_pass_input.clear()
        else:
            QMessageBox.warning(self, "Registration Failed", msg)
