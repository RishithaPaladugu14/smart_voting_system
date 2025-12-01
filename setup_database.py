import os
from app import app, db, Voter, Candidate, AdminUser
from werkzeug.security import generate_password_hash

def setup_database():
    """Initialize the database with sample data"""

    with app.app_context():

        # ✅ OLD DATA CLEAN
        db.drop_all()
        db.create_all()

        # ✅ CREATE ADMIN
        if not AdminUser.query.filter_by(username='admin').first():
            admin = AdminUser(
                username='admin',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(admin)
            print("✅ Admin user created: admin / admin123")

        # ✅ CREATE CANDIDATES (PATH FIXED)
        candidates_data = [
            {
                'name': 'Rahul Sharma',
                'party_name': 'Bharatiya Janata Party',
                'symbol_image_path': 'static/images/symbols/lotus.png'
            },
            {
                'name': 'Priya Singh',
                'party_name': 'Indian National Congress',
                'symbol_image_path': 'static/images/symbols/hand.png'
            },
            {
                'name': 'Amit Kumar',
                'party_name': 'Aam Aadmi Party',
                'symbol_image_path': 'static/images/symbols/broom.png'
            },
            {
                'name': 'Deepa Patel',
                'party_name': 'Bahujan Samaj Party',
                'symbol_image_path': 'static/images/symbols/elephant.png'
            }
        ]

        for candidate_data in candidates_data:
            db.session.add(Candidate(**candidate_data))

        # ✅ CREATE VOTERS — YOUR NAMES ONLY ✅
        voters_data = [
            {
                'name': 'Rishitha',
                'aadhaar_no': '123456789012',
                'voter_id_no': 'ABC1234567',
                'mobile_no': '8688825969',
                'face_encoding_path': 'dataset/face_encodings/123456789012.json'
            },
            {
                'name': 'Pranay',
                'aadhaar_no': '234567890123',
                'voter_id_no': 'XYZ2345678',
                'mobile_no': '9703663994',
                'face_encoding_path': 'dataset/face_encodings/234567890123.json'
            },
            {
                'name': 'Vamsi',
                'aadhaar_no': '345678901234',
                'voter_id_no': 'DEF3456789',
                'mobile_no': '7654321098',
                'face_encoding_path': 'dataset/face_encodings/345678901234.json'
            }
        ]

        for voter_data in voters_data:
            db.session.add(Voter(**voter_data))

        db.session.commit()

        print("✅ Sample data inserted successfully!")
        print("📊 Candidates created:", Candidate.query.count())
        print("👥 Voters created:", Voter.query.count())


if __name__ == '__main__':
    # ✅ Create necessary folders
    os.makedirs('database', exist_ok=True)
    os.makedirs('dataset/face_encodings', exist_ok=True)
    os.makedirs('static/images/symbols', exist_ok=True)

    setup_database()
