def test_health_returns_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_cors_allows_the_frontend_origin(client):
    # Browsers send an Origin header; the API must echo it back to allow the call.
    response = client.get("/api/health", headers={"Origin": "http://localhost:5173"})

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_ignores_unknown_origins(client):
    response = client.get("/api/health", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in response.headers

def test_health_reports_the_version(client):
    from app import __version__
    assert client.get("/api/health").json()["version"] == __version__