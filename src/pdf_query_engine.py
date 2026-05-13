def is_pdf_query(query):

    """
    Detect whether query should use PDF retrieval
    """

    query = query.lower()

    pdf_keywords = [

        # document-related
        "pdf",
        "document",
        "report",
        "file",
        "uploaded file",

        # financial report terms
        "annual report",
        "financial report",
        "10-k",
        "sec filing",
        "shareholder letter",

        # report sections
        "risk factors",
        "cash flow",
        "balance sheet",
        "income statement",
        "operating income",
        "net income",

        # analysis terms
        "summarize",
        "summary",
        "explain this report",
        "key findings",
        "important points",
        "analysis of report",

        # retrieval-style queries
        "what does the report say",
        "mentioned in the report",
        "according to the report"
    ]

    for keyword in pdf_keywords:
        if keyword in query:
            return True

    return False