import os
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

# Load environment variables from .env file
load_dotenv()

# Constants
DATA_DIR = 'data'
FAISS_INDEX_PATH = 'faiss_index'

def process_and_index_documents():
    """
    Loads documents, processes them, creates embeddings, and stores them in a FAISS index.
    """
    # Check if the OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("OpenAI API key not found. Please set it in your .env file.")
        return

    # 1. Load documents from the data directory
    print("Loading documents...")
    loader = DirectoryLoader(DATA_DIR, glob="**/*.pdf") # Currently only loading PDFs
    documents = loader.load()
    if not documents:
        print("No documents found in the data directory.")
        return
    print(f"Loaded {len(documents)} document(s).")

    # 2. Split documents into chunks
    print("Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)
    print(f"Split into {len(texts)} chunks.")

    # 3. Create embeddings
    print("Creating embeddings...")
    embeddings = OpenAIEmbeddings()

    # 4. Create FAISS index and store embeddings
    print("Creating and storing FAISS index...")
    db = FAISS.from_documents(texts, embeddings)
    db.save_local(FAISS_INDEX_PATH)
    print(f"FAISS index saved to {FAISS_INDEX_PATH}")

if __name__ == '__main__':
    process_and_index_documents()
