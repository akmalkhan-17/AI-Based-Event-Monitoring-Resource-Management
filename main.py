"""
main.py — CLI Entry Point for the Analysis Pipeline

Run this script from the command line to process a video:
    python main.py --video path/to/video.mp4
    python main.py --url https://youtube.com/watch?v=...

It will:
  1. Detect and count people in each frame (YOLOv8).
  2. Calculate crowd density and risk scores.
  3. Allocate guards and estimate resource demand.
  4. Save an annotated video and a CSV of results to the 'output/' folder.
"""

import argparse
import os
import pandas as pd

from modules.tracker import process_video
from modules.risk import calculate_risk
from modules.resources import allocate_guards, estimate_resources
from modules.downloader import download_video


def run_pipeline(video_path, output_dir="output"):
    """
    Run the full analysis pipeline on a video file.

    Args:
        video_path: Path to the input video.
        output_dir: Directory to save results.

    Returns:
        df:                Pandas DataFrame with all results.
        output_video_path: Path to the annotated output video.
    """
    # --- Step 1: Process video and count people per frame ---
    print("\n[Step 1/3] Processing video and detecting people...")
    df, output_video_path = process_video(video_path, output_dir)

    if df.empty:
        print("No frames were processed. Please check the video file.")
        return df, output_video_path

    # --- Step 2: Calculate risk scores ---
    print("[Step 2/3] Calculating crowd density and risk scores...")
    df = calculate_risk(df)

    # --- Step 3: Allocate resources ---
    print("[Step 3/3] Allocating guards and estimating resources...")
    df = allocate_guards(df, total_guards=20)
    df = estimate_resources(df)

    # --- Save results to CSV ---
    csv_path = os.path.join(output_dir, "results.csv")
    df.to_csv(csv_path, index=False)
    print(f"\nResults saved to: {csv_path}")
    print(f"Output video saved to: {output_video_path}")

    # --- Print a summary ---
    print("\n" + "=" * 50)
    print("ANALYSIS SUMMARY")
    print("=" * 50)
    print(f"Total frames analyzed : {len(df)}")
    print(f"Max people detected   : {df['people_count'].max()}")
    print(f"Avg people per frame  : {df['people_count'].mean():.1f}")
    print(f"Max risk score        : {df['risk_score'].max():.3f}")
    print(f"Overall risk level    : {df['risk_level'].mode()[0]}")
    print(f"Total guards          : 20")
    print(f"Peak water demand     : {df['water_demand'].max():.1f} liters")
    print(f"Peak food demand      : {df['food_demand'].max():.1f} meals")
    print("=" * 50)

    return df, output_video_path


if __name__ == "__main__":
    # Set up command-line argument parsing
    parser = argparse.ArgumentParser(
        description="AI-Based Event Monitoring & Resource Management System"
    )
    parser.add_argument(
        "--video", type=str, default=None,
        help="Path to the input video file (e.g., cctv_footage.mp4)"
    )
    parser.add_argument(
        "--url", type=str, default=None,
        help="URL of the video (YouTube link or direct video URL)"
    )
    parser.add_argument(
        "--output", type=str, default="output",
        help="Output directory (default: output/)"
    )

    args = parser.parse_args()

    # Must provide either --video or --url
    if not args.video and not args.url:
        print("Error: Please provide either --video or --url.")
        print("  python main.py --video path/to/video.mp4")
        print("  python main.py --url https://youtube.com/watch?v=...")
        exit(1)

    # Determine the video path
    if args.url:
        # Download the video from the URL
        print(f"Downloading video from URL: {args.url}")
        video_path = download_video(args.url)
    else:
        video_path = args.video
        if not os.path.isfile(video_path):
            print(f"Error: Video file not found: {video_path}")
            exit(1)

    # Run the full pipeline
    run_pipeline(video_path, args.output)
