from langchain_google_genai import ChatGoogleGenerativeAI

def get_llm():
    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0.2)
    return llm
