def retrieve_relevant_chunks(vector_store, query):
    """
    Retrieve relevant chunks from PDF vector store
    """

    print("Searching relevant PDF chunks...")

    # VERY IMPORTANT
    print("TYPE OF VECTOR STORE:", type(vector_store))

    results = vector_store.similarity_search(
        query,
        k=3
    )

    chunks = []

    for doc in results:
        chunks.append(doc.page_content)

    return chunks