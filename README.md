# AI Human Detection System

An AI-based Human Detection System using YOLO, Python, OpenCV, and ESP32-CAM.

## 1. Project Overview

This project is designed to detect humans using an AI-based computer vision system.

The system uses:
- **ESP32-CAM:** Captures images and streams live video over Wi-Fi.
- **PC / Laptop:** Receives camera images and runs the AI detection program.
- **YOLO:** Detects humans in images and video.
- **Python and OpenCV:** Handle image processing and camera input.

## 2. System Architecture

```text
       ESP32-CAM
     (Camera Module)
            |
            | Wi-Fi
            v
       PC / Laptop
            |
            v
      Python + OpenCV
            |
            v
        YOLO Model
            |
            v
     Human Detection
```

## 3. Project Structure

```text
AI-Human-Detection/
│
├── ESP32-CAM/
│   └── esp32cam_yolo.ino
│
├── PC/
│   ├── dual_camera_yolo.py
│   ├── human_detection.py
│   ├── test_camera.py
│   └── requirements.txt
│
├── .gitignore
└── README.md
```

## 4. Hardware Requirements

- AI Thinker ESP32-CAM
- ESP32-CAM-MB
- USB cable
- PC or Laptop
- Wi-Fi connection

## 5. Software Requirements

- Python
- Arduino IDE
- Visual Studio Code
- OpenCV
- Ultralytics YOLO
- NumPy

## 6. Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/67992041-stack/AI-Human-Detection.git
```

### Step 2: Install Python Dependencies

Open the terminal inside the PC folder:

```bash
cd PC
pip install -r requirements.txt
```

### Step 3: Configure ESP32-CAM

1. Open `ESP32-CAM/esp32cam_yolo.ino` in Arduino IDE.
2. Select the AI Thinker ESP32-CAM board.
3. Enter your Wi-Fi name and password in the code.
4. Upload the program to ESP32-CAM.

### Step 4: Run Human Detection

Run the PC detection program:

```bash
python human_detection.py
```

For the dual-camera program:

```bash
python dual_camera_yolo.py
```

## 7. How It Works

1. ESP32-CAM captures images.
2. ESP32-CAM sends live video through Wi-Fi.
3. The PC receives camera images.
4. YOLO processes the images.
5. The system identifies humans in the camera view.

## 8. Project Goal

The goal of this project is to develop an AI-based human detection system using affordable hardware and open-source software.

## 9. Developer

AI Human Detection Project

**Repository:**  
https://github.com/67992041-stack/AI-Human-Detection
