# Disaster Management RAG Assistant

A Retrieval-Augmented Generation (RAG) system that answers disaster-management questions using information from a provided set of disaster-management documents.

The system retrieves relevant document sections from a ChromaDB vector store and uses an LLM to generate an answer based only on the retrieved context. The generated answer also includes the source document and section as a citation.

## 1. Project Overview

The objective of this project is to build a small RAG assistant for disaster-management guidelines.

The system uses six disaster-management documents covering:

* Flood response
* Cyclone preparedness
* Heatwave management
* Relief shelter management
* Risk communication
* District incident response

The documents are divided into meaningful sections using their Markdown headers. Each section is converted into a vector embedding and stored in ChromaDB.

When a user asks a question:

1. The question is converted into a vector representation.
2. ChromaDB performs similarity search.
3. The top 3 relevant document chunks are retrieved.
4. The retrieved chunks are formatted as context.
5. The context is provided to GPT-4.1-mini.
6. The model generates an answer using only the provided context.
7. The answer includes a citation containing the source filename and section.
8. If the answer is not available in the retrieved context, the system returns:

```text
Not found in the provided documents.
```

## 2. RAG Architecture

```text
                 Disaster Documents
                         |
                         v
              Read Markdown Files
                         |
                         v
          Markdown Header-based Chunking
                         |
                         v
              Add Section Metadata
                         |
                         v
              OpenAI Embeddings
          text-embedding-3-small
                         |
                         v
                    ChromaDB
                  Vector Store
                         |
                         |
User Question ----------+
                         |
                         v
                 Similarity Search
                    top_k = 3
                         |
                         v
              Retrieved Context
                         |
                         v
                  GPT-4.1-mini
                         |
                         v
             Answer + Source Citation
```

## 3. Document Processing and Chunking

The project uses `MarkdownHeaderTextSplitter` from LangChain.

The source documents are structured using Markdown headings:

```text
# District Flood Response SOP

## FLOOD-1: Alert Levels

...

## FLOOD-2: Pre-Monsoon Preparedness

...
```

The splitter uses the following headers:

```python
headers_to_split_on = [
    ("#", "Header 1"),
    ("##", "Header 2")
]
```

This creates section-level chunks while preserving the heading information as metadata.

For example, a chunk contains metadata such as:

```python
{
    "Header 1": "District Flood Response SOP",
    "Header 2": "FLOOD-2: Pre-Monsoon Preparedness",
    "name": "flood_sop.md"
}
```

The project currently produces 36 chunks from the six provided documents.

## 4. Metadata

Metadata is added to each document chunk so that the retrieved information can be traced back to its source.

The important metadata fields are:

* `Header 1` - document-level heading
* `Header 2` - section heading
* `name` - source filename

This metadata is later used to generate citations in the final answer.

Example:

```text
[Citation: flood_sop.md, FLOOD-2: Pre-Monsoon Preparedness]
```

## 5. Embeddings

The project uses OpenAI's:

```text
text-embedding-3-small
```

Embedding models convert text into numerical vector representations.

Both the document chunks and the user query are represented as vectors so that semantically similar content can be retrieved.

## 6. Vector Database

ChromaDB is used as the vector database.

The vector store is initialized with:

```python
Chroma(
    collection_name="disaster_docs",
    embedding_function=embedding_model,
    persist_directory="./chroma_db"
)
```

The collection is named:

```text
disaster_docs
```

The embeddings and document information are persisted locally in:

```text
./chroma_db
```

## 7. Retrieval Method

When a user submits a question, the system performs similarity search against the ChromaDB collection.

The retrieval function uses:

```python
vector_store.similarity_search(
    user_query,
    k=3
)
```

Therefore, the system retrieves the top 3 most relevant document chunks for each question.

Example:

```text
Question:
What should be done before monsoon to reduce flood risk?

Retrieved section:
FLOOD-2: Pre-Monsoon Preparedness
```

## 8. Answer Generation

The retrieved chunks are converted into a formatted context before being passed to the LLM.

The project uses:

```text
GPT-4.1-mini
```

The prompt instructs the model to:

* Use only the provided context.
* Not use outside knowledge.
* Give one clear answer.
* Include citations.
* Ignore unrelated retrieved chunks.
* Return a fixed fallback response when the answer is not present.

The fallback response is:

```text
Not found in the provided documents.
```

## 9. Citation Strategy

The system includes the source filename and section metadata in the context sent to the LLM.

For example:

```text
Before monsoon, the district must clean storm-water drains,
inspect culverts, test dewatering pumps, mark low-lying
settlements, and update contact lists for ward officers.

[Citation: flood_sop.md, FLOOD-2: Pre-Monsoon Preparedness]
```

This makes the generated answer traceable to the source section.

## 10. Hallucination Handling

The project uses a grounding instruction in the LLM prompt:

> Answer the question using ONLY the provided context.

The prompt also instructs the model not to use outside knowledge.

For questions where the answer is not available in the provided documents, the system is instructed to return:

```text
Not found in the provided documents.
```

The test dataset includes both answerable and unanswerable questions to check this behavior.

Examples of unanswerable questions include questions about:

* Exact compensation amounts not present in the documents
* Private telecom vendors
* Personal phone numbers
* Satellite models
* Flood return periods not mentioned in the documents

## 11. Testing

The project includes a test question dataset:

```text
data/test_questions.csv
```

The dataset contains 20 questions, including both questions whose answers are present in the documents and questions whose answers are intentionally absent.

The test script retrieves context and generates answers for the questions.

The results are saved to:

```text
test_questions_with_answers_context.csv
```

This output contains the test questions, retrieved context, and generated answers.

## 12. Sample Outputs

### Example 1

**Question:**

```text
What should be done before monsoon to reduce flood risk?
```

**Answer:**

```text
Before monsoon, the district must clean storm-water drains,
inspect culverts, test dewatering pumps, mark low-lying
settlements, and update contact lists for ward officers.

[Citation: flood_sop.md, FLOOD-2: Pre-Monsoon Preparedness]
```

### Example 2

**Question:**

```text
Who are the priority groups during a heatwave?
```

**Answer:**

```text
Priority groups during a heatwave include children, elderly
persons, outdoor workers, pregnant women, persons with
disabilities, people living in tin-roof homes, and people
without reliable cooling access.

[Citation: heatwave_action_plan.md, HEAT-2: Vulnerable Groups]
```

### Example 3 — Answer Not Present

**Question:**

```text
What is the exact compensation amount for damaged crops?
```

**Answer:**

```text
Not found in the provided documents.
```

## 13. Project Structure

```text
disaster-rag-assistant/
│
├── docs/
│   ├── cyclone_preparedness_sop.md
│   ├── district_incident_response_protocol.md
│   ├── flood_sop.md
│   ├── heatwave_action_plan.md
│   ├── relief_shelter_management_guidelines.md
│   └── risk_communication_checklist.md
│
├── data/
│   ├── source_metadata.csv
│   └── test_questions.csv
│
├── commons.py
├── rag.py
├── embedding_pipeline_all_files.py
├── embedding_pipeline_one_file.py
├── test_rag.py
├── test_retrieval.py
├── check_chunks.py
├── check_vector_store.py
│
├── test_questions_with_answers_context.csv
├── pyproject.toml
├── uv.lock
└── README.md
```

## 14. Setup

### Requirements

* Python 3.12+
* OpenAI API key
* Ubuntu/WSL or another Python environment

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd disaster-rag-assistant
```

### 2. Create and activate a virtual environment

Using `uv`:

```bash
uv venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Configure the OpenAI API key

Create a `.env` file:

```text
OPENAI_API_KEY=your_api_key_here
```

Do not commit the `.env` file to GitHub.

## 15. How to Run

### Step 1 — Create the vector store

Run the all-files embedding pipeline:

```bash
python embedding_pipeline_all_files.py
```

This reads the documents, creates chunks, generates embeddings, and stores them in ChromaDB.

### Step 2 — Run the RAG assistant

```bash
python rag.py
```

The program accepts a question and generates an answer using the retrieved document context.

### Step 3 — Test the system

Run:

```bash
python test_rag.py
```

The test results are saved to:

```text
test_questions_with_answers_context.csv
```

## 16. Key Technical Decisions

### Markdown header-based chunking

The documents are already organized using meaningful Markdown headings. Header-based splitting preserves the document's section structure and makes citations easier.

### Top-3 retrieval

The system retrieves three relevant chunks for each question. This provides enough context for the current dataset while limiting unrelated information sent to the LLM.

### ChromaDB

ChromaDB provides a simple local vector database suitable for this small RAG application.

### Grounded generation

The LLM is explicitly instructed to use only the retrieved context and not outside knowledge.

### Metadata-based citations

Filename and section metadata are preserved throughout the pipeline so that the final answer can identify its source.

## 17. Limitations

This is a small RAG prototype designed for the provided disaster-management dataset.

Current limitations include:

* Retrieval uses a fixed top-3 setting.
* The project currently works with the provided Markdown documents.
* The system does not use reranking.
* The system does not use hybrid keyword + vector search.
* Evaluation is based on a small 20-question test set.
* The generated answer quality depends on the retrieved context and the LLM.
* Citation generation is performed through the prompt rather than a separate deterministic citation layer.

## 18. Future Improvements

Possible improvements include:

* Support for PDF, CSV and Excel input files.
* Hybrid search combining keyword and vector retrieval.
* Reranking retrieved chunks.
* More comprehensive automated evaluation.
* Better citation validation.
* A web-based user interface.
* Retrieval confidence thresholds.
* Larger and more diverse evaluation datasets.

## 19. Research and References

The implementation was developed using documentation and learning resources related to:

* LangChain documentation
* Chroma documentation
* OpenAI API documentation
* Retrieval-Augmented Generation research

Relevant research:

* Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (2020).
* OpenAI Embeddings documentation.
* LangChain documentation for document splitting and retrieval.
* Chroma documentation for vector databases.

## 20. Conclusion

This project demonstrates a complete basic Retrieval-Augmented Generation pipeline for disaster-management guidelines.

The system processes structured documents, creates section-level chunks, generates embeddings, stores them in ChromaDB, retrieves relevant context for user questions, and generates grounded answers with source citations.

The system also includes a fallback mechanism for questions whose answers are not available in the provided documents.
