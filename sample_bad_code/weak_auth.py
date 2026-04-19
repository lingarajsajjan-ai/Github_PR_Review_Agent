"""
Sample BAD code: weak authentication, XSS risk, bad practices.
For testing PR Review Agent security and style checks.
"""

import hashlib  # MD5 is weak for passwords
import pickle  # BAD: pickle is unsafe for untrusted data


def hash_password(password):
    """BAD: MD5 is cryptographically broken; no salt."""
    return hashlib.md5(password.encode()).hexdigest()


def check_password(plain, stored):
    """BAD: vulnerable to timing attack; use constant-time compare."""
    return hash_password(plain) == stored


def render_user_content(text):
    """BAD: XSS - user input rendered without escaping."""
    return "<div>" + text + "</div>"  # text should be escaped


def load_session(session_data):
    """BAD: pickle allows arbitrary code execution with malicious payloads."""
    return pickle.loads(session_data)


def get_user(request):
    """BAD: no validation; AttributeError if request malformed."""
    user_id = request["user_id"]  # KeyError if missing
    return {"id": user_id}


# Global mutable default - classic Python bug
def add_item(item, collection=[]):
    collection.append(item)
    return collection


# Bare except - catches everything including KeyboardInterrupt
def risky_operation():
    try:
        x = 1 / 0
    except:
        pass
