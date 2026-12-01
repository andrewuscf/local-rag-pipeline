# Local RAG pipeline
A local retrieval-augmented generation (RAG) test: document ingestion, retrieval and generation, plus a script that looks up California business statuses.


# 🧠 RAG Test with LangChain + Ollama + ChromaDB

This project demonstrates a simple Retrieval-Augmented Generation (RAG) pipeline using:

- [LangChain](https://www.langchain.com/)
- [Ollama](https://ollama.com/) (running `llama3` locally)
- [ChromaDB](https://www.trychroma.com/) for vector storage
- [FastEmbed](https://github.com/langchain-ai/langchain/tree/master/libs/community/langchain_community/embeddings/fastembed) for local embedding generation

---

## 🚀 What It Does

1. Loads a vector store from `./sql_chroma_db`
2. Uses `FastEmbedEmbeddings` to embed documents
3. Queries the vector DB for similar documents using semantic similarity
4. Uses `llama3` via local Ollama server to answer a question based on retrieved context

---

## 📦 Requirements

Make sure you have the following installed:

```bash
# Base Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 🧠 Ollama Setup
Install and run Ollama from: https://ollama.com/download

Once installed:

```bash
# Run llama3 model
ollama run llama3
This starts a local model server at http://localhost:11434.
```


## 🛠️ Usage
Run the script and ask questions:

```bash
python ask.py
```
Example input:


```bash
Enter your question: Can the IRS seize my property?
```
Example output:
```bash
Yes, if you dont pay your taxes or make arrangements to settle your debt, the IRS can seize and sell your property. This is done after following a specific process, including assessing the tax, sending a bill, and offering a hearing at least 30 days before seizing the property. There are some exceptions when a hearing may not be offered, such as in cases where the collection of the tax is in jeopardy or a levy is served to collect tax from a state tax refund.
Source:  docs/sqlalchemy_orm_intro.md
```
