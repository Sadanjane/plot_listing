from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Database URL (Postgres)
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
DB_HOST = os.getenv("POSTGRES_HOST", "postgres")
DB_NAME = os.getenv("POSTGRES_DB", "plot_listing")

app.config['SQLALCHEMY_DATABASE_URI'] = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:5432/{DB_NAME}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Table for listings
class Listing(db.Model):
    __tablename__ = "listings"
    id = db.Column(db.Integer, primary_key=True)
    plot_id = db.Column(db.String(50), unique=True, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(20), nullable=False)  # Sale/Rent
    price = db.Column(db.Float, nullable=False)
    availability = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "plot_id": self.plot_id,
            "location": self.location,
            "category": self.category,
            "price": self.price,
            "availability": self.availability
        }

# Routes
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status" : "ok"
    })

@app.route("/listings", methods=["GET"])
def get_listings():
    listings = Listing.query.all()
    return jsonify([l.to_dict() for l in listings])

@app.route("/listings", methods=["POST"])
def add_listing():
    data = request.json
    listing = Listing(
        plot_id=data["plot_id"],
        location=data["location"],
        category=data["category"],
        price=data["price"],
        availability=data.get("availability", True)
    )
    db.session.add(listing)
    db.session.commit()
    return jsonify({"message": "Listing added successfully"}), 201

if __name__ == "__main__":
    # Create tables if not exist
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5001)
