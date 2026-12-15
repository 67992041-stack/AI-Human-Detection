# Avatar Dance Workout 3D

A browser-based 3D dance workout game. A webcam tracks the player's pose, and a 3D avatar copies the movements in real time, with the player's live face shown on the avatar's head.

## 1. Project Overview

The system uses:
- **Webcam:** Captures the player's body and face.
- **MediaPipe Pose Landmarker:** Detects body landmarks (arms, legs, torso, head).
- **Three.js:** Renders the 3D avatar (orange shirt, dark pants) and the dance floor.
- **Live camera preview:** Shown in the same window with a skeleton overlay.

Features:
- Avatar moves its arms, legs, and torso following the player (mirror view)
- Live face from the webcam is mapped onto the avatar's head
- Dance energy bar, timer, and score
- Press `Q` or `ESC` to close the program

## 2. System Architecture

```text
          Webcam
             |
             v
   Browser (getUserMedia)
        |           |
        v           v
  MediaPipe Pose   Face crop
  (33 landmarks)   (video texture)
        |           |
        v           v
      Three.js 3D Avatar
             |
             v
   Avatar + Live Camera View
```

## 3. Project Structure

```text
avatar-dance-workout-3d/
│
├── index.html
├── .gitignore
└── README.md
```

## 4. Requirements

- Webcam
- Chrome or Edge (latest version)
- Internet connection (loads Three.js and MediaPipe from CDN)
- Open the page over `http://localhost` or `https://` (camera is blocked on `file://`)

## 5. How to Run

### Option A: Local server

```bash
cd avatar-dance-workout-3d
python -m http.server 8000
```

Open `http://localhost:8000` in Chrome or Edge, click **เริ่มเล่น**, and allow camera access.

### Option B: GitHub Pages

Enable GitHub Pages for this repository (Settings -> Pages -> branch `main`, folder `/ (root)`), then open:

```text
https://67992041-stack.github.io/AI-Human-Detection/avatar-dance-workout-3d/
```

## 6. Controls

| Key | Action |
|-----|--------|
| `Q` | Close the program (stops the camera) |
| `ESC` | Close the program (stops the camera) |

## 7. Tips

- Stand about 2 meters from the camera so your full body is visible.
- Use good lighting and avoid a cluttered background.
- Close other apps that use the camera (Zoom, Teams, LINE).

## 8. Troubleshooting

| Problem | Solution |
|---------|----------|
| Camera does not open | Run through `localhost` or `https`, and allow camera permission |
| "Camera in use" message | Close other programs using the camera |
| Avatar moves incorrectly | Step back so the full body is visible, improve lighting |
| Page is blank | Check the internet connection (CDN libraries) |

## 9. Technologies

- HTML, CSS, JavaScript
- Three.js
- MediaPipe Tasks Vision (Pose Landmarker)
