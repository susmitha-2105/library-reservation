from ..extensions import db
from ..models import Book
from ..repositories.book_repo import BookRepository
from ..repositories.reservation_repo import ReservationRepository
from .errors import Conflict, NotFound, ValidationError
from .validation import as_int, clean_text


class BookService:
    @staticmethod
    def search(term):
        return BookRepository.search(clean_text(term))

    @staticmethod
    def get(book_id):
        book = BookRepository.get(book_id)
        if book is None:
            raise NotFound("Book not found")
        return book

    @staticmethod
    def add(data):
        title = clean_text(data.get("title"))
        author = clean_text(data.get("author"))
        category = clean_text(data.get("category")) or None
        if not title or not author:
            raise ValidationError("Title and author are required")
        total = as_int(data.get("totalCopies", 1), "totalCopies", minimum=0)

        book = Book(
            title=title,
            author=author,
            category=category,
            total_copies=total,
            available_copies=total,
        )
        BookRepository.add(book)
        db.session.commit()
        return book

    @staticmethod
    def update(book_id, data):
        book = BookRepository.get_for_update(book_id)
        if book is None:
            raise NotFound("Book not found")

        try:
            for field in ("title", "author"):
                if field in data:
                    value = clean_text(data[field])
                    if not value:
                        raise ValidationError(f"{field} cannot be empty")
                    setattr(book, field, value)
            if "category" in data:
                book.category = clean_text(data["category"]) or None
            if "totalCopies" in data:
                new_total = as_int(data["totalCopies"], "totalCopies", minimum=0)
                new_available = book.available_copies + (new_total - book.total_copies)
                if new_available < 0:
                    raise Conflict("Cannot reduce copies below the number currently reserved")
                book.total_copies = new_total
                book.available_copies = new_available
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return book

    @staticmethod
    def remove(book_id):
        book = BookRepository.get_for_update(book_id)
        if book is None:
            raise NotFound("Book not found")
        if ReservationRepository.has_active_for_book(book_id):
            raise Conflict("Book has active reservations and cannot be removed")
        try:
            ReservationRepository.delete_for_book(book_id)
            BookRepository.delete(book)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
