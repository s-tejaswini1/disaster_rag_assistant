from commons import get_vector_store


# Connect to the existing ChromaDB vector store
vector_store = get_vector_store()


# Test question used to check whether the correct document section is retrieved
user_query = "What should be done before monsoon to reduce flood risk?"


# Search ChromaDB for the 3 most relevant document chunks
results = vector_store.similarity_search(
    user_query,
    k=3
)


# Display the retrieved chunks
print(f"\nQuestion: {user_query}")
print(f"Number of retrieved chunks: {len(results)}")

for i, doc in enumerate(results, start=1):

    print("\n" + "=" * 60)
    print(f"RESULT {i}")
    print("=" * 60)

    print("Metadata:")
    print(doc.metadata)

    print("\nContent:")
    print(doc.page_content)