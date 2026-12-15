import pytest

from app import create_app
from app.extensions import db
from app.models import Book


@pytest.fixture()
def app():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "LIBRARIAN_EMAIL": "librarian@test.local",
            "LIBRARIAN_PASSWORD": "librarian123",
        }
    )
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def make_client(app):
    """Create extra independent clients (separate sessions) for other users."""
    return app.test_client


def register_and_login(client, email, name="Student", password="secret123"):
    client.post("/api/register", json={"name": name, "email": email, "password": password})
    return client.post("/api/login", json={"email": email, "password": password})


@pytest.fixture()
def student(client):
    register_and_login(client, "student@test.local")
    return client


@pytest.fixture()
def librarian(app):
    c = app.test_client()
    c.post("/api/login", json={"email": "librarian@test.local", "password": "librarian123"})
    return c


def add_book(app, title="Clean Code", copies=1):
    with app.app_context():
        book = Book(
            title=title,
            author="Robert C. Martin",
            category="Programming",
            total_copies=copies,
            available_copies=copies,
        )
        db.session.add(book)
        db.session.commit()
        return book.id
