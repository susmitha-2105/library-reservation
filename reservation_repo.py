from sqlalchemy import func

from ..extensions import db
from ..models import ACTIVE, Reservation


class ReservationRepository:
    @staticmethod
    def get(reservation_id):
        return db.session.get(Reservation, reservation_id)

    @staticmethod
    def get_for_update(reservation_id):
        return (
            db.session.query(Reservation)
            .filter_by(id=reservation_id)
            .populate_existing()
            .with_for_update()
            .first()
        )

    @staticmethod
    def add(reservation):
        db.session.add(reservation)
        return reservation

    @staticmethod
    def count_active(user_id):
        return (
            db.session.query(func.count(Reservation.id))
            .filter_by(user_id=user_id, status=ACTIVE)
            .scalar()
        )

    @staticmethod
    def list_for_user(user_id):
        return (
            db.session.query(Reservation)
            .filter_by(user_id=user_id)
            .order_by(Reservation.reserved_at.desc(), Reservation.id.desc())
            .all()
        )

    @staticmethod
    def list_all(status=None):
        query = db.session.query(Reservation)
        if status:
            query = query.filter_by(status=status)
        return query.order_by(Reservation.reserved_at.desc(), Reservation.id.desc()).all()

    @staticmethod
    def expired_active_ids(now):
        rows = (
            db.session.query(Reservation.id)
            .filter(Reservation.status == ACTIVE, Reservation.expires_at <= now)
            .all()
        )
        return [row[0] for row in rows]

    @staticmethod
    def has_active_for_book(book_id):
        return (
            db.session.query(Reservation.id)
            .filter_by(book_id=book_id, status=ACTIVE)
            .first()
            is not None
        )

    @staticmethod
    def delete_for_book(book_id):
        db.session.query(Reservation).filter_by(book_id=book_id).delete()
