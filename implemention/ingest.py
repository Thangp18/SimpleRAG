from langchain_core.runnables.graph_mermaid import MARKDOWN_SPECIAL_CHARS
import os 
from dotenv import load_dotenv
from glob import glob
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader, UnstructuredFileLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores.utils import DistanceStrategy
from langchain_experimental.text_splitter import SemanticChunker


"""
4 Bước 
Pipeline: Load -> Split -> Embed -> Store.
"""

# cấu hình đường dẫn và môi trường 
load_dotenv(override=True)

# định nghĩa đường dẫn tới thư mục 
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_PATH = os.path.join(PROJECT_ROOT, 'data')
DB_PATH = os.path.join(PROJECT_ROOT, 'vector_db')

# load dữ liệu
def load_docs():
    loader = DirectoryLoader(
            path=DATA_PATH,
            glob="**/*.md",
            loader_cls=UnstructuredFileLoader,
            show_progress=True,
            use_multithreading= True
            )
    docs = loader.load()
    return docs

# split docs
MARKDOWN_SEPARATORS = [
    '#\n#\n#\n#\n#\n#',
    "\n\n\n\n\n",
    "\n\n\n\n",
    "\n\n\n",
    "\n\n",
    "\n",
    " ",
    "",
]

def create_chunks(docs):
    # text_splitter = RecursiveCharacterTextSplitter(
    #     chunk_size= 200,
    #     chunk_overlap= 50,
    #     add_start_index=True,
    #     strip_whitespace= True,
    #     separators= MARKDOWN_SEPARATORS
    # )
    text_splitter = SemanticChunker(
        embeddings_function = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"),
        breakpoint_threshold_amount = 0.85,
    )
    chunks = text_splitter.split_documents(docs)
    print(f"Đã chia thành {len(chunks)} đoạn văn (chunks).")
    return chunks

# embedding 
def create_embeddings(chunks):
    print("Đang tạo Vector DB ")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_PATH,
        distance_strategy=DistanceStrategy.COSINE
    )
    collection = vector_store._collection
    print("Tổng số documents sau khi ingest: ", collection.count())
    
    sample_embedding = collection.get(include= ['embeddings'])
    dimensions = len(sample_embedding['embeddings'][0])
    print(f"Vector dimensions: {dimensions}")
    print(f"Hoàn tất! Database đã được lưu tại: {DB_PATH}")
    return vector_store
if __name__ == "__main__":
    documents = load_docs()
    chunks = create_chunks(documents)
    vector_store = create_embeddings(chunks)
