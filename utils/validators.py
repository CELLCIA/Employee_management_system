import re

def validate_password(password):
    # Minimum 8 characters, 1 uppercase, 1 lowercase, 1 number, 1 special character
    pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"
    return re.match(pattern, password) is not None