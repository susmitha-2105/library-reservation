from sqlalchemy import func, or_

from ..extensions import db
from ..models import Book


class BookRepository:
    @staticmethod
    def get(book_id):
        return db.session.get(Book, book_id)

    @staticmethod
    def get_for_update(book_id):
        """Load the book and lock its row (ignored by SQLite) so two requests
        cannot take the last copy together (NFR5)."""
        return (
            db.session.query(Book)
            .filter_by(id=book_id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    @staticmethod
    def search(term):
        query = db.session.query(Book)
        if term:
            like = f"%{term.lower()}%"
            query = query.filter(
                or_(
                    func.lower(Book.title).like(like),
                    func.lower(Book.author).like(like),
                    func.lower(Book.category).like(like),
                )
            )
        return query.order_by(Book.title).all()

    @staticmethod
    def count():
        return db.session.query(func.count(Book.id)).scalar()

    @staticmethod
    def add(book):
        db.session.add(book)
        return book

    @staticmethod
    def delete(book):
        db.session.delete(book)
