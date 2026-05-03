import sys
from PySide6.QtWidgets import QApplication
from app.ui.login_window import LoginWindow
from app.ui.main_window import MainWindow
from app.database.db_manager import init_db

class RealityCheckApp:
    def __init__(self):
        init_db()
        self.app = QApplication(sys.argv)
        
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.show_main_window)
        
        self.main_window = None

    def run(self):
        self.login_window.show()
        sys.exit(self.app.exec())

    def show_main_window(self, username):
        self.login_window.hide()
        self.main_window = MainWindow(username)
        self.main_window.show()

if __name__ == "__main__":
    app = RealityCheckApp()
    app.run()
