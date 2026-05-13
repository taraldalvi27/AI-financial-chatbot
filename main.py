from src.data_formatter import load_dataset, convert_to_text
from src.chunking import split_into_chunks
from src.embeddings import create_vector_store
from src.retriever import get_relevant_chunks
from src.llm import generate_response

# Step 1
df = load_dataset("data/sp500.csv")
documents = convert_to_text(df)

# Step 2
chunks = split_into_chunks(documents)

# Step 3
vector_store = create_vector_store(chunks)

# Step 4
query = input("Enter your query: ")
relevant_chunks = get_relevant_chunks(vector_store, query)

# Step 5 (NEW)
response = generate_response(query, df, relevant_chunks)

print("\n--- FINAL RESPONSE ---\n")
print(response)