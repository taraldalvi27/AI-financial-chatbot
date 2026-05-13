from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(documents):
    cleaned_docs = []

    for doc in documents:
        # Since doc is already string
        text = str(doc).strip()

        # Remove very small useless text
        if len(text) > 200:
            cleaned_docs.append(text)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200
    )

    chunks = text_splitter.create_documents(cleaned_docs)

    final_chunks = []

    for chunk in chunks:
        if len(chunk.page_content.strip()) > 100:
            final_chunks.append(chunk.page_content)

    return final_chunks