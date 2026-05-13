import google.generativeai as genai

# ---------------- GEMINI SETUP ---------------- #

GEMINI_API_KEY = "AIzaSyCp6lOWCRmBx6wCUl9TyQ2pb5f6xTXmnuc"

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-flash-lite-latest")


# ---------------- MAIN LLM FUNCTION ---------------- #

def generate_llm_response(user_query, retrieved_data):

    prompt = f"""
You are an AI Financial Assistant.

You help users analyze companies, sectors, investments,
financial strength, risks, and business insights.

Use the provided financial data to answer clearly.

User Question:
{user_query}

Relevant Financial Data:
{retrieved_data}

Instructions:
- Give a professional financial answer
- Add useful insight
- Add investment suggestion if relevant
- Keep answer clear and concise
- Sound like a financial analyst

Answer Format:

Answer:
...

Insight:
...

Suggestion:
...
"""

    try:
        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        return f"LLM temporarily unavailable: {str(e)}"