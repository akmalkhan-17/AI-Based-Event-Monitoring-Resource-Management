"""
dashboard.py — Streamlit Dashboard for Visualization

Run this with:
    streamlit run dashboard.py

Features:
  - Upload a video file OR paste a video URL
  - Run the full analysis pipeline
  - View: output video, people count chart, risk chart,
          guard allocation, resource estimates, and data table
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
import tempfile

from main import run_pipeline
from modules.downloader import download_video


# ─── Page Configuration ───
st.set_page_config(
    page_title="AI Event Monitoring System",
    page_icon="📹",
    layout="wide"
)

st.title("📹 AI-Based Event Monitoring & Resource Management")
st.markdown("Upload a video **or paste a URL** to detect people, assess crowd risk, and estimate resource needs.")

# ─── Sidebar: Input Method ───
st.sidebar.header("📂 Video Input")
input_method = st.sidebar.radio(
    "Choose input method:",
    ["Upload File", "Paste URL"]
)

temp_video_path = None

if input_method == "Upload File":
    uploaded_file = st.sidebar.file_uploader(
        "Choose a video file", type=["mp4", "avi", "mov", "mkv"]
    )
    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
            tmp.write(uploaded_file.read())
            temp_video_path = tmp.name

else:  # Paste URL
    video_url = st.sidebar.text_input(
        "Enter video URL",
        placeholder="https://youtube.com/watch?v=... or direct .mp4 link"
    )
    if video_url:
        if st.sidebar.button("🔗 Download & Analyze"):
            with st.spinner("⬇️ Downloading video from URL..."):
                try:
                    temp_video_path = download_video(video_url)
                    st.sidebar.success("Download complete!")
                except Exception as e:
                    st.sidebar.error(f"Download failed: {e}")
                    temp_video_path = None

if temp_video_path is not None:
    # Create a temporary output directory
    output_dir = tempfile.mkdtemp()

    # ─── Run the Pipeline ───
    with st.spinner("🔍 Analyzing video... This may take a moment."):
        df, output_video_path = run_pipeline(temp_video_path, output_dir)

    if df.empty:
        st.error("No frames were processed. Please check the video file.")
    else:
        # ─── Key Metrics (top row) ───
        st.header("📊 Key Metrics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Max People Detected", int(df["people_count"].max()))
        col2.metric("Avg People / Frame", f"{df['people_count'].mean():.1f}")
        col3.metric("Peak Risk Score", f"{df['risk_score'].max():.2f}")
        col4.metric("Overall Risk Level", df["risk_level"].mode()[0])

        st.divider()

        # ─── Output Video ───
        st.header("🎥 Processed Video")
        if os.path.exists(output_video_path):
            st.video(output_video_path)
        else:
            st.warning("Output video not found.")

        st.divider()

        # ─── Charts ───
        st.header("📈 Crowd Analysis Charts")

        # Chart 1: People Count Over Time
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("People Count Over Time")
            fig1, ax1 = plt.subplots(figsize=(8, 4))
            ax1.plot(df["timestamp_sec"], df["people_count"],
                     color="#2196F3", linewidth=1.5)
            ax1.fill_between(df["timestamp_sec"], df["people_count"],
                             alpha=0.2, color="#2196F3")
            ax1.set_xlabel("Time (seconds)")
            ax1.set_ylabel("People Count")
            ax1.set_title("People Detected Per Frame")
            ax1.grid(True, alpha=0.3)
            st.pyplot(fig1)

        # Chart 2: Risk Score Over Time
        with chart_col2:
            st.subheader("Risk Score Over Time")
            fig2, ax2 = plt.subplots(figsize=(8, 4))

            # Color the line based on risk level
            colors = df["risk_level"].map({
                "Low": "#4CAF50",
                "Medium": "#FF9800",
                "High": "#F44336",
                "Critical": "#9C27B0"
            })
            ax2.scatter(df["timestamp_sec"], df["risk_score"],
                        c=colors, s=10, alpha=0.7)
            ax2.set_xlabel("Time (seconds)")
            ax2.set_ylabel("Risk Score")
            ax2.set_title("Risk Score Per Frame")
            ax2.set_ylim(0, 1.05)
            ax2.grid(True, alpha=0.3)

            # Add threshold lines
            ax2.axhline(y=0.25, color="#4CAF50", linestyle="--", alpha=0.5, label="Low")
            ax2.axhline(y=0.50, color="#FF9800", linestyle="--", alpha=0.5, label="Medium")
            ax2.axhline(y=0.75, color="#F44336", linestyle="--", alpha=0.5, label="High")
            ax2.legend(loc="upper right", fontsize=8)
            st.pyplot(fig2)

        st.divider()

        # ─── Resource Allocation ───
        st.header("🛡️ Resource Allocation")

        res_col1, res_col2 = st.columns(2)

        with res_col1:
            st.subheader("Guard Allocation Over Time")
            fig3, ax3 = plt.subplots(figsize=(8, 4))
            ax3.bar(df["timestamp_sec"], df["guards_allocated"],
                    color="#FF5722", width=max(0.03, df["timestamp_sec"].max() / len(df)),
                    alpha=0.7)
            ax3.set_xlabel("Time (seconds)")
            ax3.set_ylabel("Guards Allocated")
            ax3.set_title("Security Guard Distribution")
            ax3.grid(True, alpha=0.3)
            st.pyplot(fig3)

        with res_col2:
            st.subheader("Resource Demand Estimates")
            fig4, ax4 = plt.subplots(figsize=(8, 4))
            ax4.plot(df["timestamp_sec"], df["water_demand"],
                     label="Water (liters)", color="#03A9F4", linewidth=1.5)
            ax4.plot(df["timestamp_sec"], df["food_demand"],
                     label="Food (meals)", color="#8BC34A", linewidth=1.5)
            ax4.set_xlabel("Time (seconds)")
            ax4.set_ylabel("Demand")
            ax4.set_title("Water & Food Demand Over Time")
            ax4.legend()
            ax4.grid(True, alpha=0.3)
            st.pyplot(fig4)

        st.divider()

        # ─── Summary Table ───
        st.header("📋 Detailed Results")

        # Show summary statistics
        summary_col1, summary_col2, summary_col3 = st.columns(3)
        with summary_col1:
            st.metric("Total Guards Available", 20)
        with summary_col2:
            st.metric("Peak Water Demand", f"{df['water_demand'].max():.1f} L")
        with summary_col3:
            st.metric("Peak Food Demand", f"{df['food_demand'].max():.1f} meals")

        # Show the full data table
        st.subheader("Frame-by-Frame Data")
        st.dataframe(df, use_container_width=True, height=400)

        # ─── Download Button ───
        csv_data = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv_data,
            file_name="event_monitoring_results.csv",
            mime="text/csv"
        )

    # Clean up temporary video file
    os.unlink(temp_video_path)

else:
    # ─── Welcome Screen ───
    st.info("👈 Upload a video file or paste a URL from the sidebar to get started!")

    st.markdown("""
    ### How It Works
    1. **Upload** a pre-recorded video (MP4, AVI, MOV, MKV) **or paste a URL** (YouTube, direct link).
    2. The system uses **YOLOv8** to detect and count people in each frame.
    3. It calculates **crowd density** and a **risk score** per frame.
    4. Based on risk, it **allocates security guards** (out of 20 total).
    5. It estimates **water** (0.5 L/person) and **food** (0.6 meals/person) demand.
    6. View charts, metrics, and download the results as CSV.
    """)
