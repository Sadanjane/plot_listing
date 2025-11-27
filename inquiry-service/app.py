from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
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

# Inquiry table
class Inquiry(db.Model):
    __tablename__ = "inquiries"
    id = db.Column(db.Integer, primary_key=True)
    plot_id = db.Column(db.String(50), nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "plot_id": self.plot_id,
            "customer_name": self.customer_name,
            "email": self.email,
            "message": self.message,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
    
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status" : "ok"
    })

@app.route("/inquiries", methods=["POST"])
def create_inquiry():
    data = request.json
    inquiry = Inquiry(
        plot_id=data["plot_id"],
        customer_name=data["customer_name"],
        email=data["email"],
        message=data["message"]
    )
    db.session.add(inquiry)
    db.session.commit()
    return jsonify({"message": "Inquiry saved successfully"}), 201

@app.route("/inquiries", methods=["GET"])
def get_inquiries():
    inquiries = Inquiry.query.all()
    return jsonify([i.to_dict() for i in inquiries])

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5002)
