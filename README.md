# FaceNet AI — Smart Attendance Recognition

Real-time face detection & recognition system that auto-marks attendance, logs unknown faces, and generates intelligent reports — built with Python, OpenCV, and Flask.

🔗 **Live Demo:** [face-recognition-project-production.up.railway.app](https://face-recognition-project-production.up.railway.app/)

## 📸 Screenshots

### Home
<img width="1920" alt="FaceNet AI home page" src="<img width="1548" height="784" alt="image" src="https://github.com/user-attachments/assets/22e4b00d-6b56-4190-bbbb-3add4c95ac5a" />
" />

### Register New Face
<img width="1920" alt="Biometric enrollment - register new face" src="<img width="1182" height="1008" alt="image" src="https://github.com/user-attachments/assets/19b15f90-2dc0-4a14-a4fe-ecc75996579b" />
" />

### Live Detect
<img width="1920" alt="Live face detection screen" src="<img width="1552" height="784" alt="image" src="https://github.com/user-attachments/assets/a5e88bdf-088d-4fed-8abd-64df75d67808" />
" />

### Attendance Log
<img width="1920" alt="Attendance log with filters and export" src="<img width="1552" height="784" alt="image" src="https://github.com/user-attachments/assets/80a3a5c2-8ae0-4429-a199-99c0670a7acd" />
" />

## ✨ Features

- 🎥 **Live Face Detection** — real-time detection and recognition via webcam
- 📝 **Biometric Enrollment** — captures 25 photos per person for accurate recognition
- ✅ **Auto Attendance Marking** — recognizes registered faces and logs attendance instantly
- 🚨 **Unknown Face Alerts** — flags faces not in the system
- 📊 **Attendance Reports** — searchable/filterable log by name, ID, department, date, and status
- 📤 **Export** — download attendance records as CSV or PDF
- 🔐 **Admin Panel** — manage registered users and system settings

## 🛠️ Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python, Flask |
| Face Recognition | OpenCV, face_recognition (encodings) |
| Database | SQLite (`database.db`) |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Railway |

## 🚀 Getting Started

### Prerequisites
- Python 3.x
- Webcam (for live detection and registration)

### Installation

```bash
git clone https://github.com/rahul2648/face-recognition-system.git
cd face-recognition-system
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

On Windows, you can also just run:
```bash
run.bat
```

### Training the Model

After registering faces, generate encodings with:
```bash
python train_model.py
```

## 📁 Project Structure

```
face-recognition-system/
├── app.py              # Flask app — routes, camera feed, attendance logic
├── train_model.py       # Generates face encodings from the dataset
├── dataset/              # Captured face images per registered person
├── encodings.pkl         # Trained face encodings
├── database.db           # SQLite database (users, attendance records)
├── static/                # CSS/JS assets
├── templates/              # HTML pages (home, register, live detect, attendance, reports)
├── requirements.txt
├── run.bat
└── README.md
```

## 🔮 Future Work

- [ ] Multi-camera support
- [ ] Email/SMS alerts on unknown face detection
- [ ] Cloud storage for face datasets
- [ ] Role-based access for admin panel

## 📄 License

MIT © 2026 Rahul Maurya

## 👤 Author

**Rahul Maurya**
[LinkedIn](https://linkedin.com/in/rahul-49b402273) · [GitHub](https://github.com/rahul2648) · [Portfolio](https://rahul2648.github.io/rahul_maurya/)
