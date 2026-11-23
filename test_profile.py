import requests

BASE_URL = "http://localhost:5000"

# 1) Register user A
print("Register A:")
resp = requests.post(
    f"{BASE_URL}/auth/register",
    json={"email": "playerA@example.com", "password": "TestPassA123"},
)
print(resp.status_code, resp.json())

# 2) Register user B
print("\nRegister B:")
resp = requests.post(
    f"{BASE_URL}/auth/register",
    json={"email": "playerB@example.com", "password": "TestPassB123"},
)
print(resp.status_code, resp.json())

# 3) Login A
print("\nLogin A:")
resp = requests.post(
    f"{BASE_URL}/auth/login",
    json={"email": "playerA@example.com", "password": "TestPassA123"},
)
print(resp.status_code, resp.json())
token_a = resp.json()["access_token"]

# 4) Call /auth/users/me with A's token
print("\nA calls /auth/users/me:")
resp = requests.get(
    f"{BASE_URL}/auth/users/me",
    headers={"Authorization": f"Bearer {token_a}"},
)
# 5) Login B
print("\nLogin B:")
resp = requests.post(
    f"{BASE_URL}/auth/login",
    json={"email": "playerB@example.com", "password": "TestPassB123"},
)
print(resp.status_code, resp.json())
token_b = resp.json()["access_token"]

# 6) B calls /auth/users/me
print("\nB calls /auth/users/me:")
resp = requests.get(
    f"{BASE_URL}/auth/users/me",
    headers={"Authorization": f"Bearer {token_b}"},
)
print(resp.status_code, resp.json())