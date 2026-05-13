def split_into_chunks(documents, chunk_size=300):
    """
    Split documents into text chunks
    Better chunk size for PDF + financial reports
    """

    chunks = []

    for doc in documents:
        words = doc.split()

        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)

    return chunks