from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

def get_vector_db():
    try:
        csv_loader = CSVLoader(file_path="professors-reviews.csv", encoding="utf-8")
        csv_documents = csv_loader.load()
        
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2-preview")
        
        vector_store = FAISS.from_documents(csv_documents, embeddings)
        print("✅ CSV Loaded into Vector Database")
        yield vector_store
    except Exception as e:
        print(f"❌ Vector DB Setup failed: {e}")
        return None