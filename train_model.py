# ============================================================
#  FACE RECOGNITION ATTENDANCE SYSTEM
#  train_model.py  —  Train face encodings
# ============================================================

import face_recognition
import os, pickle
from pathlib import Path

DATASET_PATH   = 'dataset'
ENCODINGS_PATH = 'encodings.pkl'

def train():
    known_encodings = []
    known_names     = []
    known_ids       = []
    known_depts     = []

    print("[INFO] Starting face encoding process...")

    for person_dir in Path(DATASET_PATH).iterdir():
        if not person_dir.is_dir():
            continue
        # Folder name format: STUDENT_ID_Full_Name
        parts = person_dir.name.split('_', 1)
        student_id = parts[0]
        name       = parts[1].replace('_', ' ') if len(parts) > 1 else person_dir.name

        for img_path in person_dir.glob('*.jpg'):
            print(f"  Processing: {img_path}")
            img   = face_recognition.load_image_file(str(img_path))
            locs  = face_recognition.face_locations(img, model='hog')
            encs  = face_recognition.face_encodings(img, locs)
            for enc in encs:
                known_encodings.append(enc)
                known_names.append(name)
                known_ids.append(student_id)
                known_depts.append('')   # Pull from DB in production

    data = {
        'encodings': known_encodings,
        'names':     known_names,
        'ids':       known_ids,
        'depts':     known_depts
    }

    with open(ENCODINGS_PATH, 'wb') as f:
        pickle.dump(data, f)

    print(f"\n[SUCCESS] Trained {len(known_encodings)} face(s) for {len(set(known_names))} person(s)")
    print(f"[SUCCESS] Encodings saved to: {ENCODINGS_PATH}")

if __name__ == '__main__':
    train()
