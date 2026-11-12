import auth

users = []
sessions = []
auth.create_user(users, "Larona", "Larona@123", "DEPT_X", "X", "Larona Bolele")

token = auth.login(users, sessions, "Larona", "Larona@123")
print(token)
print(auth.get_current_user(users, sessions, token))
print(auth.get_current_user(users, sessions, "made-up-token"))

print("--- roles ---")
user = auth.get_current_user(users, sessions, token)

for roles in (["DEPT_X"], ["DEPT_W"]):
    try:
        auth.require_role(user, roles)
        print("allowed")
    except PermissionError as error:
        print("refused:", error)

print("--- logout ---")
print(auth.logout(sessions, token))
print(auth.get_current_user(users, sessions, token))
print(auth.logout(sessions, token))