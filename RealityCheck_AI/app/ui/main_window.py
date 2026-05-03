import os
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QStackedWidget, QFileDialog, QProgressBar, QLineEdit, QFrame, QScrollArea, QGridLayout, QSizePolicy)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QPixmap, QColor
from app.ui.styles import DARK_THEME
from app.core.image_analyzer import ImageAnalyzer
from app.core.speedtest_runner import SpeedtestRunner
from app.core.password_checker import check_password_strength

class AnalysisWorker(QThread):
    finished = Signal(dict)
    
    def __init__(self, analyzer, image_path):
        super().__init__()
        self.analyzer = analyzer
        self.image_path = image_path
        
    def run(self):
        result = self.analyzer.analyze(self.image_path)
        self.finished.emit(result)

class MainWindow(QMainWindow):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle(f"RealityCheck AI - Logged in as {self.username}")
        self.resize(1000, 700)
        self.setStyleSheet(DARK_THEME)

        self.image_analyzer = ImageAnalyzer()
        self.speedtest_runner = SpeedtestRunner()
        self.speedtest_runner.finished.connect(self.on_speedtest_finished)
        self.speedtest_runner.error.connect(self.on_speedtest_error)

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("background-color: #0b0c0f; border-right: 1px solid #232833;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(5)
        
        title = QLabel("RealityCheck AI")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(title)
        sidebar_layout.addSpacing(30)
        
        self.btn_dashboard = self.create_nav_button("📊  Dashboard", 0)
        self.btn_image = self.create_nav_button("🔍  Image Checker", 1)
        self.btn_speed = self.create_nav_button("⚡  Speed Test", 2)
        self.btn_password = self.create_nav_button("🔐  Password Checker", 3)
        self.btn_about = self.create_nav_button("ℹ️  About Us", 4)
        
        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_image)
        sidebar_layout.addWidget(self.btn_speed)
        sidebar_layout.addWidget(self.btn_password)
        sidebar_layout.addWidget(self.btn_about)
        sidebar_layout.addStretch()
        
        self.nav_buttons = [self.btn_dashboard, self.btn_image, self.btn_speed, self.btn_password, self.btn_about]
        self.update_nav_styles(0)
        
        # Stacked Widget
        self.stack = QStackedWidget()
        self.stack.addWidget(self.create_dashboard())
        self.stack.addWidget(self.create_image_checker())
        self.stack.addWidget(self.create_speed_test())
        self.stack.addWidget(self.create_password_checker())
        self.stack.addWidget(self.create_about())
        
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

    def create_nav_button(self, text, index):
        btn = QPushButton(text)
        btn.setObjectName("sidebarButton")
        btn.clicked.connect(lambda: self.switch_tab(index))
        return btn

    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)
        self.update_nav_styles(index)

    def update_nav_styles(self, active_index):
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == active_index)

    def create_card(self, widget_content, title_text=None):
        card = QFrame()
        card.setObjectName("cardWidget")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        if title_text:
            title = QLabel(title_text)
            title.setObjectName("subtitleLabel")
            layout.addWidget(title)
            
        layout.addWidget(widget_content)
        return card

    def create_dashboard(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        
        welcome = QLabel(f"Welcome back, {self.username}!")
        welcome.setStyleSheet("font-size: 28px; font-weight: 800; color: #ffffff;")
        layout.addWidget(welcome)
        
        info = QLabel("Select a tool from the sidebar to begin your forensic analysis.")
        info.setStyleSheet("font-size: 16px; color: #a0aab5;")
        layout.addWidget(info)
        
        layout.addStretch()
        return widget

    def create_image_checker(self):
        widget = QWidget()
        main_layout = QVBoxLayout(widget)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        header = QLabel("AI Image Authenticity Checker")
        header.setObjectName("titleLabel")
        main_layout.addWidget(header)
        
        split_layout = QHBoxLayout()
        
        # Left Panel - Image Preview
        left_panel = QFrame()
        left_panel.setObjectName("cardWidget")
        left_layout = QVBoxLayout(left_panel)
        
        self.img_label = QLabel("Click 'Select Image' to load")
        self.img_label.setAlignment(Qt.AlignCenter)
        self.img_label.setStyleSheet("border: 2px dashed #333a45; border-radius: 8px; color: #555b66;")
        self.img_label.setMinimumSize(400, 300)
        self.img_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        left_layout.addWidget(self.img_label)
        
        self.btn_select_img = QPushButton("Select Image")
        self.btn_select_img.clicked.connect(self.select_image)
        left_layout.addWidget(self.btn_select_img)
        
        # Right Panel - Analysis Results
        right_panel = QFrame()
        right_panel.setObjectName("cardWidget")
        right_panel.setMinimumWidth(350)
        right_layout = QVBoxLayout(right_panel)
        
        self.analysis_status = QLabel("Ready for analysis.")
        self.analysis_status.setObjectName("subtitleLabel")
        right_layout.addWidget(self.analysis_status)
        
        self.img_progress = QProgressBar()
        self.img_progress.hide()
        right_layout.addWidget(self.img_progress)
        
        # Scroll area for detailed results
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        self.results_layout = QVBoxLayout(scroll_content)
        self.results_layout.setAlignment(Qt.AlignTop)
        scroll_area.setWidget(scroll_content)
        
        right_layout.addWidget(scroll_area)
        
        split_layout.addWidget(left_panel, stretch=2)
        split_layout.addWidget(right_panel, stretch=1)
        
        main_layout.addLayout(split_layout)
        return widget

    def select_image(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if file_name:
            self.current_image_path = file_name
            pixmap = QPixmap(file_name)
            self.img_label.setPixmap(pixmap.scaled(self.img_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.img_label.setStyleSheet("border: none;")
            
            # Clear previous results
            while self.results_layout.count():
                child = self.results_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            
            self.btn_select_img.setEnabled(False)
            self.img_progress.setRange(0, 100)
            self.img_progress.setValue(0)
            self.img_progress.show()
            self.analysis_status.setText("Extracting EXIF Data...")
            
            # Simulated phased analysis for visual effect
            self.analysis_step = 0
            self.progress_timer = QTimer()
            self.progress_timer.timeout.connect(self.perform_analysis_step)
            self.progress_timer.start(500)

    def perform_analysis_step(self):
        steps = [
            "Extracting EXIF Data...",
            "Analyzing Noise Variance (Laplacian)...",
            "Performing Error Level Analysis (ELA)...",
            "Computing Frequency Domain (FFT)...",
            "Running Neural Network Inference...",
            "Aggregating Final Results..."
        ]
        
        if self.analysis_step < len(steps):
            self.analysis_status.setText(steps[self.analysis_step])
            self.img_progress.setValue(int((self.analysis_step / len(steps)) * 100))
            self.analysis_step += 1
        else:
            self.progress_timer.stop()
            self.img_progress.setRange(0, 0) # Set to indeterminate
            self.analysis_status.setText("Finalizing computations...")
            
            # Start the actual heavy lifting in a background thread
            self.analysis_worker = AnalysisWorker(self.image_analyzer, self.current_image_path)
            self.analysis_worker.finished.connect(self.display_image_result)
            self.analysis_worker.start()

    def display_image_result(self, result):
        self.img_progress.setRange(0, 100) # Restore to determinate
        self.img_progress.setValue(100)
        self.img_progress.hide()
        self.btn_select_img.setEnabled(True)
        
        if "error" in result:
            self.analysis_status.setText(f"Error: {result['error']}")
            return
            
        color = "#ff4444" if result['is_ai'] else "#00ffcc"
        self.analysis_status.setText(f"Verdict: <span style='color: {color};'>{result['final_verdict']}</span> ({result['probability']:.1f}% AI Probability)")
        
        # Populate detailed metrics
        for metric_name, data in result['metrics'].items():
            metric_widget = QWidget()
            mlayout = QVBoxLayout(metric_widget)
            mlayout.setContentsMargins(0, 5, 0, 10)
            
            header = QLabel(f"<b>{metric_name}</b> - {data['score']:.1f}% Flag")
            header.setStyleSheet("color: #e0e0e0; font-size: 14px;")
            mlayout.addWidget(header)
            
            desc = QLabel(data['msg'])
            desc.setWordWrap(True)
            desc.setStyleSheet("color: #a0aab5; font-size: 12px;")
            mlayout.addWidget(desc)
            
            # Small progress bar for the metric
            bar = QProgressBar()
            bar.setFixedHeight(6)
            bar.setTextVisible(False)
            bar.setValue(int(data['score']))
            metric_color = "#ff4444" if data['score'] > 60 else "#00ffcc"
            bar.setStyleSheet(f"""
                QProgressBar {{ border: none; background-color: #232833; border-radius: 3px; }}
                QProgressBar::chunk {{ background-color: {metric_color}; border-radius: 3px; }}
            """)
            mlayout.addWidget(bar)
            
            self.results_layout.addWidget(metric_widget)
            
        self.results_layout.addStretch()

    def create_speed_test(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        
        header = QLabel("Internet Speed Test")
        header.setObjectName("titleLabel")
        layout.addWidget(header)
        
        content = QWidget()
        clayout = QVBoxLayout(content)
        
        self.lbl_ping = QLabel("Ping: -")
        self.lbl_dl = QLabel("Download: -")
        self.lbl_ul = QLabel("Upload: -")
        
        for lbl in [self.lbl_ping, self.lbl_dl, self.lbl_ul]:
            lbl.setStyleSheet("font-size: 18px; color: #e0e0e0;")
            clayout.addWidget(lbl)
            
        clayout.addSpacing(20)
        self.btn_run_speed = QPushButton("Run Speed Test")
        self.btn_run_speed.clicked.connect(self.start_speedtest)
        clayout.addWidget(self.btn_run_speed)
        
        card = self.create_card(content)
        layout.addWidget(card)
        layout.addStretch()
        return widget

    def start_speedtest(self):
        self.btn_run_speed.setEnabled(False)
        self.lbl_ping.setText("Ping: Testing...")
        self.lbl_dl.setText("Download: Testing...")
        self.lbl_ul.setText("Upload: Testing...")
        self.speedtest_runner.run_test()

    def on_speedtest_finished(self, results):
        self.btn_run_speed.setEnabled(True)
        self.lbl_ping.setText(f"Ping: {results['ping']}")
        self.lbl_dl.setText(f"Download: {results['download']}")
        self.lbl_ul.setText(f"Upload: {results['upload']}")

    def on_speedtest_error(self, error):
        self.btn_run_speed.setEnabled(True)
        self.lbl_ping.setText(f"Error: {error}")

    def create_password_checker(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        
        header = QLabel("Password Strength Checker")
        header.setObjectName("titleLabel")
        layout.addWidget(header)
        
        content = QWidget()
        clayout = QVBoxLayout(content)
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Enter password to test...")
        self.pass_input.textChanged.connect(self.check_password)
        self.pass_input.setEchoMode(QLineEdit.Normal)
        clayout.addWidget(self.pass_input)
        
        clayout.addSpacing(10)
        
        self.pass_progress = QProgressBar()
        self.pass_progress.setValue(0)
        clayout.addWidget(self.pass_progress)
        
        clayout.addSpacing(10)
        
        self.lbl_pass_result = QLabel("")
        self.lbl_pass_result.setWordWrap(True)
        self.lbl_pass_result.setObjectName("resultLabel")
        clayout.addWidget(self.lbl_pass_result)
        
        card = self.create_card(content)
        layout.addWidget(card)
        layout.addStretch()
        return widget

    def check_password(self, text):
        if not text:
            self.pass_progress.setValue(0)
            self.lbl_pass_result.setText("")
            return
            
        strength, percentage, feedback = check_password_strength(text)
        self.pass_progress.setValue(percentage)
        
        color = "#ff4444" if strength == "Weak" else "#ffcc00" if strength == "Medium" else "#00ffcc"
        self.lbl_pass_result.setText(f"<h3 style='color: {color}; margin:0;'>{strength}</h3><p style='color:#a0aab5;'>{feedback}</p>")
        
        self.pass_progress.setStyleSheet(f"""
            QProgressBar {{ border: 1px solid #232833; border-radius: 6px; text-align: center; background-color: #15181e; }}
            QProgressBar::chunk {{ background-color: {color}; border-radius: 5px; }}
        """)

    def create_about(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(40, 40, 40, 40)
        
        header = QLabel("About RealityCheck AI")
        header.setObjectName("titleLabel")
        layout.addWidget(header)
        
        content = QWidget()
        clayout = QVBoxLayout(content)
        
        text = """
        <h2 style='color: #ffffff;'>Developed by Sumit Bhardia</h2>
        <p style='color: #a0aab5; font-size: 15px; line-height: 1.5;'>
        RealityCheck AI is a modern cybersecurity and digital forensics utility. 
        It integrates advanced heuristic and algorithmic techniques to detect AI-generated 
        and manipulated imagery using Error Level Analysis (ELA), Fast Fourier Transform (FFT) 
        frequency domain analysis, EXIF metadata inspection, and neural network inference.
        </p>
        <div style='background-color: #2a1111; border-left: 4px solid #ff4444; padding: 10px; margin-top: 20px;'>
        <p style='color: #ff8888; font-size: 14px;'>
        <b>Disclaimer:</b> The AI detection model and forensic heuristics are for educational 
        and preliminary analysis purposes only. No single detection method is 100% accurate. 
        Always verify findings using multiple forensic tools and expert analysis.
        </p>
        </div>
        """
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        clayout.addWidget(lbl)
        
        card = self.create_card(content)
        layout.addWidget(card)
        layout.addStretch()
        return widget
