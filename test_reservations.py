from datetime import timedelta

from app.extensions import db
from app.models import Book, Reservation, utcnow
from app.services.reservation_service import ReservationService
from conftest import add_book, register_and_login


def available(app, book_id):
    with app.app_context():
        return db.session.get(Book, book_id).available_copies


def test_t5_reserve_with_copies_available(app, student):  # FR5
    book_id = add_book(app, copies=2)
    res = student.post("/api/reservations", json={"bookId": book_id})
    assert res.status_code == 201
    assert res.get_json()["status"] == "ACTIVE"
    assert available(app, book_id) == 1


def test_t6_reserve_with_no_copies(app, student):  # FR5
    book_id = add_book(app, copies=1)
    other = app.test_client()
    register_and_login(other, "other@test.local")
    assert other.post("/api/reservations", json={"bookId": book_id}).status_code == 201

    res = student.post("/api/reservations", json={"bookId": book_id})
    assert res.status_code == 409
    assert available(app, book_id) == 0
    with app.app_context():
        assert Reservation.query.count() == 1  # no reservation created for the loser


def test_reserve_last_copy_twice(app):  # NFR5
    book_id = add_book(app, copies=1)
    a, b = app.test_client(), app.test_client()
    register_and_login(a, "a@test.local")
    register_and_login(b, "b@test.local")
    first = a.post("/api/reservations", json={"bookId": book_id})
    second = b.post("/api/reservations", json={"bookId": book_id})
    assert first.status_code == 201
    assert second.status_code == 409


def test_t7_fourth_reservation_blocked(app, student):  # FR6
    ids = [add_book(app, f"Book {i}", copies=1) for i in range(4)]
    for book_id in ids[:3]:
        assert student.post("/api/reservations", json={"bookId": book_id}).status_code == 201
    res = student.post("/api/reservations", json={"bookId": ids[3]})
    assert res.status_code == 409
    assert available(app, ids[3]) == 1  # the blocked book was not touched


def test_reserve_validation(app, student):
    assert student.post("/api/reservations", json={}).status_code == 400
    assert student.post("/api/reservations", json={"bookId": "abc"}).status_code == 400
    assert student.post("/api/reservations", json={"bookId": 999}).status_code == 404


def test_librarian_cannot_reserve(app, librarian):
    book_id = add_book(app)
    assert librarian.post("/api/reservations", json={"bookId": book_id}).status_code == 403


def test_t8_cancel_active_reservation(app, student):  # FR7
    book_id = add_book(app, copies=1)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    assert available(app, book_id) == 0
    res = student.delete(f"/api/reservations/{rid}")
    assert res.status_code == 200
    assert res.get_json()["status"] == "CANCELLED"
    assert available(app, book_id) == 1


def test_cancel_twice_is_rejected(app, student):
    book_id = add_book(app, copies=1)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    student.delete(f"/api/reservations/{rid}")
    assert student.delete(f"/api/reservations/{rid}").status_code == 409
    assert available(app, book_id) == 1  # copy returned only once


def test_cannot_cancel_someone_elses_reservation(app, student):
    book_id = add_book(app, copies=1)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    other = app.test_client()
    register_and_login(other, "other@test.local")
    assert other.delete(f"/api/reservations/{rid}").status_code == 404


def test_view_my_reservations(app, student):  # FR8
    book_id = add_book(app, copies=1)
    student.post("/api/reservations", json={"bookId": book_id})
    data = student.get("/api/reservations/mine").get_json()
    assert len(data) == 1 and data[0]["bookTitle"] == "Clean Code"


def test_t10_librarian_marks_collected(app, student, librarian):  # FR10
    book_id = add_book(app, copies=1)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    res = librarian.put(f"/api/reservations/{rid}/collect")
    assert res.status_code == 200
    assert res.get_json()["status"] == "COLLECTED"
    assert available(app, book_id) == 0  # the book is with the student now


def test_student_cannot_mark_collected(app, student):
    book_id = add_book(app)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    assert student.put(f"/api/reservations/{rid}/collect").status_code == 403


def test_librarian_lists_and_filters_reservations(app, student, librarian):  # FR12
    b1, b2 = add_book(app, "One"), add_book(app, "Two")
    r1 = student.post("/api/reservations", json={"bookId": b1}).get_json()["id"]
    student.post("/api/reservations", json={"bookId": b2})
    student.delete(f"/api/reservations/{r1}")

    assert len(librarian.get("/api/reservations").get_json()) == 2
    active = librarian.get("/api/reservations?status=ACTIVE").get_json()
    assert len(active) == 1 and active[0]["bookTitle"] == "Two"
    assert librarian.get("/api/reservations?status=BOGUS").status_code == 400


def test_t11_expiry_returns_copy(app, student):  # FR11
    book_id = add_book(app, copies=1)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    with app.app_context():
        reservation = db.session.get(Reservation, rid)
        reservation.reserved_at = utcnow() - timedelta(days=3)
        reservation.expires_at = utcnow() - timedelta(days=1)
        db.session.commit()
        assert ReservationService.expire_old() == 1
        assert db.session.get(Reservation, rid).status == "EXPIRED"
    assert available(app, book_id) == 1


def test_expiry_ignores_fresh_and_finished_reservations(app, student):
    book_id = add_book(app, copies=2)
    student.post("/api/reservations", json={"bookId": book_id})  # fresh, stays ACTIVE
    with app.app_context():
        assert ReservationService.expire_old() == 0
    assert available(app, book_id) == 1


def test_expiry_does_not_return_copy_twice(app, student):
    book_id = add_book(app, copies=1)
    rid = student.post("/api/reservations", json={"bookId": book_id}).get_json()["id"]
    with app.app_context():
        reservation = db.session.get(Reservation, rid)
        reservation.expires_at = utcnow() - timedelta(minutes=1)
        db.session.commit()
        assert ReservationService.expire_old() == 1
        assert ReservationService.expire_old() == 0
    assert available(app, book_id) == 1
