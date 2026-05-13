from langchain_community.document_loaders import PyPDFLoader


def load_pdf(pdf_path):
    """
    Load PDF file and extract text page by page
    """

    loader = PyPDFLoader(pdf_path)

    pages = loader.load()

    documents = []

    for page in pages:
        documents.append(page.page_content)

    return documents