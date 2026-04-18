"""
AttentionX – AI Viral Clip Generator
A Streamlit web app that transforms long-form videos into short viral clips.
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
from utils.transcriber import transcribe_video
from utils.analyzer import detect_best_segment, calculate_viral_score
from utils.editor_fixed import create_vertical_clip, get_video_info
from utils.title_generator import generate_title

# ============================================================================
# CONFIGURATION & SETUP
# ============================================================================

# Page configuration
st.set_page_config(
    page_title="AttentionX – AI Viral Clip Generator",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    /* Main title styling */
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem 0;
    }

    /* Subtitle styling */
    .subtitle {
        font-size: 1.2rem;
        text-align: center;
        color: #6b7280;
        margin-bottom: 2rem;
    }

    /* Card styling */
    .card {
        background: #ffffff;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin: 1rem 0;
    }

    /* Viral score card */
    .viral-score {
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        font-size: 1rem;
    }

    /* Progress indicator */
    .progress-container {
        text-align: center;
        padding: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE MANAGEMENT
# ============================================================================

if 'transcript' not in st.session_state:
    st.session_state.transcript = None

if 'video_path' not in st.session_state:
    st.session_state.video_path = None

if 'output_path' not in st.session_state:
    st.session_state.output_path = None

if 'viral_score' not in st.session_state:
    st.session_state.viral_score = None

if 'suggested_title' not in st.session_state:
    st.session_state.suggested_title = None


# ============================================================================
# UI COMPONENTS
# ============================================================================

def show_header():
    """Display the header section with title and branding."""
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1 class="main-title">🎬 AttentionX</h1>
        <p class="subtitle">AI-Powered Viral Clip Generator</p>
        <p style="color: #9ca3af; font-size: 0.9rem;">
            ✨ Transform any video into a viral-ready clip in seconds
        </p>
    </div>
    """, unsafe_allow_html=True)


def show_upload_section():
    """Display the video upload section."""
    st.markdown("### 📤 Upload Your Video")

    # File uploader widget
    uploaded_file = st.file_uploader(
        "Choose a video file (mp4, mov, avi)",
        type=['mp4', 'mov', 'avi'],
        help="Supported formats: MP4, MOV, AVI"
    )

    return uploaded_file


def show_settings_section():
    """Display platform and duration settings."""
    col1, col2 = st.columns(2)

    with col1:
        platform = st.selectbox(
            "📱 Platform",
            ["Instagram Reels", "TikTok", "YouTube Shorts"],
            help="Select your target platform"
        )

    with col2:
        duration = st.selectbox(
            "⏱️ Clip Duration",
            [15, 30, 45, 60],
            help="Select desired clip length in seconds"
        )

    return platform, duration


def show_generate_button():
    """Display the generate button."""
    return st.button(
        "🚀 Generate Viral Clip",
        use_container_width=True,
        help="Click to generate your viral clip"
    )


def show_progress(message):
    """Display a progress indicator with message."""
    st.markdown(f"""
    <div class="progress-container">
        <p style="font-size: 1.1rem; color: #6b7280;">{message}</p>
    </div>
    """, unsafe_allow_html=True)
    return st.progress(0)


def show_transcript_preview(transcript):
    """Display the transcript preview card."""
    st.markdown("### 📝 Transcript Preview")
    st.markdown(f"""
    <div class="card" style="max-height: 200px; overflow-y: auto;">
        <p style="line-height: 1.6; color: #374151;">{transcript}</p>
    </div>
    """, unsafe_allow_html=True)


def show_viral_score_card(score):
    """Display the viral score card."""
    st.markdown("### 🔥 Viral Score")
    st.markdown(f"""
    <div class="card">
        <p class="viral-score">{score}%</p>
        <p style="text-align: center; color: #6b7280;">Viral Potential</p>
    </div>
    """, unsafe_allow_html=True)


def show_title_card(title):
    """Display the suggested title card."""
    st.markdown("### ✨ Suggested Title")
    st.markdown(f"""
    <div class="card">
        <p style="font-size: 1.3rem; font-weight: 600; color: #1f2937; text-align: center;">
            "{title}"
        </p>
    </div>
    """, unsafe_allow_html=True)


def show_video_preview(video_path):
    """Display video preview with download option."""
    st.markdown("### 🎥 Preview Generated Clip")

    # Video player
    st.video(video_path)

    # Download button
    with open(video_path, 'rb') as f:
        video_data = f.read()

    output_filename = Path(st.session_state.output_path).name if st.session_state.output_path else "viral_clip.mp4"
    st.download_button(
        label="⬇️ Download Viral Clip",
        data=video_data,
        file_name=output_filename,
        mime="video/mp4",
        use_container_width=True
    )


def show_error(message):
    """Display error message."""
    st.error(f"❌ {message}")


def show_success(message):
    """Display success message."""
    st.success(f"✅ {message}")


# ============================================================================
# MAIN APPLICATION LOGIC
# ============================================================================

def main():
    """Main application entry point."""

    # Display header
    show_header()

    # Get base directories
    base_dir = Path(__file__).parent
    uploads_dir = base_dir / "uploads"
    outputs_dir = base_dir / "outputs"

    # Ensure directories exist
    uploads_dir.mkdir(exist_ok=True)
    outputs_dir.mkdir(exist_ok=True)

    # -------------------------------------------------------------------------
    # Video Upload Section
    # -------------------------------------------------------------------------
    uploaded_file = show_upload_section()

    if uploaded_file is not None:
        # Clear previous results on new upload
        st.session_state = {k: None for k in st.session_state}
        st.rerun()
        
        # Validate file size (<500MB)
        file_size = len(uploaded_file.getbuffer())
        if file_size > 500 * 1024 * 1024:
            st.error("❌ Video too large. Max 500MB.")
            st.session_state.video_path = None
        else:
            # Save uploaded file
            with st.spinner("Saving uploaded video..."):
                video_path = uploads_dir / uploaded_file.name
                
# Save first, then check duration
                with open(video_path, 'wb') as f:
                    f.write(uploaded_file.getbuffer())
                
                try:
                    info = get_video_info(str(video_path))
                except Exception as e:
                    show_error(f"Video info failed: {str(e)}")
                    return
                if info['duration'] < 10:
                    st.warning("⚠️ Short video detected (<10s). May not generate good clip.")
                st.session_state.video_path = str(video_path)
                st.info(f"✅ Video loaded: {uploaded_file.name} ({file_size//1024//1024}MB)")

    # -------------------------------------------------------------------------
    # Settings Section
    # -------------------------------------------------------------------------
    if st.session_state.video_path:
        platform, duration = show_settings_section()

        # Generate button
        if show_generate_button():
            # Final validation
            if not os.path.exists(st.session_state.video_path):
                show_error("Video file missing. Please re-upload.")
                return
            
            with st.spinner("🚀 Processing your viral clip..."):
                try:
                    progress = st.progress(0)
                    status_text = st.empty()
                    
                    # Step 1: Transcribe
                    status_text.info("📝 1/4 Transcribing audio...")
                    progress.progress(25)
                    transcript = transcribe_video(st.session_state.video_path)
                    if not transcript or "[Silent" in transcript:
                        show_error("No speech detected. Try a video with clear audio.")
                        return
                    st.session_state.transcript = transcript
                    status_text.success("✅ 1/4 Transcription complete")
                    progress.progress(50)
                    
                    # Step 2: Analyze
                    status_text.info("🔍 2/4 Analyzing for viral moments...")
                    best_segment = detect_best_segment(transcript, duration)
                    st.session_state.viral_score = best_segment["score"]
                    if best_segment["end"] - best_segment["start"] < 5:
                        show_error("No suitable clip found. Video too short or silent.")
                        return
                    status_text.success(f"✅ 2/4 Analysis: {best_segment['score']:.1f}% viral")
                    progress.progress(75)
                    
                    # Step 3: Edit
                    status_text.info("✂️ 3/4 Creating vertical clip...")
                    output_path = create_vertical_clip(
                        st.session_state.video_path,
                        best_segment["start"],
                        best_segment["end"],
                        str(outputs_dir)
                    )
                    if not output_path or not os.path.exists(output_path):
                        show_error("Clip generation failed. Check video format.")
                        return
                    st.session_state.output_path = output_path
                    status_text.success("✅ 3/4 Clip edited")
                    progress.progress(100)
                    
                    # Step 4: Title
                    status_text.info("✨ 4/4 Generating title...")
                    title = generate_title(transcript)
                    st.session_state.suggested_title = title
                    progress_placeholder.success("✅ Title generated")
                    
                    show_success("🎉 Viral clip ready!")
                    
                except Exception as e:
                    show_error(f"Processing failed: {str(e)}")
                    st.session_state = {k: None for k in st.session_state if k != 'video_path'}

    # -------------------------------------------------------------------------
    # Results Display Section
    # -------------------------------------------------------------------------
    if st.session_state.output_path:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("📈 Viral Score", f"{st.session_state.viral_score:.1f}%")
        with col2:
            confidence = st.session_state.viral_score / 100
            st.metric("🎯 Confidence", f"{confidence:.0%}")
        
        show_title_card(st.session_state.suggested_title)

        if st.session_state.transcript:
            show_transcript_preview(st.session_state.transcript)

        # File check
        if os.path.exists(st.session_state.output_path):
            show_video_preview(st.session_state.output_path)
        else:
            st.error("❌ Output file missing. Please regenerate.")

    # -------------------------------------------------------------------------
    # Footer
    # -------------------------------------------------------------------------
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0; color: #9ca3af;">
        <p>Built with ❤️ for Hackathons</p>
        <p style="font-size: 0.8rem;">Powered by OpenAI Whisper & MoviePy</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()