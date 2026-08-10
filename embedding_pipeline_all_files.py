from langchain_text_splitters import MarkdownHeaderTextSplitter
#pathlib used to work with files
from pathlib import Path
from dotenv import load_dotenv
from commons import get_vector_store

load_dotenv()

# find the docs directory
docs_path = Path("docs")
print(docs_path)
print(type(docs_path))

#find all the md files inside docs folder
files = list(docs_path.glob("*.md"))
print(f"Found {len(files)} MarkDown files")

#splitting--> define the markdown headers
headers_to_split_on = [
    ("#", "Header 1"),
    ("##", "Header 2")
]

#create a md_splitter to split the content based on headers
md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on)


#to append all chunks from all files to all_chunks.
all_chunks = []


#  read all the files and
for file_name in files:
    with open(file_name, "r", encoding= "UTF-8") as file:
        mdfile_content = file.read()
    #splitting text into chunks
    chunks = md_splitter.split_text(mdfile_content)


    #adding file name to metadata
    for chunk in chunks:
        chunk.metadata["file_name"]= file_name.name
        
    all_chunks += chunks
  
#print(all_chunks)

vector_store = get_vector_store()

#create vector embeddings and add to vector database
vector_store.add_documents(all_chunks)




