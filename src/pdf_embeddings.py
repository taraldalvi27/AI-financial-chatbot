from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings


def create_pdf_vector_store(chunks):
    """
    Create vector store for PDF chunks
    """

    print("Creating PDF embeddings...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = FAISS.from_texts(
        texts=chunks,
        embedding=embeddings
    )

    print("PDF vector store created successfully!")

    return vector_store