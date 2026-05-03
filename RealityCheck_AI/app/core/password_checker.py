import re

def check_password_strength(password):
    if not password:
        return "Empty", 0, "Please enter a password."

    score = 0
    feedback = []

    if len(password) < 8:
        feedback.append("Increase length to at least 8 characters.")
    else:
        score += 1

    if re.search(r"[a-z]", password):
        score += 1
    else:
        feedback.append("Add lowercase letters.")

    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("Add uppercase letters.")

    if re.search(r"\d", password):
        score += 1
    else:
        feedback.append("Add numbers.")

    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        score += 1
    else:
        feedback.append("Add special characters.")

    if score < 3:
        strength = "Weak"
    elif score < 5:
        strength = "Medium"
    else:
        strength = "Strong"

    if len(feedback) == 0:
        feedback_str = "Password is strong and secure."
    else:
        feedback_str = " ".join(feedback)

    # Convert score (0-5) to percentage (0-100)
    percentage = int((score / 5.0) * 100)
    
    return strength, percentage, feedback_str
