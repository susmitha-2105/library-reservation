"""Expiry job (FR11): a background thread that frees copies of reservations
that were not collected within 2 days."""

import logging
import threading
import time

from .extensions import db
from .services.reservation_service import ReservationService

log = logging.getLogger(__name__)


def start_scheduler(app):
    interval = app.config["SCHEDULER_INTERVAL_SECONDS"]

    def loop():
        while True:
            time.sleep(interval)
            with app.app_context():
                try:
                    count = ReservationService.expire_old()
                    if count:
                        log.info("Expired %s reservation(s)", count)
                except Exception:
                    db.session.rollback()
                    log.exception("Expiry job failed")

    thread = threading.Thread(target=loop, name="expiry-scheduler", daemon=True)
    thread.start()
    return thread
