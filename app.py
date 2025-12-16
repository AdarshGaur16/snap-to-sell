import streamlit as st
import google.generativeai as genai
from PIL import Image
import json
import time

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Snap-to-Sell AI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2. Custom Styling (CSS)
# -----------------------------------------------------------------------------
st.markdown("""
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main Container Padding */
    .block-container {
        padding-top: 4rem;
        padding-bottom: 2rem;
    }

    /* Primary Button Styling */
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        height: 3.5em;
        background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 100%);
        color: white;
        font-weight: 700;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
        color: white;
    }

    /* Hashtag Badge Styling */
    .hashtag-badge {
        background: linear-gradient(135deg, #f0f2f6 0%, #e1e4ea 100%);
        color: #31333F;
        padding: 6px 14px;
        border-radius: 20px;
        margin: 4px;
        display: inline-block;
        border: 1px solid #d1d5db;
        font-size: 0.85em;
        font-weight: 600;
        cursor: pointer;
        transition: transform 0.2s;
    }
    .hashtag-badge:hover {
        transform: scale(1.05);
        background: #fff;
        border-color: #7c3aed;
        color: #7c3aed;
    }

    /* Text Area Styling */
    textarea {
        border-radius: 10px !important;
        border: 1px solid #e5e7eb !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Header Gradient */
    .gradient-text {
        background: linear-gradient(90deg, #4f46e5, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.5rem;
    }
    </style>
    """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. Sidebar Configuration
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1043/1043445.png", width=50)
    st.title("Settings")
    
    # API Key
    api_key = st.text_input("🔑 Google API Key", type="password", help="Get this from Google AI Studio")
    
    st.markdown("### 🎨 Customization")
    
    # Dynamic Options
    tone_options = ["Professional", "Casual & Friendly", "Luxury & Elegant", "Urgent (Sales)", "Witty & Fun"]
    selected_tone = st.selectbox("Tone of Voice", tone_options, index=1)
    
    audience = st.text_input("Target Audience", value="General Shoppers", placeholder="e.g., Tech enthusiasts, Moms, Gen Z")
    
    # Model Selector
    with st.expander("🤖 Advanced Model Settings"):
        model_options = ["gemini-flash-latest", "gemini-2.0-flash-exp", "gemini-1.5-flash"]
        selected_model = st.selectbox("Select Model", model_options, index=0)

    st.markdown("---")
    if st.button("🗑️ Clear All", type="secondary"):
        st.session_state.clear()
        st.rerun()

# -----------------------------------------------------------------------------
# 4. Main Interface
# -----------------------------------------------------------------------------
# Dynamic Header
st.markdown('<p class="gradient-text">Snap-to-Sell AI</p>', unsafe_allow_html=True)
st.markdown(f"##### Generating **{selected_tone}** copy for **{audience}**.")

# Session State Initialization
if "result_data" not in st.session_state:
    st.session_state.result_data = None
if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None

# File Uploader Area
uploaded_file = st.file_uploader("", type=["jpg", "png", "jpeg"], label_visibility="collapsed")

# -----------------------------------------------------------------------------
# 5. Application Logic
# -----------------------------------------------------------------------------
if uploaded_file:
    image = Image.open(uploaded_file)
    st.session_state.uploaded_image = image
    
    # Layout: Image Preview (Centered if no result yet)
    if not st.session_state.result_data:
        col_center = st.columns([1, 2, 1])
        with col_center[1]:
            st.image(image, caption="Preview", use_container_width=True)
            
            generate_btn = st.button("✨ Generate Magic Listing")
            
            if generate_btn:
                if not api_key:
                    st.toast("⚠️ API Key missing!", icon="❌")
                    st.error("Please enter your Google API Key in the sidebar.")
                else:
                    with st.spinner("🧠 Analyzing pixels & crafting copy..."):
                        try:
                            genai.configure(api_key=api_key)
                            
                            generation_config = {"response_mime_type": "application/json"}
                            model = genai.GenerativeModel(selected_model, generation_config=generation_config)

                            # Dynamic Prompt
                            prompt = (
                                f"Act as a professional e-commerce copywriter. Analyze this product image. "
                                f"Target Audience: {audience}. "
                                f"Tone of Voice: {selected_tone}. "
                                "Generate: "
                                "1. A catchy Product Title (max 10 words). "
                                "2. A persuasive Description (approx 100 words) highlighting features and benefits. "
                                "3. 5-7 relevant, high-traffic Hashtags. "
                                "Return JSON keys: 'Title', 'Description', 'Hashtags'."
                            )

                            response = model.generate_content([prompt, image])
                            
                            # Parse Response
                            try:
                                st.session_state.result_data = json.loads(response.text)
                                st.toast("Copy generated successfully!", icon="🎉")
                                st.rerun() # Rerun to switch to the side-by-side view
                            except Exception as e:
                                # Fallback
                                clean_text = response.text.replace("```json", "").replace("```", "").strip()
                                st.session_state.result_data = json.loads(clean_text)
                                st.rerun()

                        except Exception as e:
                            st.error(f"Error: {str(e)}")

# -----------------------------------------------------------------------------
# 6. Results Display (Side-by-Side View)
# -----------------------------------------------------------------------------
if st.session_state.result_data and st.session_state.uploaded_image:
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1.3], gap="large")

    # Left Column: Image & visual details
    with col1:
        with st.container(border=True):
            st.image(st.session_state.uploaded_image, use_container_width=True)
        
        # Action Buttons
        sub_c1, sub_c2 = st.columns(2)
        with sub_c1:
            if st.button("🔄 Reset"):
                st.session_state.clear()
                st.rerun()

    # Right Column: Generated Text
    with col2:
        data = st.session_state.result_data
        
        # 1. Title Section
        st.caption("PRODUCT TITLE")
        st.markdown(f"### {data.get('Title', 'N/A')}")
        
        # 2. Description Section
        st.caption("DESCRIPTION")
        desc_text = data.get('Description', 'N/A')
        st.text_area(
            "copy_area", 
            value=desc_text, 
            height=250, 
            label_visibility="collapsed"
        )
        st.caption("💡 Tip: Edit the text above before copying.")

        # 3. Hashtags Section
        st.caption("HASHTAGS")
        tags = data.get('Hashtags', [])
        
        # Render stylized badges
        html_badges = '<div style="margin-top: 5px;">'
        for tag in tags:
            tag_text = tag if tag.startswith('#') else f"#{tag}"
            html_badges += f'<span class="hashtag-badge">{tag_text}</span>'
        html_badges += "</div>"
        
        st.markdown(html_badges, unsafe_allow_html=True)