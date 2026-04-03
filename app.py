from flask import Flask, render_template, request, redirect, url_for
import os
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Railway automatically injects DATABASE_URL when you add PostgreSQL
# This handles both Railway's postgres:// and SQLAlchemy's postgresql:// format
database_url = os.environ.get("DATABASE_URL")
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url or "sqlite:///gym.db"  # fallback for local testing
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-key-for-assignment")

db = SQLAlchemy(app)


class GymSession(db.Model):
    __tablename__ = "gym_sessions"
    id = db.Column(db.Integer, primary_key=True)
    session_name = db.Column(db.String(100), nullable=False)
    trainer = db.Column(db.String(100), nullable=False)
    time = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return f"<Session {self.session_name}>"


# Create tables + seed 3 default sessions (only once)
with app.app_context():
    db.create_all()
    if GymSession.query.count() == 0:
        default_sessions = [
            {"session_name": "Yoga Flow", "trainer": "Emma Thompson", "time": "09:00 AM"},
            {"session_name": "Weight Training", "trainer": "Mike Johnson", "time": "11:00 AM"},
            {"session_name": "Cardio Blast", "trainer": "Sarah Lee", "time": "02:00 PM"},
        ]
        for data in default_sessions:
            session = GymSession(**data)
            db.session.add(session)
        db.session.commit()
        print("✅ Seeded 3 default gym sessions into PostgreSQL")


@app.route("/")
def index():
    sessions = GymSession.query.all()
    return render_template("index.html", sessions=sessions)


@app.route("/add_session", methods=["POST"])
def add_session():
    new_session = GymSession(
        session_name=request.form["session_name"],
        trainer=request.form["trainer"],
        time=request.form["time"],
    )
    db.session.add(new_session)
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/delete/<int:id>")
def delete_session(id):
    session_to_delete = GymSession.query.get_or_404(id)
    db.session.delete(session_to_delete)
    db.session.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)