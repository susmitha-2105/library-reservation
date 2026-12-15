from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

# Roles
STUDENT = "STUDENT"
LIBRARIAN = "LIBRARIAN"

# Reservation statuses
ACTIVE = "ACTIVE"
COLLECTED = "COLLECTED"
CANCELLED = "CANCELLED"
EXPIRED = "EXPIRED"
RESERVATION_STATUSES = (ACTIVE, COLLECTED, CANCELLED, EXPIRED)

# Business rules from the SRS
MAX_ACTIVE_RESERVATIONS = 3  # FR6
HOLD_DAYS = 2  # FR11


def utcnow():
    """Current UTC time without tzinfo (what the database stores)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def iso(value):
    return value.isoformat() + "Z" if value else None


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=STUDENT)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_librarian(self):
        return self.role == LIBRARIAN

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "role": self.role}


class Book(db.Model):
    __tablename__ = "books"
    __table_args__ = (db.CheckConstraint("available_copies >= 0", name="ck_available_not_negative"),)

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(100))
    total_copies = db.Column(db.Integer, nullable=False, default=1)
    available_copies = db.Column(db.Integer, nullable=False, default=1)

    def is_available(self):
        return self.available_copies > 0

    def take_copy(self):
        if self.available_copies <= 0:
            raise ValueError("No copy available")
        self.available_copies -= 1

    def return_copy(self):
        if self.available_copies < self.total_copies:
            self.available_copies += 1

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "totalCopies": self.total_copies,
            "availableCopies": self.available_copies,
        }


class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False, index=True)
    reserved_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default=ACTIVE, index=True)

    user = db.relationship("User")
    book = db.relationship("Book")

    def cancel(self):
        self.status = CANCELLED

    def mark_collected(self):
        self.status = COLLECTED

    def is_expired(self, now=None):
        return self.status == ACTIVE and self.expires_at <= (now or utcnow())

    def to_dict(self):
        return {
            "id": self.id,
            "userId": self.user_id,
            "userName": self.user.name if self.user else None,
            "bookId": self.book_id,
            "bookTitle": self.book.title if self.book else None,
            "reservedAt": iso(self.reserved_at),
            "expiresAt": iso(self.expires_at),
            "status": self.status,
        }
