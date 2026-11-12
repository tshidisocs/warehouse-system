import hashlib
import uuid
import secrets
from datetime import datetime, timedelta


allowed_departments = ["X", "Y", "W", "ALL"]

role_departments = {
    "DEPT_X": "X",
    "DEPT_Y": "Y",
    "DEPT_W": "W",
    "ADMIN": "ALL"
}


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed):
    return hash_password(password) == hashed


def find_user(users_list, username):
    for user in users_list:
        if user["username"] == username:
            return user
    return None


def find_user_by_id(users_list, user_id):
    for user in users_list:
        if user["id"] == user_id:
            return user
    return None


def create_user(users_list, username, password, role, department, full_name):

    if role not in role_departments:
        raise ValueError(f"Invalid role: {role}. Must be one of {list(role_departments.keys())}")

    if department not in allowed_departments:
        raise ValueError(f"Invalid department: {department}. Must be one of {allowed_departments}")

    if department != role_departments[role]:
        raise ValueError(f"Role {role} must be in department {role_departments[role]}")

    if find_user(users_list, username) is not None:
        raise ValueError("Username already taken")

    user = {
        "id": str(uuid.uuid4()),
        "username": username,
        "password_hash": hash_password(password),
        "role": role,
        "department": department,
        "full_name": full_name,
        "created_at": datetime.now().isoformat()
    }
    users_list.append(user)
    return user


def create_session(sessions_list, user_id):
    session = {
        "id": str(uuid.uuid4()),
        "token": secrets.token_hex(32),
        "user_id": user_id,
        "expires_at": (datetime.now() + timedelta(hours=8)).isoformat()
    }
    sessions_list.append(session)
    return session


def get_session_by_token(sessions_list, token):
    for session in sessions_list:
        if session["token"] == token:
            return session
    return None


def session_is_valid(session):
    if session is None:
        return False
    expires_at = datetime.fromisoformat(session["expires_at"])
    return datetime.now() < expires_at


def login(users_list, sessions_list, username, password):
    user = find_user(users_list, username)
    if user is None:
        raise ValueError("Invalid username or password")

    if not verify_password(password, user["password_hash"]):
        raise ValueError("Invalid username or password")

    session = create_session(sessions_list, user["id"])
    return session["token"]


def get_current_user(users_list, sessions_list, token):
    session = get_session_by_token(sessions_list, token)
    if not session_is_valid(session):
        return None
    return find_user_by_id(users_list, session["user_id"])


def logout(sessions_list, token):
    session = get_session_by_token(sessions_list, token)
    if session is None:
        return False
    sessions_list.remove(session)
    return True


def require_role(user, allowed_roles):
    if user is None:
        raise PermissionError("Not logged in")
    if user["role"] == "ADMIN":
        return
    if user["role"] not in allowed_roles:
        raise PermissionError("Not allowed")
        