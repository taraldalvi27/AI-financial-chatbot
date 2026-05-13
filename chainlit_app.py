import chainlit as cl
from click import prompt
import pandas as pd
from typer import prompt

from src.data_formatter import load_dataset, convert_to_text
from src.chunking import split_into_chunks
from src.embeddings import create_vector_store
from src.retriever import get_relevant_chunks
from src.query_engine import handle_query
from src.llm import generate_llm_response

# PDF Imports
from src.pdf_loader import load_pdf
from src.text_splitter import split_text
from src.pdf_embeddings import create_pdf_vector_store
from src.pdf_retriever import retrieve_relevant_chunks
from src.pdf_query_engine import is_pdf_query


# =====================================================
# LOAD DATA ONCE
# =====================================================

df = load_dataset("data/sp500.csv")

documents = convert_to_text(df)

chunks = split_into_chunks(documents)

vector_store = create_vector_store(chunks)


# =====================================================
# CHAT START
# =====================================================

@cl.on_chat_start
async def start():

    await cl.Message(
        content="""
# 💰 AI Financial Insights Chatbot
"""
    ).send()


# =====================================================
# HANDLE PDF UPLOAD
# =====================================================

@cl.on_message
async def main(message: cl.Message):

    prompt = message.content

    uploaded_pdf = None

    # ---------------------------------------------
    # FILE UPLOAD
    # ---------------------------------------------

    if message.elements:

        for element in message.elements:

            if "pdf" in element.mime:

                uploaded_pdf = element.path

    # ---------------------------------------------
    # PROCESS UPLOADED PDF
    # ---------------------------------------------

    if uploaded_pdf:

        pdf_docs = load_pdf(uploaded_pdf)

        pdf_chunks = split_text(pdf_docs)

        pdf_vector_store = create_pdf_vector_store(pdf_chunks)

        cl.user_session.set(
            "pdf_vector_store",
            pdf_vector_store
        )

        await cl.Message(
            content="✅ PDF uploaded successfully!"
        ).send()

        return

    # ---------------------------------------------
    # GET PDF STORE FROM SESSION
    # ---------------------------------------------

    pdf_vector_store = cl.user_session.get(
        "pdf_vector_store"
    )

    # =====================================================
    # DETECT PDF RELATED QUERIES
    # =====================================================

    pdf_keywords = [
        "report",
        "pdf",
        "document",
        "risk",
        "chairman",
        "management",
        "annual report",
        "financial statement",
        "uploaded file"
    ]

    is_pdf_related = any(
        keyword in prompt.lower()
        for keyword in pdf_keywords
    )

    # =====================================================
    # PDF QUERY HANDLING
    # =====================================================

    if pdf_vector_store and is_pdf_related:

        relevant_chunks = retrieve_relevant_chunks(
            pdf_vector_store,
            prompt
        )

        pdf_context = "\n".join(relevant_chunks[:3])

        response = generate_llm_response(
            prompt,
            pdf_context
        )

        await cl.Message(
            content=response
        ).send()

        return

    # =====================================================
    # CSV QUERY HANDLING
    # =====================================================

    result = handle_query(prompt, df)

    # ---------------------------------------------
    # TEXT RESPONSE
    # ---------------------------------------------

    if result["type"] == "text":

        await cl.Message(
            content=result["data"]
        ).send()

    # ---------------------------------------------
    # TOP COMPANIES
    # ---------------------------------------------

    elif result["type"] == "top":

        df_top = result["data"]

        response = f"""
## 📊 Top Companies

{df_top.to_markdown(index=False)}
"""

        await cl.Message(
            content=response
        ).send()

    # ---------------------------------------------
    # COMPANY DETAILS
    # ---------------------------------------------

    elif result["type"] == "company":

        response = result["message"]

        table = result["data"].to_markdown(index=False)

        await cl.Message(
            content=f"{response}\n\n{table}"
        ).send()

    # ---------------------------------------------
    # FILTER
    # ---------------------------------------------

    elif result["type"] == "filter":

        response = result["message"]

        table = result["data"].to_markdown(index=False)

        await cl.Message(
            content=f"{response}\n\n{table}"
        ).send()

    # ---------------------------------------------
    # AGGREGATE
    # ---------------------------------------------

    elif result["type"] == "aggregate":

        table = result["data"].to_markdown(index=False)

        await cl.Message(
            content=f"## 📊 Sector Analysis\n\n{table}"
        ).send()

    # ---------------------------------------------
    # COMPARISON
    # ---------------------------------------------

    elif result["type"] == "compare":

        table = result["data"].to_markdown(index=False)

        await cl.Message(
            content=f"## 📈 Company Comparison\n\n{table}"
        ).send()

    # ---------------------------------------------
    # LLM / FALLBACK
    # ---------------------------------------------

    else:

        relevant_chunks = get_relevant_chunks(
            vector_store,
            prompt
        )

        retrieved_data = "\n".join(
            relevant_chunks[:3]
        )

        response = generate_llm_response(
            prompt,
            retrieved_data
        )

        await cl.Message(
            content=response
        ).send()