import face_recognition
import os
import json
import numpy as np
from app import app, db, Voter


def encode_face_from_image(image_path):
    """
    Encode a face from an image file and return the encoding
    """
    try:
        image = face_recognition.load_image_file(image_path)
        face_encodings = face_recognition.face_encodings(image)

        if len(face_encodings) > 0:
            return face_encodings[0].tolist()
        else:
            print(f"❌ No face found in {image_path}")
            return None
    except Exception as e:
        print(f"❌ Error processing {image_path}: {e}")
        return None


def save_face_encoding(encoding, output_path):
    """
    Save face encoding to a JSON file
    """
    try:
        with open(output_path, 'w') as f:
            json.dump(encoding, f)
        print(f"✅ Face encoding saved to {output_path}")
        return True
    except Exception as e:
        print(f"❌ Error saving encoding: {e}")
        return False


def process_voter_faces(dataset_folder='dataset/voter_faces'):
    """
    Process all voter face images and create encodings
    """
    if not os.path.exists(dataset_folder):
        print(f"❌ Dataset folder '{dataset_folder}' not found")
        return

    os.makedirs("dataset/face_encodings", exist_ok=True)

    with app.app_context():
        voters = Voter.query.all()

        for voter in voters:
            image_path = os.path.join(dataset_folder, f"{voter.aadhaar_no}.jpg")

            if os.path.exists(image_path):
                print(f"🔍 Processing face for {voter.name} ({voter.aadhaar_no})")

                encoding = encode_face_from_image(image_path)

                if encoding is not None:
                    encoding_path = f"dataset/face_encodings/{voter.aadhaar_no}.json"

                    if save_face_encoding(encoding, encoding_path):
                        voter.face_encoding_path = encoding_path
                        db.session.commit()
                        print(f"✅ Face encoding updated for {voter.name}")
                else:
                    print(f"❌ Encoding failed for {voter.name}")

            else:
                print(f"⚠️ Photo not found: {image_path}")


def verify_face_live(known_encoding_path, live_image_path):
    """
    Verify a live captured face against stored encoding
    """
    try:
        with open(known_encoding_path, 'r') as f:
            known_encoding = np.array(json.load(f))

        live_encoding = encode_face_from_image(live_image_path)

        if live_encoding is not None:
            results = face_recognition.compare_faces(
                [known_encoding],
                np.array(live_encoding),
                tolerance=0.6
            )

            face_distance = face_recognition.face_distance(
                [known_encoding],
                np.array(live_encoding)
            )[0]

            return results[0], face_distance
        else:
            return False, 1.0

    except Exception as e:
        print(f"❌ Face verification error: {e}")
        return False, 1.0


if __name__ == '__main__':
    print("🎭 FACE ENCODING UTILITY")
    print("1. Process all voter faces")
    print("2. Verify a specific face")

    choice = input("Choose option (1 or 2): ").strip()

    if choice == '1':
        process_voter_faces()

    elif choice == '2':
        known_path = input("Enter known encoding path: ").strip()
        live_path = input("Enter live image path: ").strip()

        if os.path.exists(known_path) and os.path.exists(live_path):
            match, distance = verify_face_live(known_path, live_path)
            print(f"🤔 Face match: {match}")
            print(f"📏 Face distance: {distance:.4f}")
            print(f"✅ Verification {'PASSED' if match else 'FAILED'}")
        else:
            print("❌ One or both files not found")
    else:
        print("❌ Invalid choice")
