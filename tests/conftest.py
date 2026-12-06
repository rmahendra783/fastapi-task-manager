import os
import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.core.security import create_access_token, hash_password
from app.database import get_session
from app.main import app
from app.models.user import User

load_dotenv(".env.test", override=True)
TEST_DATABASE_URL = os.getenv("DATABASE_URL")

test_engine = create_engine(TEST_DATABASE_URL)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    SQLModel.metadata.create_all(test_engine)
    yield
    SQLModel.metadata.drop_all(test_engine)


@pytest.fixture(name="session")
def session_fixture():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="auth_client")
def auth_client_fixture(client: TestClient, session: Session):
    user = User(
        email="mahendra@example.com",
        hashed_password=hash_password("StrongPass123!"),
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    token = create_access_token(user_id=user.id)
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client
