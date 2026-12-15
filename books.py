from flask import Blueprint, jsonify, request

from ..models import LIBRARIAN
from ..services.book_service import BookService
from .helpers import json_body, login_required, role_required

bp = Blueprint("books", __name__, url_prefix="/api/books")


@bp.get("")
@login_required
def search_books():
    books = BookService.search(request.args.get("q"))
    return jsonify([book.to_dict() for book in books])


@bp.get("/<int:book_id>")
@login_required
def get_book(book_id):
    return jsonify(BookService.get(book_id).to_dict())


@bp.post("")
@role_required(LIBRARIAN)
def add_book():
    book = BookService.add(json_body())
    return jsonify(book.to_dict()), 201


@bp.put("/<int:book_id>")
@role_required(LIBRARIAN)
def edit_book(book_id):
    book = BookService.update(book_id, json_body())
    return jsonify(book.to_dict())


@bp.delete("/<int:book_id>")
@role_required(LIBRARIAN)
def remove_book(book_id):
    BookService.remove(book_id)
    return jsonify(message="Book removed")
