from flask import Blueprint, jsonify, request

from ..models import LIBRARIAN, STUDENT
from ..services.reservation_service import ReservationService
from .helpers import current_user_id, json_body, role_required

bp = Blueprint("reservations", __name__, url_prefix="/api/reservations")


@bp.post("")
@role_required(STUDENT)
def reserve():
    reservation = ReservationService.reserve(current_user_id(), json_body().get("bookId"))
    return jsonify(reservation.to_dict()), 201


@bp.get("/mine")
@role_required(STUDENT)
def my_reservations():
    reservations = ReservationService.mine(current_user_id())
    return jsonify([r.to_dict() for r in reservations])


@bp.get("")
@role_required(LIBRARIAN)
def all_reservations():
    reservations = ReservationService.all(request.args.get("status"))
    return jsonify([r.to_dict() for r in reservations])


@bp.delete("/<int:reservation_id>")
@role_required(STUDENT)
def cancel(reservation_id):
    reservation = ReservationService.cancel(current_user_id(), reservation_id)
    return jsonify(reservation.to_dict())


@bp.put("/<int:reservation_id>/collect")
@role_required(LIBRARIAN)
def collect(reservation_id):
    reservation = ReservationService.mark_collected(reservation_id)
    return jsonify(reservation.to_dict())
