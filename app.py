
import streamlit as st
import ollama
from pypdf import PdfReader
from io import BytesIO

st.set_page_config(
    page_title="Business AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Business AI Assistant")
st.subheader("💬 Business Chat")

# PDF upload
st.sidebar.header("📁 Document Management")

uploaded_files = st.sidebar.file_uploader(
    "Upload your business PDF",
    type=["pdf"],
    accept_multiple_files=True
)

# Extract PDF text
pdf_text = ""

if uploaded_files:
    for file in uploaded_files:
        try:
            reader = PdfReader(BytesIO(file.getvalue()))

            for page in reader.pages:
                text = page.extract_text()

                if text:
                    pdf_text += text + "\n"

            st.sidebar.success(f"Uploaded: {file.name}")

        except Exception as e:
            st.sidebar.error(f"Error reading {file.name}: {e}")

    st.sidebar.info(
        f"Total extracted characters: {len(pdf_text)}"
    )

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User question
question = st.chat_input("Ask your business question...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:

                if pdf_text.strip():

                    prompt = f"""
                    You are a Business AI Assistant.

                    Answer the question using ONLY the
                    following business document content.

                    If the answer is not available in the
                    documents, say:
                    "Sorry, I couldn't find this information
                    in the uploaded documents."

                    BUSINESS DOCUMENTS:
                    {pdf_text[:12000]}

                    CUSTOMER QUESTION:
                    {question}
                    """

                else:

                    prompt = f"""
                    You are a helpful AI assistant.
                    Answer this question:

                    {question}
                    """

                response = ollama.chat(
                    model="llama3.2",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                answer = response["message"]["content"]

                st.write(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Ollama Error: {e}")
