import streamlit as st
import google.generativeai as genai
from PIL import Image
import json

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Snap-to-Sell AI",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main { padding-top: 2rem; }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        font-weight: bold;
    }
    .hashtag-badge {
        background-color: #f0f2f6;
        color: #31333F;
        padding: 5px 12px;
        border-radius: 15px;
        margin: 5px;
        display: inline-block;
        border: 1px solid #e0e0e0;
        font-size: 0.9em;
        font-weight: 500;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. Sidebar
# -----------------------------------------------------------------------------
st.sidebar.title("⚙️ Settings")
api_key = st.sidebar.text_input("Google API Key", type="password")

# Model Selector
available_models = [
    "gemini-flash-latest",
    "gemini-2.0-flash-exp", 
    "gemini-1.5-flash",
    "gemini-1.5-pro",
]
selected_model = st.sidebar.selectbox("AI Model", available_models, index=0)

st.sidebar.markdown("---")
st.sidebar.info("1. Upload Image\n2. Click Generate\n3. Edit & Copy Result")

# -----------------------------------------------------------------------------
# 3. Main Interface
# -----------------------------------------------------------------------------
st.title("📸 Snap-to-Sell: AI Listing Generator")
st.markdown("##### Turn your product photos into sales copy in seconds.")

# Session State
if "result_data" not in st.session_state:
    st.session_state.result_data = None
if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None

uploaded_file = st.file_uploader("Drop your product image here", type=["jpg", "png", "jpeg"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.session_state.uploaded_image = image

    if st.button("✨ Generate Marketing Copy", type="primary"):
        if not api_key:
            st.error("⚠️ Please enter your Google API Key in the sidebar.")
        else:
            with st.spinner("🤖 AI is analyzing your product..."):
                try:
                    genai.configure(api_key=api_key)
                    generation_config = {"response_mime_type": "application/json"}
                    model = genai.GenerativeModel(selected_model, generation_config=generation_config)

                    prompt = (
                        "Act as an expert copywriter. Analyze this product image. "
                        "Generate a catchy Product Title, a persuasive 100-word Description, "
                        "and 5 relevant Hashtags. "
                        "Return JSON keys: 'Title', 'Description', 'Hashtags'."
                    )

                    response = model.generate_content([prompt, image])
                    st.session_state.result_data = json.loads(response.text)

                except Exception as e:
                    st.error(f"Error: {str(e)}")

# -----------------------------------------------------------------------------
# 4. Results Display
# -----------------------------------------------------------------------------
if st.session_state.result_data and st.session_state.uploaded_image:
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1.2], gap="large")

    with col1:
        st.subheader("🖼️ Product Image")
        st.image(st.session_state.uploaded_image, use_container_width=True)

    with col2:
        data = st.session_state.result_data
        
        # Title
        st.subheader("📝 Title")
        st.info(data.get('Title', 'N/A'))
        
        # Description (Fixed: Uses text_area for wrapping)
        st.subheader("📄 Description")
        description_text = data.get('Description', 'N/A')
        
        # We use a text_area. This wraps text automatically and allows editing.
        st.text_area(
            label="Edit & Copy your description:",
            value=description_text,
            height=250, # Taller box to fit the text comfortably
            key="desc_box"
        )

        # Hashtags
        st.subheader("🏷️ Hashtags")
        tags = data.get('Hashtags', [])
        html_badges = ""
        for tag in tags:
            tag_text = tag if tag.startswith('#') else f"#{tag}"
            html_badges += f'<span class="hashtag-badge">{tag_text}</span>'
        
        st.markdown(html_badges, unsafe_allow_html=True)