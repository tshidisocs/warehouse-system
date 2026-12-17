import hashlib
import uuid
import secrets
from datetime import datetime, timedelta
from database import get_user_by_username, insert_user, insert_session, get_session_by_token, get_user_by_id, delete_session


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


def find_user(conn, username):
    return get_user_by_username(conn, username)


def find_user_by_id(conn, user_id):
    return get_user_by_id(conn, user_id)


def create_user(conn, username, password, role, department, full_name):

    if role not in role_departments:
        raise ValueError(f"Invalid role: {role}. Must be one of {list(role_departments.keys())}")

    if department not in allowed_departments:
        raise ValueError(f"Invalid department: {department}. Must be one of {allowed_departments}")

    if department != role_departments[role]:
        raise ValueError(f"Role {role} must be in department {role_departments[role]}")

    if find_user(conn, username) is not None:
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

    insert_user(
        conn,
        user["id"],
        user["username"],
        user["password_hash"],
        user["role"],
        user["department"],
        user["full_name"],
        user["created_at"]
    )

    return user


def create_session(conn, user_id):
    session = {
        "id": str(uuid.uuid4()),
        "token": secrets.token_hex(32),
        "user_id": user_id,
        "expires_at": (datetime.now() + timedelta(hours=8)).isoformat()
    }
    
    insert_session(
        conn,
        session["id"],
        session["token"],
        session["user_id"],
        session["expires_at"]
    )

    return session


def session_is_valid(session):
    if session is None:
        return False
    expires_at = datetime.fromisoformat(session["expires_at"])
    return datetime.now() < expires_at


def login(conn, username, password):
    user = find_user(conn, username)

    if user is None:
        raise ValueError("Invalid username or password")

    if not verify_password(password, user["password_hash"]):
        raise ValueError("Invalid username or password")
    session = create_session(conn, user["id"])
    return session["token"]


def get_current_user(conn, token):
    session = get_session_by_token(conn, token)
    if not session_is_valid(session):
        return None

    return find_user_by_id(conn, session["user_id"])
    

def logout(conn, token):
    session = get_session_by_token(conn, token)
    if session is None:
        return False
    delete_session(conn, token)
    return True


def require_role(user, allowed_roles):
    if user is None:
        raise PermissionError("Not logged in")
    if user["role"] == "ADMIN":
        return
    if user["role"] not in allowed_roles:
        raise PermissionError("Not allowed")
        