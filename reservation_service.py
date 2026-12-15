from datetime import timedelta

from ..extensions import db
from ..models import (
    ACTIVE,
    EXPIRED,
    HOLD_DAYS,
    MAX_ACTIVE_RESERVATIONS,
    RESERVATION_STATUSES,
    Reservation,
    utcnow,
)
from ..repositories.book_repo import BookRepository
from ..repositories.reservation_repo import ReservationRepository
from .errors import Conflict, NotFound, ValidationError
from .validation import as_int, clean_text


class ReservationService:
    @staticmethod
    def reserve(user_id, book_id):
        """FR5, FR6: reserve one copy. The stock check and the update run in one
        transaction with the book row locked (NFR5)."""
        book_id = as_int(book_id, "bookId")
        try:
            book = BookRepository.get_for_update(book_id)
            if book is None:
                raise NotFound("Book not found")
            if not book.is_available():
                raise Conflict("No copy of this book is available")
            if ReservationRepository.count_active(user_id) >= MAX_ACTIVE_RESERVATIONS:
                raise Conflict(
                    f"You already have {MAX_ACTIVE_RESERVATIONS} active reservations"
                )

            book.take_copy()
            now = utcnow()
            reservation = Reservation(
                user_id=user_id,
                book_id=book.id,
                reserved_at=now,
                expires_at=now + timedelta(days=HOLD_DAYS),
                status=ACTIVE,
            )
            ReservationRepository.add(reservation)
            db.session.commit()
            return reservation
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def cancel(user_id, reservation_id):
        """FR7: a student cancels their own active reservation."""
        try:
            reservation = ReservationRepository.get_for_update(reservation_id)
            if reservation is None or reservation.user_id != user_id:
                raise NotFound("Reservation not found")
            if reservation.status != ACTIVE:
                raise Conflict("Only active reservations can be cancelled")
            book = BookRepository.get_for_update(reservation.book_id)
            reservation.cancel()
            if book:
                book.return_copy()
            db.session.commit()
            return reservation
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def mark_collected(reservation_id):
        """FR10: the librarian records the pickup. The copy stays out of stock."""
        try:
            reservation = ReservationRepository.get_for_update(reservation_id)
            if reservation is None:
                raise NotFound("Reservation not found")
            if reservation.status != ACTIVE:
                raise Conflict("Only active reservations can be marked as collected")
            reservation.mark_collected()
            db.session.commit()
            return reservation
        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def mine(user_id):
        return ReservationRepository.list_for_user(user_id)

    @staticmethod
    def all(status=None):
        status = clean_text(status).upper() if status else None
        if status and status not in RESERVATION_STATUSES:
            raise ValidationError(
                "status must be one of: " + ", ".join(RESERVATION_STATUSES)
            )
        return ReservationRepository.list_all(status)

    @staticmethod
    def expire_old(now=None):
        """FR11: expire reservations not collected in time and free the copy.
        Safe to run on several pods at once: each reservation is re-checked
        under a row lock before the copy is returned."""
        now = now or utcnow()
        expired = 0
        for reservation_id in ReservationRepository.expired_active_ids(now):
            try:
                reservation = ReservationRepository.get_for_update(reservation_id)
                if (
                    reservation is None
                    or reservation.status != ACTIVE
                    or reservation.expires_at > now
                ):
                    db.session.rollback()
                    continue
                book = BookRepository.get_for_update(reservation.book_id)
                reservation.status = EXPIRED
                if book:
                    book.return_copy()
                db.session.commit()
                expired += 1
            except Exception:
                db.session.rollback()
                raise
        return expired
