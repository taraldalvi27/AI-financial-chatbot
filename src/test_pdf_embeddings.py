from pdf_loader import load_pdf
from chunking import split_into_chunks
from pdf_embeddings import create_pdf_vector_store
from text_splitter import split_text

pdf_path = "data/pdfs/tesla_report.pdf"

# Step 1 → Load PDF

documents = load_pdf(pdf_path)

# Step 2 → Create chunks

chunks = split_into_chunks(documents)

print(f"TOTAL CHUNKS: {len(chunks)}")

# Step 3 → Create vector store

vector_store = create_pdf_vector_store(chunks)

print("SUCCESS: PDF Vector Store Ready!")
