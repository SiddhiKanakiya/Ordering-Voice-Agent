from llama_index.core import VectorStoreIndex, Settings, StorageContext, load_index_from_storage, SimpleDirectoryReader
from llama_index.llms.groq import Groq
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
import chromadb
from llama_index.llms.openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv(".env")
# Settings.llm = Ollama(model="llama3.1:8b", request_timeout=200)
Settings.embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
#  llm = groq.LLM(model="llama-3.3-70b-versatile"),
# Settings.llm = Groq(model="llama-3.3-70b-versatile") 
Settings.llm  = OpenAI(model="gpt-4o-mini")


# Create DB
chroma_client = chromadb.PersistentClient(path="./chroma_db")
chroma_collection = chroma_client.get_or_create_collection("rag_collection")
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
storage_context = StorageContext.from_defaults(
    vector_store=vector_store
)
                                  
data_dir = "./data"
documents = SimpleDirectoryReader(data_dir).load_data()
index = VectorStoreIndex.from_documents(documents, storage_context=storage_context)
# index.storage_context.persist(persist_dir=storage_dir)

print("Index built and saved.")