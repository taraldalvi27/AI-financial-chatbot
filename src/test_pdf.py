from pdf_loader import load_pdf
from chunking import split_into_chunks


pdf_path = "data/pdfs/tesla_report.pdf"

documents = load_pdf(pdf_path)

print("\nTOTAL PAGES LOADED:", len(documents))

chunks = split_into_chunks(documents)

print("\nTOTAL CHUNKS CREATED:", len(chunks))

print("\nFIRST CHUNK:\n")
print(chunks[0][:2000])