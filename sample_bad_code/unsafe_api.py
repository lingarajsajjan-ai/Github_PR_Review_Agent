"""
Sample BAD code for testing PR Review Agent.
Contains: SQL injection, hardcoded secrets, eval(), no input validation.
"""

import os
import subprocess
from flask import request  # wrong framework for this project but unused

API_KEY = "sk-live-abc123secret456"  # BAD: hardcoded secret
DB_PASSWORD = "admin123"  # BAD: hardcoded credentials


def getUserById(user_id):
    """BAD: camelCase instead of snake_case; SQL injection vulnerability."""
    import sqlite3
    conn = sqlite3.connect("users.db")
    query = "SELECT * FROM users WHERE id = " + str(user_id)  # SQL INJECTION
    cursor = conn.execute(query)
    return cursor.fetchone()


def run_command(cmd):
    """BAD: shell injection - user input passed to shell."""
    return subprocess.call(cmd, shell=True)  # shell=True with user input = RCE


def process_input(user_input):
    """BAD: eval() executes arbitrary code - critical security risk."""
    result = eval(user_input)  # NEVER use eval on user input
    return result


def get_config(key):
    """BAD: no validation, potential KeyError; mixed quotes."""
    config = {"debug": True, "host": "localhost", "port": "8000"}
    return config[key]  # no .get(), will raise if key missing


# No input validation, no type hints, bad naming
def FetchData(url):
    import urllib.request
    return urllib.request.urlopen(url).read()  # no timeout, no error handling
