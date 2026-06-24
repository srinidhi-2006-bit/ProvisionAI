import streamlit as st
from PIL import Image
import base64
import io
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY not found")
    st.stop()

client = Groq(api_key=api_key)

st.set_page_config(
    page_title="ProVisionAI",
    layout="centered"
)

st.title("🖼️ ProVisionAI")
st.subheader("Accurate Image Annotation using Groq Vision")

uploaded_file = st.file_uploader(
    "Upload an image (jpg / png / jpeg)",
    type=["jpg", "jpeg", "png"]
)

def image_to_base64(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()

def analyze_image(image):

    img_base64 = image_to_base64(image)

    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text":
                        """
                        Analyze this image carefully.
                        If it contains a famous landmark,
                        identify it and provide accurate
                        historical and cultural information.
                        Do not guess if uncertain.
                        """
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{img_base64}"
                        }
                    }
                ]
            }
        ],
        temperature=0.3,
        max_tokens=700
    )

    return response.choices[0].message.content

if uploaded_file:

    image = Image.open(uploaded_file).convert("RGB")

    st.image(
        image,
        caption="Uploaded Image",
        use_container_width=True
    )

    with st.spinner("🔍 Analyzing image with Groq Vision..."):
        result = analyze_image(image)

    st.success("✅ AI Annotation Generated")

    st.markdown(result)