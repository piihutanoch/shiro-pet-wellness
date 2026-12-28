"""Small helpers shared by the auth tests (plain functions, not fixtures)."""

# A password that passes every rule: 8-20 chars, uppercase, number,
# one of < _ @ # *, no spaces, and a zxcvbn score of at least 3.
PASSWORD = "Qz7#mKp2vL"


def signup(client, email="pihu@example.com", handle="pihu", password=PASSWORD, display_name="Pihu"):
    return client.post(
        "/api/auth/signup",
        json={"email": email, "handle": handle, "password": password, "display_name": display_name},
    )


def login(client, username="pihu@example.com", password=PASSWORD):
    # Login takes FORM data (OAuth2 standard), so use data=..., not json=...
    # "username" can be an email or a handle.
    return client.post("/api/auth/login", data={"username": username, "password": password})