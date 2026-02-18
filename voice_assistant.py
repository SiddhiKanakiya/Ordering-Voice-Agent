 
from dotenv import load_dotenv
from livekit.agents import Agent, AgentSession, RunContext
from voice_assistant_tools import VoiceAssistantTools
import prompt
from llama_index.core import (
    VectorStoreIndex, 
    SimpleDirectoryReader, 
    StorageContext, 
    load_index_from_storage,
    Settings
)
import chromadb
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.groq import Groq
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.openai import OpenAI

# uv run python basic_agent.py console
# Load environment variables
load_dotenv(".env")

class VoiceAssistant(Agent):
    """Voice assistant who will collect information about the caller and help them with their question"""
    
    def __init__(self,db):
        self.db = db
        self.menu_index = self.initialize_menu_index()
        va_tools = VoiceAssistantTools(db,[],self.menu_index)
        super().__init__(
            instructions=prompt.AGENT_INSTRUCTIONS,
            # tools = [va_tools.saveUserInformation, va_tools.transfer_to_human, va_tools.end_call]
            tools = [va_tools.find_customer_details, va_tools.save_customer_details, va_tools.check_menu, va_tools.check_menu_recomendations]
        )


    def initialize_menu_index(self):
        # reconnect to DB
        chroma_client = chromadb.PersistentClient(path="./chroma_db")
        collection = chroma_client.get_collection("rag_collection")

        Settings.embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
        # Settings.llm = Groq(model="llama-3.3-70b-versatile") 
        Settings.llm  = OpenAI(model="gpt-4o-mini")
        vector_store = ChromaVectorStore(
            chroma_collection=collection
        )

        storage_context = StorageContext.from_defaults(
            vector_store=vector_store
        )

        # Load index from vector store
        index = VectorStoreIndex.from_vector_store(
            vector_store=vector_store,
            storage_context=storage_context
        )
       
        return index 



    

    # # --- RAG Setup with Local Model ---
    # def initialize_menu_index(self):
    # # Set the local HuggingFace model as the default embedding model
    #     # This will download the model (~80MB) the first time you run it
    #     Settings.embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
        
    #     storage_dir = "./storage"
    #     data_dir = "./data"

    #     if os.path.exists(storage_dir) and os.listdir(storage_dir):
    #         print("Loading local embeddings from storage...")
    #         storage_context = StorageContext.from_defaults(persist_dir=storage_dir)
    #         index = load_index_from_storage(storage_context)
    #     else:
    #         print("Creating local embeddings with all-MiniLM-L6-v2...")
    #         documents = SimpleDirectoryReader(data_dir).load_data()
    #         index = VectorStoreIndex.from_documents(documents)
    #         index.storage_context.persist(persist_dir=storage_dir)
        
    #     return index.as_query_engine()
