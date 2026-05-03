import bcrypt
from app.database.db_manager import get_connection

class AuthService:
    def __init__(self):
        self.current_user_id = None
        self.current_username = None

    def register(self, username, password):
        if not username or not password:
            return False, "Username and password cannot be empty."

        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            conn.close()
            return False, "Username already exists."
        
        # Hash password
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
        
        try:
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
            conn.commit()
            conn.close()
            return True, "Registration successful."
        except Exception as e:
            conn.close()
            return False, f"Error during registration: {str(e)}"

    def login(self, username, password):
        if not username or not password:
            return False, "Username and password cannot be empty."

        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            user_id, stored_hash = row
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
                self.current_user_id = user_id
                self.current_username = username
                return True, "Login successful."
            
        return False, "Invalid username or password."
        
    def logout(self):
        self.current_user_id = None
        self.current_username = None

    def is_authenticated(self):
        return self.current_user_id is not None
