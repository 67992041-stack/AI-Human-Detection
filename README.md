
# AI Human Detection System

## Project Overview

This project is an AI-based human detection system
using YOLOv8n and two cameras.

The system is designed to use:
- PC Webcam
- ESP32-CAM

YOLOv8n runs on the PC to detect humans from
both camera streams.

## Features

- Dual camera support
- Real-time human detection
- Person detection
- Bounding box visualization
- Confidence score
- People counting

## Hardware

- Laptop / PC
- PC Webcam
- AI Thinker ESP32-CAM
- ESP32-CAM-MB

## Software

- Python 3.13
- OpenCV
- Ultralytics YOLOv8n
- Arduino IDE
- Visual Studio Code

## Project Structure

- PC: Python application and AI detection
- ESP32-CAM: Camera streaming firmware

## Installation

Install the required libraries:

pip install -r requirements.txt

## Run

python dual_camera_yolo.py

## AI Model

YOLOv8n

Detection class:
Person (Class ID: 0)

## Project Status

Development in progress.
