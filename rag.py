from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
from commons import get_vector_store

load_dotenv()

# getting context docs
def retrieve_context(vector_store, user_query):
    context_docs= vector_store.similarity_search(
                        user_query,
                        k=3
                    )
    return context_docs

#process/convert relevant chunks into format text/context
def process_context(context_docs):
    context = ""

    for doc in context_docs:
    #print(doc)  #object of document/ document data type
        # context += doc.page_content + "\t"+ "citation:" + str(doc.metadata) + "\n\n"

         file_name = doc.metadata.get("name")
         #section = doc.metadata.get("Header 1")
         section = doc.metadata.get("Header 2")

         context += (
            f"{doc.page_content}\n"
            f"[Citation: {file_name}, {section}]\n\n"
        )
    return context

#llm generates answer using retrived document context
def get_answer(user_query, context):
    # create llm
    llm =  ChatOpenAI(
        model = "gpt-4.1-mini"
    )
    prompt = f"""
                You are a disaster management assistant.

                Answer the question using ONLY the provided context.

                    Rules:
                    1. Do not use outside knowledge.
                    2. Give one clear, concise answer.
                    3. Include the citation in this format:
                    [Citation: filename, section, subsections]
                    4. Do not mention information from unrelated retrieved chunks.
                    5. If the context does not contain the answer, reply exactly:
                    Not found in the provided documents.
                context:
                {context}

                Query/Question:
                {user_query}
                """

    response = llm.invoke(prompt)
    return response.content

def chat(user_query):

    #connect to existing chromadb vector store
    vector_store = get_vector_store()
    #retrieve the relavant chunks
    context_docs = retrieve_context(vector_store, user_query)
    #convert retrieved relavant chunks(documents) into formatted context
    context = process_context(context_docs)
    #llm generates an answer for the query using only the context
    answer = get_answer(user_query, context)
    return answer

#runs only when this py file is executed directly
if __name__ == "__main__":
    user_query = "What is the exact compensation amount for damaged crops?"
    answer = chat(user_query)
    print(answer)
