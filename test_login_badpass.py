import requests

BASE_URL = "http://127.0.0.1:5000"  # change if you run on a different port

payload = {
    "email": "badpass@example.com",
    "password": "totally-wrong-password",
}

response = requests.post(f"{BASE_URL}/auth/login", json=payload)

print("STATUS:", response.status_code)
print("BODY:", response.json())