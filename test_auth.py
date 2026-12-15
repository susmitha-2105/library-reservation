from conftest import register_and_login


def test_t1_register_new_email(client):  # FR1
    res = client.post(
        "/api/register",
        json={"name": "Asha", "email": "asha@test.local", "password": "secret123"},
    )
    assert res.status_code == 201
    assert res.get_json()["email"] == "asha@test.local"
    assert "password" not in res.get_json() and "passwordHash" not in res.get_json()


def test_t2_register_existing_email(client):  # FR1
    body = {"name": "Asha", "email": "asha@test.local", "password": "secret123"}
    client.post("/api/register", json=body)
    res = client.post("/api/register", json=body)
    assert res.status_code == 409


def test_register_validation(client):
    assert client.post("/api/register", json={}).status_code == 400
    bad_email = {"name": "A", "email": "nope", "password": "secret123"}
    assert client.post("/api/register", json=bad_email).status_code == 400
    short_pw = {"name": "A", "email": "a@test.local", "password": "123"}
    assert client.post("/api/register", json=short_pw).status_code == 400


def test_t3_login_wrong_password(client):  # FR2
    client.post(
        "/api/register",
        json={"name": "Asha", "email": "asha@test.local", "password": "secret123"},
    )
    res = client.post("/api/login", json={"email": "asha@test.local", "password": "wrong"})
    assert res.status_code == 401


def test_login_and_logout(client):  # FR2
    assert register_and_login(client, "asha@test.local").status_code == 200
    assert client.get("/api/me").status_code == 200
    assert client.post("/api/logout").status_code == 200
    assert client.get("/api/me").status_code == 401


def test_password_is_hashed(app, client):  # NFR2
    from app.models import User

    register_and_login(client, "asha@test.local", password="secret123")
    with app.app_context():
        user = User.query.filter_by(email="asha@test.local").first()
        assert user.password_hash != "secret123"
        assert user.check_password("secret123")


def test_t12_health(client):  # NFR4
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}
