# rag_test.py

import pandas as pd
from rag import retrieve_context, process_context, get_answer
from commons import get_vector_store

# Load the test questions from the CSV file.
df = pd.read_csv("data/test_questions.csv")
# print(df.columns)
# print(df.head())

#connect to the existing chromadb vector store that contains embedded document chunks
vector_store = get_vector_store()

#retrive relavant chunks and convert into formatted context and store in a new col "context "
df["context"] = df["question"].apply(
    lambda q: process_context(retrieve_context(vector_store,q))
)
print(df.head())
print(df.columns)

#llm generattes answer using retrieved context
df["answer"] = df.apply(
    lambda r: get_answer(r["question"], r["context"]),
    axis=1
)

#save the questions, retrieved context, and generated answers into a new CSV file for testing and evaluation.
df.to_csv("test_questions_with_answers_context.csv")

# Display the evaluation results. 
print(df[ [ "question_id", "question", "answer_present_in_documents", "likely_source_document", "answer" ] ].to_string(index=False))