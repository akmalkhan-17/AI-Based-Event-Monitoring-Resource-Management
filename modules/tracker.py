"""
tracker.py — Video Processing & People Count Tracking

This module reads a video file frame by frame, runs the people
detector on each frame, and collects the per-frame people count
into a Pandas DataFrame (time-series data).

It also saves an output video with bounding boxes drawn.
"""

import os
import cv2
import pandas as pd
from modules.detector import detect_people


def process_video(video_path, output_dir="output"):
    """
    Process an entire video: detect people in every frame, save
    the annotated video, and return a DataFrame of per-frame counts.

    Args:
        video_path:  Path to the input video file.
        output_dir:  Directory to save output files.

    Returns:
        df:               Pandas DataFrame with columns
                          [frame, timestamp_sec, people_count].
        output_video_path: Path to the saved annotated video.
    """
    # Create the output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Open the video file
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")

    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"Video: {video_path}")
    print(f"Resolution: {width}x{height}, FPS: {fps:.1f}, Frames: {total_frames}")

    # Set up the output video writer (MP4 format)
    output_video_path = os.path.join(output_dir, "output_video.mp4")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

    # List to store per-frame data
    records = []

    frame_number = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break  # End of video

        # Detect people in this frame
        boxes, annotated_frame, count = detect_people(frame)

        # Calculate the timestamp in seconds
        timestamp_sec = frame_number / fps if fps > 0 else 0

        # Save the data for this frame
        records.append({
            "frame": frame_number,
            "timestamp_sec": round(timestamp_sec, 2),
            "people_count": count
        })

        # Write the annotated frame to the output video
        out.write(annotated_frame)

        frame_number += 1

        # Print progress every 30 frames
        if frame_number % 30 == 0:
            print(f"  Processed {frame_number}/{total_frames} frames...")

    # Release video resources
    cap.release()
    out.release()

    print(f"  Done! Processed {frame_number} frames total.")

    # Convert the list of records into a Pandas DataFrame
    df = pd.DataFrame(records)

    return df, output_video_path
