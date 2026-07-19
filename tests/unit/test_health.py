def test_health(app_client):
    response = app_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_live(app_client):
    response = app_client.get("/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"
