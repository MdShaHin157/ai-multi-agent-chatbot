import streamlit as st
from dotenv import load_dotenv
import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

from backend.rag import index_pdf, search_pdf
from backend.agents import run_chatbot
from backend.ocr import image_to_text

st.set_page_config(page_title="AI Multi-Agent Chatbot", layout="wide")

st.title("🤖 AI Multi-Agent Chatbot")

# --- Sidebar: Tools ---
st.sidebar.title("🛠️ Tools & context")

# PDF indexing
st.sidebar.subheader("📄 Context Documents")
uploaded_file = st.sidebar.file_uploader("Upload PDF to index", type="pdf")
if uploaded_file:
    file_path = f"data/uploads/{uploaded_file.name}"
    # Ensure directory exists safely
    if not os.path.exists(os.path.dirname(file_path)):
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    with st.sidebar.status("Indexing PDF...") as status:
        index_pdf(file_path)
        status.update(label="PDF indexed successfully!", state="complete", expanded=False)

# Image OCR
st.sidebar.subheader("🖼️ Image Analysis")

image = st.sidebar.file_uploader("Upload Image for OCR", type=["png","jpg","jpeg"])

if image:
    text = image_to_text(image)

    st.sidebar.write("**Extracted Text:**")
    st.sidebar.write(text)

    # Save OCR text so chatbot can access it
    st.session_state["ocr_text"] = text

# --- Chat Interface ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Container for messages
chat_container = st.container()

with chat_container:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

prompt = st.chat_input("Ask anything...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with chat_container:
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):

                # Check if user is asking about the uploaded image
                if "image" in prompt.lower() or "ocr" in prompt.lower():
                    if "ocr_text" in st.session_state:
                        answer = f"Here is the extracted text from the image:\n\n{st.session_state['ocr_text']}"
                    else:
                        answer = "No image uploaded yet."

                else:
                    answer = run_chatbot(prompt)

                st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})