# RAG Assistant for Disaster Management Guidelines

## 1. Project Overview

This project implements a Retrieval-Augmented Generation (RAG) assistant that answers disaster-management questions using only the information provided in the supplied disaster-management documents. The system retrieves relevant document sections and passes them to an LLM to generate a concise answer with source citations.

The dataset contains **6 Markdown disaster-management documents** covering flood response, cyclone preparedness, heatwave action, relief shelters, risk communication, and district incident response.

## 2. Approach

The system follows a simple RAG pipeline:

**Documents → Chunking → Embeddings → ChromaDB → Similarity Search → Context Formatting → LLM → Cited Answer**

The Markdown documents are read using Python and split using `MarkdownHeaderTextSplitter`. The documents are split based on `#` and `##` headers so that each disaster-management section becomes a meaningful retrieval unit.

Each chunk retains metadata such as the document name and section name. This metadata is later used to provide citations in the generated answer.

For vector search, the project uses OpenAI's `text-embedding-3-small` embedding model and ChromaDB as the vector store. A total of **36 chunks** from the 6 documents are stored in ChromaDB.

For each user question, the system performs similarity search and retrieves the **top 3 relevant chunks**. These chunks are formatted into context along with their source metadata and passed to `gpt-4.1-mini`.

## 3. Key Design Decisions

* **Header-based chunking:** Markdown headers were used because the source documents are structured into clear disaster-management sections.
* **Metadata-based citations:** File names and section names are stored with each chunk so that answers can identify their source.
* **Top-3 similarity retrieval:** Three relevant chunks are retrieved for each question to provide enough context without unnecessarily increasing the prompt size.
* **Context-only generation:** The LLM is instructed to answer using only the retrieved context.
* **Explicit fallback:** When the required information is not available in the provided documents, the system returns:

  `Not found in the provided documents.`

## 4. Hallucination Check

The prompt explicitly instructs the LLM:

1. Do not use outside knowledge.
2. Answer only from the provided context.
3. Do not use information from unrelated retrieved chunks.
4. Return the exact fallback response when the answer is not present.

The test dataset contains both answerable and unanswerable questions. For example, questions about crop compensation, a private telecom vendor, a mayor's phone number, satellite models, and the flood return period of Nirmala river are not answered from outside knowledge and correctly return the fallback response.

## 5. Testing and Results

A test set containing **20 questions** was used to evaluate the RAG pipeline. The questions include both questions whose answers are present in the documents and questions whose answers are intentionally absent.

The system successfully retrieved relevant sections and generated cited answers for the document-supported questions. It also demonstrated the required "not found" behavior for questions whose information was not available in the supplied documents.

Example:

**Question:** What should be done before monsoon to reduce flood risk?

**Answer:** Before monsoon, the district must clean storm-water drains, inspect culverts, test dewatering pumps, mark low-lying settlements, and update contact lists for ward officers.

**Citation:** `flood_sop.md, FLOOD-2: Pre-Monsoon Preparedness`

## 6. Challenges

The main challenge was ensuring that retrieved information remained grounded in the provided documents. The project addresses this by combining structured chunking, metadata-based citations, similarity retrieval, and explicit LLM instructions to avoid outside knowledge.

The project also includes separate scripts for testing chunk creation, retrieval, and end-to-end RAG responses, making it possible to inspect different stages of the pipeline.
