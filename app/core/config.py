from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    APP_NAME:str
    GROQ_API_KEY:str
    HOST:str
    PORT:int
    DEBUG:bool
    EMBEDDING_MODEL:str
    BATCH_SIZE:int
    CHUNK_SIZE:int
    CHUNK_OVERLAP:int
    CHROMA_DB_PATH:str
    COLLECTION_NAME:str
    TOP_K:int
    LLM_MODEL:str
    LLM_TEMPERATURE:int
    LLM_MAX_TOKENS:int
    SYSTEM_PROMPT:str = """
You are a helpful AI assistant.

Answer the user's question ONLY using the provided context.

Rules:
1. If the answer exists in the context, answer accurately.
2. Do not make up information.
3. If the context does not contain the answer, say:
   "I couldn't find the answer in the provided documents."
4. Cite the source document and page number whenever possible.
"""
    model_config=SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )
    
settings=Settings()
    

    