import os
os.environ["DATABASE_URL"] = "sqlite:///./test_ajaia.db"
os.environ["SECRET_KEY"] = "test-secret"
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    return TestClient(app)

def register(client, name, email):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": "Password123!"})
    assert r.status_code == 201
    return r.json()["access_token"]

@pytest.fixture
def register_user():
    return register
