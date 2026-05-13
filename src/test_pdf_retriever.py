from pdf_loader import load_pdf
from pdf_embeddings import create_pdf_vector_store
from pdf_retriever import retrieve_relevant_chunks
from text_splitter import split_text


pdf_path = "data/pdfs/tesla_report.pdf"

# Step 1: Load PDF
documents = load_pdf(pdf_path)

# Step 2: Split text into chunks
chunks = split_text(documents)

print(f"TOTAL CHUNKS: {len(chunks)}")

# Step 3: Create vector store
vector_store = create_pdf_vector_store(chunks)

# Step 4: Ask question
query = "What is Tesla's total revenue in 2024?"

print("\nSearching relevant PDF chunks...")

results = retrieve_relevant_chunks(query, vector_store)

print("\nTOP RELEVANT CHUNKS:\n")

count = 1

for doc in results:
    content = ""

    # Handle both string and Document safely
    if hasattr(doc, "page_content"):
        content = doc.page_content.strip()
    else:
        content = str(doc).strip()

    # Skip empty results
    if len(content) < 50:
        continue

    print(f"\n--- Result {count} ---\n")
    print(content[:1500])

    count += 1

    if count > 3:
        break