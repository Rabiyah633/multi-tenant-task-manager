import secrets
import string


def generate_temporary_password(length=12):

    characters = string.ascii_letters + string.digits + "!@#$%&*"
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


def send_welcome_email(employee, password):
    email_content = f"""
{"="*50}
📧 WELCOME EMAIL SENT
{"="*50}
TO: {employee.email}
SUBJECT: Your Login Details

MESSAGE:
Welcome {employee.first_name}!

Your login details:
Email: {employee.email}
Username:{employee.username}
Password: {password}

Please login and change your password.
{"="*50}
"""
    print(email_content)