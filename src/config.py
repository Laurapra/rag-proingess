"""
Configuración central del sistema RAG
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Directorios base
BASE_DIR = Path(__file__).parent.parent
DOCUMENTS_DIR = BASE_DIR / "documents"
DATA_DIR = BASE_DIR / "data"
VECTORSTORE_DIR = DATA_DIR / "vectorstore"
PROCESSED_DIR = DATA_DIR / "processed"

# Crear directorios si no existen
for directory in [DOCUMENTS_DIR, DATA_DIR, VECTORSTORE_DIR, PROCESSED_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

# LLM Provider
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Model Configuration
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-70b-versatile")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))

# Vector Store
VECTORSTORE_TYPE = os.getenv("VECTORSTORE_TYPE", "chromadb")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))

# Search Configuration
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "4"))
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))

# Formatos de documentos soportados
SUPPORTED_FORMATS = [".pdf", ".docx", ".txt", ".doc"]

def validate_config():
    """Validar que la configuración sea correcta"""
    errors = []
    
    if LLM_PROVIDER == "groq" and not GROQ_API_KEY:
        errors.append("GROQ_API_KEY no está configurada")
    elif LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY no está configurada")
    elif LLM_PROVIDER == "claude" and not ANTHROPIC_API_KEY:
        errors.append("ANTHROPIC_API_KEY no está configurada")
    
    if errors:
        return False, errors
    
    return True, []

def get_config_info():
    """Retornar información de la configuración actual"""
    return {
        "llm_provider": LLM_PROVIDER,
        "llm_model": LLM_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "vectorstore_type": VECTORSTORE_TYPE,
        "chunk_size": CHUNK_SIZE,
        "top_k_results": TOP_K_RESULTS
    }