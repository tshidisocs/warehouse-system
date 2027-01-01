import auth
from database import get_connection, insert_session

conn = get_connection(":memory:")

print("1. create users")
larona = auth.create_user(conn, "Larona", "Larona@123", "DEPT_X", "X", "Larona Bolele")
auth.create_user(conn, "Boss", "Boss@123", "ADMIN", "ALL", "System Admin")
print(larona["username"], larona["role"])
for args in (("Larona", "x", "DEPT_W", "W", "Dup"),
             ("Nemo", "x", "DEPT_Z", "W", "Bad role"),
             ("Nemo", "x", "DEPT_X", "W", "Mismatch")):
    try:
        auth.create_user(conn, *args)
        print("created?!")
    except ValueError as error:
        print("refused:", error)

print("2. login")
token = auth.login(conn, "Larona", "Larona@123")
print(len(token))
for username, password in (("Larona", "wrong"), ("Nemo", "Larona@123")):
    try:
        auth.login(conn, username, password)
    except ValueError as error:
        print("Login failed:", error)

print("3. current user")
user = auth.get_current_user(conn, token)
print(user["username"])
print(auth.get_current_user(conn, "made-up-token"))

print("4. roles")
for roles in (["DEPT_X"], ["DEPT_W"]):
    try:
        auth.require_role(user, roles)
        print("allowed")
    except PermissionError as error:
        print("refused:", error)
admin = auth.get_current_user(conn, auth.login(conn, "Boss", "Boss@123"))
auth.require_role(admin, ["DEPT_W"])
print("admin allowed")
try:
    auth.require_role(None, ["DEPT_X"])
except PermissionError as error:
    print("refused:", error)

print("5. expired session")
insert_session(conn, "S-OLD", "old-token", larona["id"], "2020-01-01T00:00:00")
print(auth.get_current_user(conn, "old-token"))

print("6. logout")
print(auth.logout(conn, token))
print(auth.get_current_user(conn, token))
print(auth.logout(conn, token))