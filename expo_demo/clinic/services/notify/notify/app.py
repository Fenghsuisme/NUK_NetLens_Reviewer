"""Internal HTTP API called by the PHP web app (not exposed to the internet)."""
from __future__ import annotations

import hmac
import logging
from functools import wraps

from flask import Flask, abort, jsonify, request

from . import __version__, db, pdf, reminders
from .config import load

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


def require_service_token(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        expected = load().service_token
        sent = request.headers.get("X-Service-Token", "")
        if not expected or not hmac.compare_digest(expected, sent):
            abort(401)
        return view(*args, **kwargs)
    return wrapper


@app.get("/health")
def health():
    return jsonify(status="ok", version=__version__, renderer=pdf.renderer_version())


@app.post("/internal/reminders/run")
@require_service_token
def run_reminders():
    return jsonify(reminders.run())


@app.post("/internal/reports/<int:report_id>/render")
@require_service_token
def render_report(report_id: int):
    owner = db.report_owner(report_id)
    if owner is None:
        abort(404)
    payload = request.get_json(force=True)
    path = pdf.render_report(owner["chart_no"], owner["file_name"].split("/")[-1],
                             payload.get("title", owner["title"]), payload.get("body_html", ""))
    return jsonify(path=str(path))


@app.get("/internal/stats")
@require_service_token
def stats():
    return jsonify(db.stats())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8090)
