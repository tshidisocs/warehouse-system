from database import get_connection
from auth import create_user, find_user

conn = get_connection()

users = [
    ("Larona", "Larona@123", "DEPT_X", "X", "Larona Bolele"),
    ("Lala", "Lala@123", "DEPT_W", "W", "Lala Mot"),
    ("Prod", "Prod@123", "DEPT_Y", "Y", "Production Manager"),
    ("Boss", "Boss@123", "ADMIN", "ALL", "System Administrator")
]

try:
    for username, password, role, department, full_name in users:

        if find_user(conn, username) is None:
            create_user(
                conn,
                username,
                password,
                role,
                department,
                full_name
            )

            print(f"Created: {username}")

        else:
            print(f"Already exists: {username}")

finally:
    conn.close()