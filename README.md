# AI Attendance System

This project uses face recognition to automatically mark attendance.  
It detects faces from a webcam or CCTV feed, records entry and exit times, and calculates how long each person stayed.  
All data is saved in an Excel file named `attendance_log.xlsx`.

To use it:

1. Add clear face images to the `images` folder.
2. Install the required libraries using `pip install -r requirements.txt`.
3. Run the program with `python main.py`.
4. The system will log entry, exit, and duration automatically.

Each image file name is used as the person’s name in the attendance log.
