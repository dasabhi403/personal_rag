import os
import argparse
from dotenv import load_dotenv
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_openai import OpenAI

# Load environment variables from .env file
load_dotenv()

# Constants
FAISS_INDEX_PATH = 'faiss_index'

def main():
    """
    Main function to query the indexed data.
    """
    # Check if the OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("OpenAI API key not found. Please set it in your .env file.")
        return

    # Check if the FAISS index exists
    if not os.path.exists(FAISS_INDEX_PATH):
        print(f"FAISS index not found at {FAISS_INDEX_PATH}. Please run the document_processor.py script first.")
        return

    # Set up the argument parser
    parser = argparse.ArgumentParser(description="Query your indexed documents.")
    parser.add_argument("query", type=str, help="The query you want to ask.")
    args = parser.parse_args()

    # 1. Load the FAISS index
    print("Loading FAISS index...")
    embeddings = OpenAIEmbeddings()
    db = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)


    # 2. Create a retriever
    retriever = db.as_retriever()

    # 3. Create a RetrievalQA chain
    print("Creating RetrievalQA chain...")
    qa_chain = RetrievalQA.from_chain_type(
        llm=OpenAI(temperature=0),
        chain_type="stuff",
        retriever=retriever
    )

    # 4. Run the query
    print(f"Querying: {args.query}")
    result = qa_chain.invoke(args.query)

    print("\nAnswer:")
    print(result['result'])

if __name__ == '__main__':
    main()
