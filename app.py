import streamlit as st
import pandas as pd

from src.data_formatter import load_dataset, convert_to_text
from src.chunking import split_into_chunks
from src.embeddings import create_vector_store
from src.retriever import get_relevant_chunks
from src.query_engine import handle_query
from src.llm import generate_llm_response
from src.visualizer import plot_comparison, plot_company_comparison

# PDF Imports
from src.pdf_loader import load_pdf
from src.text_splitter import split_text
from src.pdf_embeddings import create_pdf_vector_store
from src.pdf_retriever import retrieve_relevant_chunks
from src.pdf_query_engine import is_pdf_query


# ---------------- SETUP ---------------- #

@st.cache_resource
def setup_system():
    # CSV system
    df = load_dataset("data/sp500.csv")
    documents = convert_to_text(df)
    chunks = split_into_chunks(documents)
    vector_store = create_vector_store(chunks)

    # PDF system
    pdf_path = "data/pdfs/tesla_report.pdf"
    pdf_docs = load_pdf(pdf_path)
    pdf_chunks = split_text(pdf_docs)

    print("TOTAL PDF CHUNKS:", len(pdf_chunks))

    pdf_vector_store = create_pdf_vector_store(pdf_chunks)

    print("PDF VECTOR STORE TYPE:", type(pdf_vector_store))

    return df, vector_store, pdf_vector_store

df, vector_store, pdf_vector_store = setup_system()

# ---------------- SESSION STATE ---------------- #

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_pdf" not in st.session_state:
    st.session_state.uploaded_pdf = None

if "uploaded_pdf_vector_store" not in st.session_state:
    st.session_state.uploaded_pdf_vector_store = None

# ---------------- UI ---------------- #

st.set_page_config(page_title="AI Financial Chatbot", layout="wide")

st.title("💰 AI Financial Insights Chatbot")

# ---------------- CHAT HISTORY ---------------- #

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------- CHAT BAR ---------------- #

# PDF Upload Button
uploaded_pdf = st.file_uploader(
    "📎 Upload PDF",
    type=["pdf"]
)

# User Query Box
prompt = st.chat_input(
    "Ask about companies, reports, revenue, risks..."
)

# ---------------- PROCESS UPLOADED PDF ---------------- #

# ---------------- PROCESS UPLOADED PDF ---------------- #

if (
    uploaded_pdf is not None
    and (
        st.session_state.uploaded_pdf is None
        or uploaded_pdf.name != st.session_state.uploaded_pdf.name
    )
):

    st.session_state.uploaded_pdf = uploaded_pdf

    with open("temp_uploaded.pdf", "wb") as f:
        f.write(uploaded_pdf.read())

    pdf_documents = load_pdf("temp_uploaded.pdf")

    pdf_chunks = split_text(pdf_documents)

    uploaded_pdf_vector_store = create_pdf_vector_store(
        pdf_chunks
    )

    st.session_state.uploaded_pdf_vector_store = (
        uploaded_pdf_vector_store
    )

    st.success(f"{uploaded_pdf.name} processed successfully!")

    st.caption(f"📄 Active PDF: {uploaded_pdf.name}")


# ---------------- USER QUERY ---------------- #

if prompt:

    # STORE USER MESSAGE
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)


    # =====================================================
    # STEP 1: HANDLE UPLOADED PDF QUERY
    # =====================================================

    if (
        uploaded_pdf is not None
        and (
            is_pdf_query(prompt)
            or len(prompt.split()) < 12
        )
    ):

        with st.chat_message("assistant"):

            st.markdown(
                f"📄 Searching uploaded PDF: "
                f"{st.session_state.uploaded_pdf.name}..."
            )

            relevant_chunks = retrieve_relevant_chunks(
                st.session_state.uploaded_pdf_vector_store,
                prompt
            )

            retrieved_data = "\n".join(relevant_chunks[:3])

            response = generate_llm_response(
                prompt,
                retrieved_data
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            st.markdown(response)

        st.stop()

    # =====================================================
    # STEP 2: HANDLE TESLA PDF QUERY
    # =====================================================

    if (
        is_pdf_query(prompt)
        and st.session_state.uploaded_pdf_vector_store is None
    ):

        with st.chat_message("assistant"):

            st.markdown("📄 Searching Tesla Annual Report...")

            relevant_chunks = retrieve_relevant_chunks(
                pdf_vector_store,
                prompt
            )

            retrieved_data = "\n".join(relevant_chunks[:3])

            response = generate_llm_response(
                prompt,
                retrieved_data
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            st.markdown(response)

        st.stop()

    # =====================================================
    # STEP 3: HANDLE CSV / DATASET QUERIES
    # =====================================================

    result = handle_query(prompt, df)

    # ---------------- TEXT RESPONSE ---------------- #

    if result["type"] == "text":

        response = result["data"]

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)

    # ---------------- TOP / RANKING ---------------- #

    elif result["type"] == "top":

        df_top = result["data"]
        attr = result["attribute"]
        n = result["n"]

        highest = df_top.iloc[0]
        lowest = df_top.iloc[-1]

        response = f"""
📊 Top {n} companies based on {attr}

Here are the top {n} companies ranked by {attr}.

- 🥇 Highest: {highest['Name']} with {attr} = {highest[attr]}
- 📉 Lowest (within top {n}): {lowest['Name']} with {attr} = {lowest[attr]}
"""

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)
            st.dataframe(df_top)

    # ---------------- COMPARISON ---------------- #

    elif result["type"] == "compare":

        df_cmp = result["data"]
        selection_attr = result["selection_attr"]
        x_attr = result["attr_x"]
        y_attr = result["attr_y"]
        n = result["n"]

        with st.chat_message("assistant"):

            # TABLE
            if selection_attr == "Company Comparison":
                st.markdown("### Company Comparison")
                st.dataframe(df_cmp[["Name", x_attr, y_attr]])

            else:
                st.markdown(f"### Top {n} companies based on {selection_attr}")
                st.dataframe(
                    df_cmp[
                        ["Name", selection_attr, x_attr, y_attr]
                    ]
                )

            # GRAPH
            st.markdown("### Comparison Graph")

            if selection_attr == "Company Comparison":
                fig = plot_company_comparison(
                    df_cmp,
                    x_attr,
                    y_attr
                )
            else:
                fig = plot_comparison(
                    df_cmp,
                    x_attr,
                    y_attr
                )

            st.pyplot(fig)

    # ---------------- FILTERING ---------------- #

    elif result["type"] == "filter":

        response = result["message"]

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)
            st.dataframe(result["data"])

    # ---------------- COMPANY DETAILS ---------------- #

    elif result["type"] == "company":

        response = result["message"]

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)
            st.dataframe(result["data"])

    # ---------------- AGGREGATE ---------------- #

    elif result["type"] == "aggregate":

        response = "📊 Sector-wise analysis"

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)
            st.dataframe(result["data"])

    # ---------------- GENERAL AI RESPONSE ---------------- #

    elif result["type"] == "general":

        response = generate_llm_response(
            prompt,
            "General financial knowledge"
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)

    # ---------------- LLM RESPONSE ---------------- #

    elif result["type"] == "llm":

        relevant_chunks = get_relevant_chunks(
            vector_store,
            prompt
        )

        retrieved_data = "\n".join(relevant_chunks[:3])

        response = generate_llm_response(
            prompt,
            retrieved_data
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)

    # ---------------- FALLBACK ---------------- #

    else:

        relevant_chunks = get_relevant_chunks(
            vector_store,
            prompt
        )

        retrieved_data = "\n".join(relevant_chunks[:3])

        response = generate_llm_response(
            prompt,
            retrieved_data
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)