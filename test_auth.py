
from database.users import register_user, login_user

# Register a test account
success, message = register_user(
    "TestUser",
    "testuser@example.com",
    "TestPassword123"
)

print("Registration:", message)

# Login using the same credentials
user = login_user(
    "testuser@example.com",
    "TestPassword123"
)

if user:
    print("Login successful!")
    print("User:", user)
else:
    print("Login failed!")
