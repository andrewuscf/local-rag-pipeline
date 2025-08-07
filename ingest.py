import os
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from huggingface_hub import login
from dotenv import load_dotenv


load_dotenv()

def ingest():
    # Get the doc
    loader = PyPDFLoader("./irs_collect_process.pdf")
    pages = loader.load_and_split()
    # Split the pages by char
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1024,
        chunk_overlap=100,
        length_function=len,
        add_start_index=True,
    )
    chunks = text_splitter.split_documents(pages)
    print(f"Split {len(pages)} documents into {len(chunks)} chunks.")
    #
    embedding = FastEmbedEmbeddings()
    #Create vector store
    Chroma.from_documents(documents=chunks,  embedding=embedding, persist_directory="./sql_chroma_db")



if __name__ == "__main__":
    try:
        ingest()
    except Exception as e:
        print(f"Error during ingestion: {e}")
        login(token=os.getenv('HUGGING_FACE_TOKEN'))
        ingest()