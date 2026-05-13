from pdf_query_engine import is_pdf_query

queries = [
    "What is Tesla revenue in 2024?",
    "Show top 5 companies by market cap",
    "Tell me Tesla annual report details",
    "Compare Apple and Microsoft"
]

for q in queries:
    print(q)
    print(is_pdf_query(q))
    print("------")