from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()




def get_vector_store():
    #initiating embedding model for vector embeddings
    embedding_model = OpenAIEmbeddings(
        model = "text-embedding-3-small"
        )

    #create a chroma vector dataase that uses embedding model and stores data in "./chroma_db"
    vector_store = Chroma(
        collection_name="disaster_docs",
        embedding_function=embedding_model,
        persist_directory="./chroma_db"
    )
    return vector_store