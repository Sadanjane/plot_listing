from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import requests
from datetime import datetime

app = Flask(__name__)

# DB config
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
DB_HOST = os.getenv("POSTGRES_HOST", "postgres")
DB_NAME = os.getenv("POSTGRES_DB", "plot_listing")

app.config['SQLALCHEMY_DATABASE_URI'] = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# PostHog configuration
POSTHOG_API_KEY = os.getenv("POSTHOG_API_KEY")
POSTHOG_URL = "https://app.posthog.com/capture/"


class AnalyticsEvent(db.Model):
    __tablename__ = "analytics_events"
    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(100), nullable=False)
    plot_id = db.Column(db.String(50))
    user_id = db.Column(db.String(50))
    details = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@app.route("/track", methods=["POST"])
def track_event():
    data = request.json

    # 1) Save in database
    event = AnalyticsEvent(
        event_name=data.get("event"),
        plot_id=data.get("plot_id"),
        user_id=data.get("user_id"),
        details=data.get("details")
    )
    db.session.add(event)
    db.session.commit()

    # 2) Forward to PostHog
    payload = {
        "api_key": POSTHOG_API_KEY,
        "event": data.get("event"),
        "distinct_id": data.get("user_id"),
        "properties": data.get("details")
    }

    requests.post(POSTHOG_URL, json=payload)

    return jsonify({"message": "Event tracked"}), 200


@app.route("/events", methods=["GET"])
def get_events():
    events = AnalyticsEvent.query.all()
    return jsonify([
        {
            "event": e.event_name,
            "plot_id": e.plot_id,
            "user_id": e.user_id,
            "details": e.details,
            "created_at": e.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
        for e in events
    ])


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5003)
