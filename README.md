# AI-Based Event Monitoring & Resource Management System

A simple Python system that uses **YOLOv8** to detect people in CCTV footage,
assess crowd risk, allocate security resources, and estimate demand — with a
**Streamlit** dashboard for visualization.

---

## 📁 Project Structure

```
session project/
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── main.py                 # CLI entry point
├── dashboard.py            # Streamlit dashboard
└── modules/
    ├── __init__.py
    ├── detector.py          # YOLOv8 people detection
    ├── tracker.py           # Video processing & counting
    ├── risk.py              # Crowd density & risk scoring
    └── resources.py         # Guard allocation & resource estimation
```

---

## ⚙️ Installation

### 1. Prerequisites
- **Python 3.8+** installed
- **pip** package manager
- Internet connection (for downloading YOLOv8 model weights on first run)

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs: `ultralytics`, `opencv-python`, `numpy`, `pandas`, `matplotlib`, `streamlit`.

---

## 🚀 Usage

### Option A: Command Line

```bash
python main.py --video path/to/your_video.mp4
```

This will:
- Process the video and detect people in each frame.
- Save the annotated video to `output/output_video.mp4`.
- Save results to `output/results.csv`.
- Print a summary to the console.

### Option B: Streamlit Dashboard

```bash
streamlit run dashboard.py
```

Then open the URL shown in the terminal (usually `http://localhost:8501`).
Upload a video file and the dashboard will display:
- Processed video with bounding boxes
- People count over time chart
- Risk score chart
- Guard allocation chart
- Water & food demand chart
- Downloadable CSV results

---

## 📐 How It Works

| Step | Module | Description |
|------|--------|-------------|
| 1 | `detector.py` | Uses YOLOv8 nano model to detect people in each frame |
| 2 | `tracker.py` | Iterates through video frames, collects per-frame people count |
| 3 | `risk.py` | Calculates crowd density and risk score (0–1) |
| 4 | `resources.py` | Allocates guards (out of 20) and estimates water/food demand |

### Risk Score Formula
```
risk_score = 0.6 × normalized_density + 0.4 × normalized_count_change
```

### Resource Formulas
```
water_demand = people_count × 0.5 liters
food_demand  = people_count × 0.6 meals
```

---

## 📝 Notes

- The YOLOv8 nano model (`yolov8n.pt`) is downloaded automatically on first run.
- No GPU is required — the model runs on CPU (slower but works everywhere).
- For faster processing, use a shorter video or a machine with a GPU.
