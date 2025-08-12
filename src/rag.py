import os
from dotenv import load_dotenv
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_openai import OpenAI

# Load environment variables from .env file
load_dotenv()

# Constants
FAISS_INDEX_PATH = 'faiss_index'

def get_rag_chain():
    """
    Loads the FAISS index and returns a RetrievalQA chain.
    """
    # Check if the OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OpenAI API key not found. Please set it in your .env file.")

    # Check if the FAISS index exists
    if not os.path.exists(FAISS_INDEX_PATH):
        raise FileNotFoundError(f"FAISS index not found at {FAISS_INDEX_PATH}. Please run the document_processor.py script first.")

    # 1. Load the FAISS index
    embeddings = OpenAIEmbeddings()
    db = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)

    # 2. Create a retriever
    retriever = db.as_retriever()

    # 3. Create a RetrievalQA chain
    qa_chain = RetrievalQA.from_chain_type(
        llm=OpenAI(temperature=0),
        chain_type="stuff",
        retriever=retriever
    )
    return qa_chain

def query_rag(query: str):
    """
    Queries the RAG chain and returns the result.
    """
    chain = get_rag_chain()
    result = chain.invoke(query)
    return result['result']

if __name__ == '__main__':
    # A simple test for the RAG chain
    test_query = "What is this project about?"
    print(f"Querying: {test_query}")
    try:
        answer = query_rag(test_query)
        print("\nAnswer:")
        print(answer)
    except (ValueError, FileNotFoundError) as e:
        print(e)
