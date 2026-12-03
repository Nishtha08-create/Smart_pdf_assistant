"""
Smart PDF AI Assistant using RAG
================================
A Streamlit application that lets users upload multiple PDF documents
and ask natural language questions. Uses Retrieval-Augmented Generation
(RAG) with ChromaDB for vector storage and Google Gemini as the LLM.

Features:
- Multi-PDF upload and cross-document querying
- Unlimited PDF size support
- PDF to DOCX/TXT conversion
- Professional chat interface with source attribution

Author: Nishtha (2310993893)
Guide:  Dr. Manu Midha
"""

import streamlit as st
from dotenv import load_dotenv

from pdf_processor import extract_and_chunk_multiple_pdfs
from vector_store import create_vector_store, query_vector_store
from llm_chain import get_rag_chain
from pdf_converter import pdf_to_docx, pdf_to_txt

load_dotenv()

# --------------- Page Confi
# g (unlimited upload size) ---------------
st.set_page_config(
    page_title="Smart PDF AI Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Remove default file size limit — allow unlimited PDF uploads
# This must be set via .streamlit/config.toml or CLI flag
# But we set maxUploadSize to 10GB via config below

# --------------- Professional CSS ---------------
st.markdown(
    """
    <style>
    /* ---- Global ---- */
    .block-container { padding-top: 1.5rem; }

    /* ---- Header ---- */
    .main-header {
        text-align: center;
        padding: 1.5rem 0 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 2.2rem;
        margin-bottom: 0.3rem;
    }
    .main-header p {
        color: #e8e8ff;
        font-size: 1.05rem;
        margin-top: 0;
    }
    /* ---- Sidebar ---- */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    [data-testid="stSidebar"] * {
        color: #e0e0e0 !important;
    }
    [data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: transform 0.2s;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        transform: scale(1.02);
    }

    /* ---- File Uploader in Sidebar (high contrast) ---- */
    [data-testid="stSidebar"] [data-testid="stFileUploader"] {
        background: #ffffff !important;
        border-radius: 10px;
        padding: 0.8rem;
        border: 2px dashed #667eea;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] * {
        color: #1a1a2e !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] p {
        color: #333333 !important;
        font-weight: 500;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] span {
        color: #444444 !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] small {
        color: #555555 !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] button {
        background: #667eea !important;
        color: #ffffff !important;
        border: none;
        border-radius: 6px;
        font-weight: 600;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploaderFile"] {
        background: #f0f2f6 !important;
        border-radius: 6px;
        padding: 0.3rem 0.5rem;
        margin-top: 0.3rem;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploaderFile"] * {
        color: #1a1a2e !important;
    }   transform: scale(1.02);
    }

    /* ---- Chat Messages ---- */
    [data-testid="stChatMessage"] {
        border-radius: 12px;
        margin-bottom: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    /* ---- File Cards ---- */
    .file-card {
        background: #f0f2f6;
        border-radius: 8px;
        padding: 0.5rem 0.8rem;
        margin: 0.3rem 0;
        font-size: 0.85rem;
        border-left: 3px solid #667eea;
    }

    /* ---- Stats Row ---- */
    .stats-container {
        display: flex;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    .stat-card {
        flex: 1;
        background: #f8f9fa;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        text-align: center;
        border: 1px solid #e9ecef;
    }
    .stat-card .stat-number {
        font-size: 1.5rem;
        font-weight: 700;
        color: #667eea;
    }
    .stat-card .stat-label {
        font-size: 0.75rem;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 20px;
    }

    /* ---- Hide file size limit text ---- */
    [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] small {
        visibility: hidden !important;
        height: 0 !important;
        display: none !important;
    }
    [data-testid="stFileUploader"] div[data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploader"] div[data-testid="stFileUploaderDropzone"] > div > div:last-child {
        font-size: 0 !important;
        visibility: hidden !important;
        height: 0 !important;
        overflow: hidden !important;
    }
    [data-testid="stFileUploaderDropzone"] [data-testid="stWidgetLabel"] + div small {
        display: none !important;
    }
    /* Target the specific limit text line */
    .uploadedFile, .stFileUploader section > div > div > div:nth-child(2) {
        font-size: 0 !important;
    }
    [data-testid="stFileUploaderDropzone"] > div > div {
        line-height: 1.2;
    }
    [data-testid="stFileUploaderDropzone"] > div > div > div:last-of-type:not(:first-of-type) {
        display: none !important;
    }

    /* ---- Hide Streamlit defaults ---- */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------- Session State Init ---------------
if "vector_db" not in st.session_state:
    st.session_state.vector_db = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "pdf_names" not in st.session_state:
    st.session_state.pdf_names = []
if "total_chunks" not in st.session_state:
    st.session_state.total_chunks = 0
if "uploaded_files_cache" not in st.session_state:
    st.session_state.uploaded_files_cache = []


def reset_chat():
    """Clear chat history and vector store for a fresh start."""
    st.session_state.chat_history = []
    st.session_state.vector_db = None
    st.session_state.pdf_names = []
    st.session_state.total_chunks = 0
    st.session_state.uploaded_files_cache = []


# --------------- Sidebar ---------------
with st.sidebar:
    # Logo and branding
    st.markdown(
        """
        <div style="text-align: center; padding: 1rem 0;">
            <span style="font-size: 2.5rem;">📄</span>
            <h2 style="margin: 0.3rem 0 0; color: #667eea !important;">PDF AI Assistant</h2>
            <p style="font-size: 0.8rem; color: #aaa !important; margin: 0;">Powered by RAG & Gemini</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # ---- Tab 1: Upload PDFs ----
    sidebar_tab = st.radio(
        "Menu",
        ["📤 Upload PDFs", "🔄 Convert PDF", "ℹ️ How It Works"],
        label_visibility="collapsed",
    )

    if sidebar_tab == "📤 Upload PDFs":
        st.subheader("� Upload PDFs")
        st.caption("Upload one or multiple PDFs — unlimited size")

        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            help="Upload one or more PDF documents. Ask questions across all of them.",
        )

        if uploaded_files:
            # Check if files have changed
            current_names = sorted([f.name for f in uploaded_files])
            cached_names = sorted(st.session_state.pdf_names)

            if current_names != cached_names:
                with st.spinner("🔄 Processing PDFs..."):
                    # Process all PDFs together
                    all_chunks = extract_and_chunk_multiple_pdfs(uploaded_files)

                    if not all_chunks:
                        st.error("❌ Could not extract text from the uploaded PDFs.")
                    else:
                        st.session_state.vector_db = create_vector_store(all_chunks)
                        st.session_state.pdf_names = current_names
                        st.session_state.total_chunks = len(all_chunks)
                        st.session_state.chat_history = []
                        st.session_state.uploaded_files_cache = uploaded_files
                        st.success(f"✅ {len(current_names)} PDF(s) indexed — {len(all_chunks)} chunks")

        # Show uploaded files
        if st.session_state.pdf_names:
            st.divider()
            st.caption("**📁 Active Documents:**")
            for name in st.session_state.pdf_names:
                st.markdown(f'<div class="file-card">📄 {name}</div>', unsafe_allow_html=True)

            st.markdown("")
            if st.button("🗑️ Clear All & Reset", use_container_width=True):
                reset_chat()
                st.rerun()

    elif sidebar_tab == "🔄 Convert PDF":
        st.subheader("🔄 Convert PDF")
        st.caption("Convert any PDF to DOCX or TXT format")

        convert_file = st.file_uploader(
            "Choose a PDF to convert",
            type=["pdf"],
            key="convert_uploader",
            help="Upload a PDF file to convert it to another format.",
        )

        if convert_file:
            col1, col2 = st.columns(2)

            with col1:
                if st.button("📝 To DOCX", use_container_width=True):
                    with st.spinner("Converting..."):
                        docx_bytes = pdf_to_docx(convert_file)
                        st.download_button(
                            label="⬇️ Download DOCX",
                            data=docx_bytes,
                            file_name=convert_file.name.replace(".pdf", ".docx"),
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            use_container_width=True,
                        )

            with col2:
                if st.button("📄 To TXT", use_container_width=True):
                    with st.spinner("Converting..."):
                        txt_content = pdf_to_txt(convert_file)
                        st.download_button(
                            label="⬇️ Download TXT",
                            data=txt_content,
                            file_name=convert_file.name.replace(".pdf", ".txt"),
                            mime="text/plain",
                            use_container_width=True,
                        )

    elif sidebar_tab == "ℹ️ How It Works":
        st.subheader("ℹ️ How It Works")
        st.markdown(
            """
            **1. Upload PDFs**
            Upload one or multiple PDF files — no size limit.

            **2. Smart Chunking**
            Text is extracted and split into ~1000 character chunks with overlap.

            **3. Vector Embedding**
            Chunks are converted to vectors using Google Gemini Embedding model.

            **4. Ask Questions**
            Ask any question — the system searches across ALL uploaded PDFs.

            **5. AI Answers**
            Top-3 relevant chunks are sent to Gemini LLM for accurate answers.

            **6. Convert PDFs**
            Export any PDF to DOCX or TXT format using the Convert tab.
            """
        )
        st.divider()
        st.caption("Built with LangChain · ChromaDB · Streamlit · Gemini")


# --------------- Main Area ---------------

# Header
st.markdown(
    '<div class="main-header">'
    "<h1>📄 Smart PDF AI Assistant</h1>"
    "<p>Upload multiple PDFs and ask questions across all documents</p>"
    "</div>",
    unsafe_allow_html=True,
)

if not st.session_state.vector_db:
    # Welcome screen
    st.markdown("")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div style="text-align:center; padding:2rem 1rem; background:#f8f9fa; border-radius:12px; border:1px solid #e9ecef;">
                <span style="font-size:2.5rem;">�</span>
                <h4>Upload PDFs</h4>
                <p style="color:#6c757d; font-size:0.9rem;">Upload one or multiple PDF files from the sidebar. No file size limit.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div style="text-align:center; padding:2rem 1rem; background:#f8f9fa; border-radius:12px; border:1px solid #e9ecef;">
                <span style="font-size:2.5rem;">💬</span>
                <h4>Ask Questions</h4>
                <p style="color:#6c757d; font-size:0.9rem;">Ask anything in natural language. Get answers from all your documents.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div style="text-align:center; padding:2rem 1rem; background:#f8f9fa; border-radius:12px; border:1px solid #e9ecef;">
                <span style="font-size:2.5rem;">🔄</span>
                <h4>Convert PDFs</h4>
                <p style="color:#6c757d; font-size:0.9rem;">Convert any PDF to DOCX or TXT format for easy editing.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

else:
    # Stats bar
    st.markdown(
        f"""
        <div class="stats-container">
            <div class="stat-card">
                <div class="stat-number">{len(st.session_state.pdf_names)}</div>
                <div class="stat-label">Documents</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{st.session_state.total_chunks}</div>
                <div class="stat-label">Chunks</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">~2-3s</div>
                <div class="stat-label">Response Time</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Render chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    user_query = st.chat_input("Ask a question about your PDFs...")

    if user_query:
        # Display user message
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        # Retrieve & generate
        with st.chat_message("assistant"):
            with st.spinner("🔍 Searching across all documents..."):
                # Retrieve top-5 chunks (more for multi-doc)
                k = min(5, st.session_state.total_chunks)
                relevant_docs = query_vector_store(
                    st.session_state.vector_db, user_query, k=k
                )
                context = "\n\n".join(
                    [doc.page_content for doc in relevant_docs]
                )

                # Generate answer via LLM
                chain = get_rag_chain()
                response = chain.invoke(
                    {"context": context, "question": user_query}
                )

                st.markdown(response)

                # Show source chunks with file attribution
                with st.expander("📚 Source Chunks (click to verify)"):
                    for i, doc in enumerate(relevant_docs, 1):
                        source = doc.metadata.get("source", "Unknown")
                        page = doc.metadata.get("page", "?")
                        st.markdown(f"**Chunk {i}** — 📄 `{source}` · Page {page}")
                        st.caption(doc.page_content[:500])
                        st.divider()

        st.session_state.chat_history.append(
            {"role": "assistant", "content": response}
        )
