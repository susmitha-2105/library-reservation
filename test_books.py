from conftest import add_book, register_and_login


def test_t4_search_known_title(app, student):  # FR3
    add_book(app, "Clean Code")
    add_book(app, "Introduction to Algorithms")
    res = student.get("/api/books?q=clean")
    assert res.status_code == 200
    titles = [b["title"] for b in res.get_json()]
    assert titles == ["Clean Code"]


def test_search_by_author_and_category(app, student):  # FR3
    add_book(app, "Clean Code")
    assert len(student.get("/api/books?q=martin").get_json()) == 1
    assert len(student.get("/api/books?q=programming").get_json()) == 1
    assert student.get("/api/books?q=zzz").get_json() == []


def test_book_details_show_availability(app, student):  # FR4
    book_id = add_book(app, copies=3)
    data = student.get(f"/api/books/{book_id}").get_json()
    assert data["availableCopies"] == 3 and data["totalCopies"] == 3
    assert student.get("/api/books/999").status_code == 404


def test_books_require_login(client):
    assert client.get("/api/books").status_code == 401


def test_t9_student_cannot_add_book(student):  # FR9, NFR2
    res = student.post("/api/books", json={"title": "X", "author": "Y"})
    assert res.status_code == 403


def test_librarian_add_edit_remove(librarian):  # FR9
    res = librarian.post(
        "/api/books", json={"title": "DevOps", "author": "Gene Kim", "totalCopies": 2}
    )
    assert res.status_code == 201
    book_id = res.get_json()["id"]

    res = librarian.put(f"/api/books/{book_id}", json={"title": "The DevOps Book"})
    assert res.status_code == 200 and res.get_json()["title"] == "The DevOps Book"

    assert librarian.delete(f"/api/books/{book_id}").status_code == 200
    assert librarian.get(f"/api/books/{book_id}").status_code == 404


def test_add_book_validation(librarian):
    assert librarian.post("/api/books", json={"title": "", "author": "A"}).status_code == 400
    bad = {"title": "T", "author": "A", "totalCopies": "many"}
    assert librarian.post("/api/books", json=bad).status_code == 400


def test_cannot_remove_book_with_active_reservation(app, librarian):
    book_id = add_book(app, copies=1)
    student = app.test_client()
    register_and_login(student, "s@test.local")
    assert student.post("/api/reservations", json={"bookId": book_id}).status_code == 201
    assert librarian.delete(f"/api/books/{book_id}").status_code == 409


def test_cannot_reduce_copies_below_reserved(app, librarian):
    book_id = add_book(app, copies=2)
    student = app.test_client()
    register_and_login(student, "s@test.local")
    student.post("/api/reservations", json={"bookId": book_id})
    res = librarian.put(f"/api/books/{book_id}", json={"totalCopies": 0})
    assert res.status_code == 409
