"""BharatBytes - PDF Document Summarizer using AWS Bedrock."""
import os
import base64
import streamlit as st
from dotenv import load_dotenv
from bedrock_client import BedrockSummarizer

load_dotenv()

st.set_page_config(
    page_title="BharatBytes - Document Summarizer",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load background image
def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except:
        return None

bg_image = get_base64_image("picture-clicked-at-the.jpg")
bg_style = f'url(data:image/jpeg;base64,{bg_image})' if bg_image else 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)'

# Custom CSS matching the BharatBytes design
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@700&family=Mulish:wght@400;700&display=swap');

.stApp {{
    background-image: {bg_style};
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}}

.stApp::before {{
    content: "";
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.4);
    pointer-events: none;
    z-index: 0;
}}

[data-testid="stAppViewContainer"] {{
    background: transparent;
}}

.main .block-container {{
    position: relative;
    z-index: 1;
}}

.main-container {{
    position: relative;
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
}}

.dark-overlay {{
    display: none;
}}

.content-wrapper {{
    position: relative;
    z-index: 10;
    padding: 40px;
}}

.header {{
    font-family: 'Quicksand', sans-serif;
    font-weight: 700;
    font-size: 40px;
    color: white;
    margin-bottom: 30px;
}}

.card {{
    background: rgba(255,255,255,0.85);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    padding: 32px;
    max-width: 700px;
    margin: 0 auto;
    box-shadow: 0 25px 50px -12px rgba(0,0,0,0.4);
}}

.card-title {{
    font-family: 'Mulish', sans-serif;
    font-weight: 700;
    font-size: 24px;
    color: white;
    text-align: center;
    margin-bottom: 24px;
}}

.model-display {{
    background: #f3f3f5;
    padding: 12px 16px;
    border-radius: 8px;
    font-family: 'Mulish', sans-serif;
    color: #333;
    margin-bottom: 16px;
}}

.footer {{
    text-align: center;
    color: white;
    font-family: 'Mulish', sans-serif;
    padding: 20px;
    margin-top: 30px;
}}

/* Hide Streamlit elements */
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
.stDeployButton {{display: none;}}

/* Style Streamlit components */
.stButton > button {{
    background: #6072a1 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 12px 24px !important;
    font-family: 'Mulish', sans-serif !important;
    font-weight: 700 !important;
    width: 100% !important;
    transition: background 0.3s !important;
}}

.stButton > button:hover {{
    background: #4f5d87 !important;
}}

.stTextArea textarea {{
    border-radius: 8px !important;
    border: 1px solid #e0e0e0 !important;
    font-family: 'Mulish', sans-serif !important;
}}

.stFileUploader {{
    border-radius: 8px !important;
}}

.stSelectbox > div > div {{
    border-radius: 8px !important;
}}

.success-box {{
    background: #d4edda;
    border: 1px solid #c3e6cb;
    border-radius: 8px;
    padding: 16px;
    margin: 16px 0;
}}

.summary-box {{
    background: #f8f9fa;
    border-radius: 8px;
    padding: 16px;
    max-height: 300px;
    overflow-y: auto;
    font-family: 'Mulish', sans-serif;
    line-height: 1.6;
    white-space: pre-wrap;
    color: #000000;
}}

.label {{
    font-family: 'Mulish', sans-serif;
    font-weight: 600;
    color: white;
    margin-bottom: 8px;
    display: block;
}}
</style>
""", unsafe_allow_html=True)

# Main container with background
st.markdown('<div class="main-container"><div class="dark-overlay"></div><div class="content-wrapper">', unsafe_allow_html=True)

# Header
st.markdown('<div class="header">BharatBytes</div>', unsafe_allow_html=True)

# Card
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="card-title">PDF Document Summarizer</div>', unsafe_allow_html=True)

# Model selector
st.markdown('<span class="label">Claude Model</span>', unsafe_allow_html=True)
model_id = st.selectbox(
    "model",
    options=[
        "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        "anthropic.claude-3-sonnet-20240229-v1:0",
        "anthropic.claude-3-haiku-20240307-v1:0",
    ],
    format_func=lambda x: "Claude 3.7 Sonnet" if "3-7" in x else x.replace("anthropic.", "").replace("-v1:0", "").replace("claude-", "Claude ").replace("-", " ").title(),
    label_visibility="collapsed"
)

# File uploader
st.markdown('<span class="label">Upload PDF Document</span>', unsafe_allow_html=True)
uploaded_file = st.file_uploader("pdf", type=["pdf"], label_visibility="collapsed")

if uploaded_file:
    st.markdown(f'<p style="color: #28a745; font-family: Mulish, sans-serif;">✓ Selected: {uploaded_file.name}</p>', unsafe_allow_html=True)

# Custom prompt
st.markdown('<span class="label">Custom Prompt (Optional)</span>', unsafe_allow_html=True)
custom_prompt = st.text_area("prompt", placeholder="Enter any specific instructions for the summary...", height=80, label_visibility="collapsed")

# Summarize button
summarize_btn = st.button("Summarize Document", disabled=uploaded_file is None)

# Summary section
if summarize_btn and uploaded_file:
    with st.spinner("Analyzing document..."):
        try:
            region = os.getenv("AWS_REGION", "us-east-1")
            summarizer = BedrockSummarizer(region=region, model_id=model_id)
            pdf_bytes = uploaded_file.read()
            prompt = custom_prompt if custom_prompt.strip() else None
            summary = summarizer.summarize_pdf(pdf_bytes, prompt)
            
            st.markdown('<div class="success-box">✅ Summary generated successfully!</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown('<span class="label">Summary</span>', unsafe_allow_html=True)
            with col2:
                st.download_button("📥 Download", data=summary, file_name="summary.txt", mime="text/plain")
            
            st.markdown(f'<div class="summary-box">{summary}</div>', unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown('</div>', unsafe_allow_html=True)  # Close card

# Footer
st.markdown('<div class="footer">AI for Bharat · Keshav</div>', unsafe_allow_html=True)

st.markdown('</div></div>', unsafe_allow_html=True)  # Close content-wrapper and main-container
