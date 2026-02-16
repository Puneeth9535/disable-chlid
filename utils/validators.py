import re

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    return True, ""

def validate_name(name):
    """Validate name"""
    if not name or len(name) < 2:
        return False, "Name must be at least 2 characters"
    if len(name) > 50:
        return False, "Name must be less than 50 characters"
    if not re.match(r'^[a-zA-Z\s\'-]+$', name):
        return False, "Name contains invalid characters"
    return True, ""

def validate_age(age):
    """Validate child age"""
    try:
        age = int(age)
        if age < 1 or age > 18:
            return False, "Age must be between 1 and 18"
        return True, ""
    except (ValueError, TypeError):
        return False, "Invalid age"