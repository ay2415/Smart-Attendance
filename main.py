import cv2
import numpy as np
import face_recognition
import os
from datetime import datetime, timedelta
from openpyxl import Workbook, load_workbook

path = 'images'
images = []
classNames = []

for filename in os.listdir(path):
    if filename.endswith(('.jpg', '.png', '.jpeg')):
        curImg = cv2.imread(f'{path}/{filename}')
        images.append(curImg)
        classNames.append(os.path.splitext(filename)[0])

def findEncodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encode = face_recognition.face_encodings(img)[0]
        encodeList.append(encode)
    return encodeList

print("Encoding known faces...")
encodeListKnown = findEncodings(images)
print("Encoding complete!")
excel_file = 'attendance_log.xlsx'
try:
    wb = load_workbook(excel_file)
    ws = wb.active
except:
    wb = Workbook()
    ws = wb.active
    ws.append(["Name", "Entry Time", "Exit Time", "Duration (mins)", "Date"])
    wb.save(excel_file)
active_students = {}  
last_seen = {}        

def mark_entry(name):
    entry_time = datetime.now()
    active_students[name] = entry_time
    print(f"{name} entered at {entry_time.strftime('%H:%M:%S')}")

def mark_exit(name):
    exit_time = datetime.now()
    entry_time = active_students[name]
    duration = exit_time - entry_time
    duration_minutes = round(duration.total_seconds() / 60, 2)

    ws.append([
        name,
        entry_time.strftime("%H:%M:%S"),
        exit_time.strftime("%H:%M:%S"),
        duration_minutes,
        entry_time.date()
    ])
    wb.save(excel_file)

    print(f"{name} exited at {exit_time.strftime('%H:%M:%S')} | Duration: {duration_minutes} min")

    del active_students[name]
    del last_seen[name]

cap = cv2.VideoCapture(0)

print("Attendance system started Press 'q' to quit.")

while True:
    success, img = cap.read()
    if not success:
        print("Failed to access camera. Check connection.")
        break

    imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    facesCurFrame = face_recognition.face_locations(imgS)
    encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

    current_time = datetime.now()

    for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
        matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
        faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
        matchIndex = np.argmin(faceDis)

        if matches[matchIndex]:
            name = classNames[matchIndex]
            last_seen[name] = current_time

            if name not in active_students:
                mark_entry(name)
            y1, x2, y2, x1 = faceLoc
            y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(img, name, (x1 + 6, y2 - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    for name in list(active_students.keys()):
        if (current_time - last_seen.get(name, current_time)).seconds > 60:
            mark_exit(name)

    cv2.imshow('AI Attendance System', img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

for name in list(active_students.keys()):
    mark_exit(name)

cap.release()
cv2.destroyAllWindows()
print("\n--- System stopped ---")
