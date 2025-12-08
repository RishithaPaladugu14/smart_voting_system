from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import datetime
from datetime import timedelta
import random
import os
import json
import base64
import numpy as np
import cv2
import face_recognition
from config import Config

# ------------------------------------------------------------------------------
# APP & DB SETUP
# ------------------------------------------------------------------------------
app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

# ------------------------------------------------------------------------------
# DATABASE MODELS
# ------------------------------------------------------------------------------
class Voter(db.Model):
    __tablename__ = "voters"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    aadhaar_no = db.Column(db.String(12), unique=True, nullable=False)
    voter_id_no = db.Column(db.String(10), unique=True, nullable=False)
    mobile_no = db.Column(db.String(10), nullable=False)
    face_encoding_path = db.Column(db.String(200))
    has_voted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class OTPSession(db.Model):
    __tablename__ = "otp_sessions"
    id = db.Column(db.Integer, primary_key=True)
    aadhaar_no = db.Column(db.String(12), nullable=False)
    voter_id_no = db.Column(db.String(10), nullable=False)
    otp_code = db.Column(db.String(6), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    attempts = db.Column(db.Integer, default=0)

class Candidate(db.Model):
    __tablename__ = "candidates"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    party_name = db.Column(db.String(100), nullable=False)
    symbol_image_path = db.Column(db.String(200))

class Vote(db.Model):
    __tablename__ = "votes"
    id = db.Column(db.Integer, primary_key=True)
    voter_id = db.Column(db.Integer, db.ForeignKey("voters.id"), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("candidates.id"), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Feedback(db.Model):
    __tablename__ = "feedback"
    id = db.Column(db.Integer, primary_key=True)
    voter_id = db.Column(db.Integer, db.ForeignKey("voters.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)  # 🆕 ADD THIS
    voter = db.relationship("Voter", backref=db.backref("feedback_entries", lazy=True))


class AdminUser(db.Model):
    __tablename__ = "admin_users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password_hash = db.Column(db.String(200))

# ------------------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------------------
def generate_otp():
    return str(random.randint(100000, 999999))

def is_otp_valid(otp):
    if not otp:
        return False
    if otp.is_used:
        return False
    if datetime.datetime.utcnow() > otp.expires_at:
        return False
    if otp.attempts >= app.config["MAX_OTP_ATTEMPTS"]:
        return False
    return True

def load_face_encoding(path):
    try:
        with open(path, "r") as f:
            return np.array(json.load(f))
    except:
        return None

def decode_image_from_base64(data):
    try:
        b64 = data.split(",")[1]
        img_bytes = base64.b64decode(b64)
        nparr = np.frombuffer(img_bytes, np.uint8)
        return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    except:
        return None

# ------------------------------------------------------------------------------
# ROUTES
# ------------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

# ---------------- VOTER LOGIN ----------------
@app.route("/voter/login", methods=["GET", "POST"])
def voter_login():
    if request.method == "POST":
        aadhaar = request.form.get("aadhaar_no")
        voter_id = request.form.get("voter_id_no")

        voter = Voter.query.filter_by(aadhaar_no=aadhaar, voter_id_no=voter_id).first()
        if not voter:
            flash("Voter Not Found", "error")
            return render_template("voter_login.html")

        if voter.has_voted:
            flash("Already voted", "error")
            return render_template("voter_login.html")

        otp_code = generate_otp()
        otp = OTPSession(
            aadhaar_no=aadhaar,
            voter_id_no=voter_id,
            otp_code=otp_code,
            expires_at=datetime.datetime.utcnow() + timedelta(minutes=5)
        )
        db.session.add(otp)
        db.session.commit()

        session["voter_id"] = voter.id
        session["otp_session_id"] = otp.id

        print("✅ OTP:", otp_code)
        return redirect(url_for("otp_verify"))

    return render_template("voter_login.html")

# ---------------- OTP VERIFY ----------------
@app.route("/otp/verify", methods=["GET", "POST"])
def otp_verify():
    otp = db.session.get(OTPSession, session.get("otp_session_id"))

    if request.method == "POST":
        user_otp = request.form.get("otp_code")

        if is_otp_valid(otp) and user_otp == otp.otp_code:
            otp.is_used = True
            db.session.commit()
            session["otp_verified"] = True
            return redirect(url_for("face_scan"))
        else:
            otp.attempts += 1
            db.session.commit()
            flash("Invalid OTP", "error")

    return render_template("otp_verification.html")

# ---------------- FACE SCAN ----------------
@app.route("/face/scan")
def face_scan():
    return render_template("face_scan.html")

# ---------------- FACE VERIFY API ----------------
@app.route("/api/face/verify", methods=["POST"])
def api_face_verify():
    voter = db.session.get(Voter, session["voter_id"])
    encoding = load_face_encoding(voter.face_encoding_path)

    data = request.get_json()
    frame = decode_image_from_base64(data.get("image"))

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    enc = face_recognition.face_encodings(rgb)

    if not enc:
        session["face_verified"] = False
        return jsonify({"success": False})

    match = face_recognition.compare_faces([encoding], enc[0], 0.45)[0]

    session["face_verified"] = bool(match)
    return jsonify({"success": bool(match)})

# ---------------- VOTE CAST ----------------
@app.route("/vote/cast", methods=["GET", "POST"])
def vote_cast():
    if not session.get("face_verified"):
        return redirect(url_for("voter_login"))

    voter = db.session.get(Voter, session["voter_id"])
    candidates = Candidate.query.all()

    if request.method == "POST":
        cid = request.form.get("candidate_id")
        voter.has_voted = True
        vote = Vote(voter_id=voter.id, candidate_id=cid)
        db.session.add(vote)
        db.session.commit()
        session["vote_cast"] = True
        return redirect(url_for("vote_success"))

    return render_template("vote_casting.html", candidates=candidates)

# ---------------- VOTE SUCCESS + FEEDBACK ----------------
@app.route("/vote/success", methods=["GET", "POST"])
def vote_success():
    voter = db.session.get(Voter, session["voter_id"])
    if request.method == "POST":
        fb = Feedback(
            voter_id=voter.id,
            rating=request.form.get("rating"),
            comments=request.form.get("comments")
        )
        db.session.add(fb)
        db.session.commit()
        print("✅ FEEDBACK:", fb.comments)

    return render_template("vote_success.html")

# ---------------- ADMIN ----------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username") or ""
        password = request.form.get("password") or ""

        admin = AdminUser.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            session["admin_logged_in"] = True
            session["admin_username"] = admin.username
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid admin credentials", "error")

    return render_template("admin_login.html")
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    total_voters = Voter.query.count()
    total_votes = Vote.query.count()
    voted_percentage = (total_votes / total_voters * 100) if total_voters else 0

    candidate_stats = (
        db.session.query(
            Candidate.name,
            Candidate.party_name,
            db.func.count(Vote.id).label("vote_count"),
        )
        .outerjoin(Vote)
        .group_by(Candidate.id)
        .all()
    )

    recent_feedback = (
        Feedback.query.join(Voter)
        .order_by(Feedback.created_at.desc())   # created_at use chesthunam
        .limit(10)
        .all()
    )

    return render_template(
        "admin_dashboard.html",
        total_voters=total_voters,
        total_votes=total_votes,
        voted_percentage=round(voted_percentage, 2),
        candidate_stats=candidate_stats,
        recent_feedback=recent_feedback,
    )


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    session.pop("admin_username", None)
    flash("Logged out successfully.", "success")
    return redirect(url_for("admin_login"))


# ------------------------------------------------------------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
