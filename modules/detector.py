"""
detector.py — People Detection using YOLOv8

This module loads a pretrained YOLOv8 model and detects people
in video frames. It returns bounding boxes and an annotated frame.
"""

from ultralytics import YOLO
import cv2


# Load the YOLOv8 nano model (lightweight and fast).
# The model weights are downloaded automatically on the first run.
model = YOLO("yolov8n.pt")

# COCO class ID for 'person' is 0
PERSON_CLASS_ID = 0


def detect_people(frame):
    """
    Detect people in a single video frame.

    Args:
        frame: A BGR image (NumPy array) from OpenCV.

    Returns:
        boxes:          List of bounding boxes [(x1, y1, x2, y2), ...].
        annotated_frame: The frame with bounding boxes drawn on it.
        count:          Number of people detected.
    """
    # Run YOLO detection on the frame
    # verbose=False suppresses per-frame console output
    results = model(frame, verbose=False)

    boxes = []

    # Loop through the detections in the first (and only) result
    for result in results:
        for box in result.boxes:
            # Get the class ID of this detection
            class_id = int(box.cls[0])

            # Keep only 'person' detections
            if class_id == PERSON_CLASS_ID:
                # Get bounding box coordinates as integers
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])

                boxes.append((x1, y1, x2, y2))

                # Draw a green rectangle around each person
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                # Put the confidence score above the box
                label = f"Person {confidence:.2f}"
                cv2.putText(
                    frame, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
                )

    # Count of people detected
    count = len(boxes)

    # Put the total count on the top-left corner of the frame
    cv2.putText(
        frame, f"People: {count}", (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2
    )

    return boxes, frame, count
