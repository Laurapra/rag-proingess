from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import sys
from pathlib import Path

# Añadir el directorio src al path
sys.path.append(str(Path(__file__).parent.parent))

from models.vector_store import VectorStoreManager
from models.llm_manager import LLMManager, RAGSystem
import config

# Crear la aplicación FastAPI
app = FastAPI(
    title="RAG Document Query API",
    description="API para consultar documentos usando RAG (Retrieval-Augmented Generation)",
    version="1.0.0"
)

# Configurar CORS (importante para n8n)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos Pydantic para validación de requests/responses
class QueryRequest(BaseModel):
    """
    Modelo para las consultas
    
    Por qué Pydantic:
    - Valida automáticamente los datos
    - Genera documentación automática
    - Type hints para mejor desarrollo
    """
    query: str = Field(..., description="Pregunta o consulta en lenguaje natural", min_length=3)
    top_k: Optional[int] = Field(4, description="Número de documentos relevantes a recuperar", ge=1, le=10)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "¿Cuál es el objetivo del plan estratégico?",
                "top_k": 4
            }
        }

class Source(BaseModel):
    """Modelo para las fuentes de información"""
    filename: str
    chunk_id: int
    relevance_score: float
    text_fragment: str

class QueryResponse(BaseModel):
    """Modelo para las respuestas"""
    query: str
    response: str
    sources: List[Source]
    metadata: Dict

class HealthResponse(BaseModel):
    """Modelo para el health check"""
    status: str
    message: str
    config: Dict

class StatsResponse(BaseModel):
    """Modelo para las estadísticas del sistema"""
    vectorstore_stats: Dict
    llm_config: Dict
    system_ready: bool

# Variables globales para el sistema RAG
vector_store: Optional[VectorStoreManager] = None
llm_manager: Optional[LLMManager] = None
rag_system: Optional[RAGSystem] = None

@app.on_event("startup")
async def startup_event():
    """
    Inicializar el sistema al arrancar la API
    
    Por qué en startup:
    - Cargar modelos una sola vez
    - Verificar configuración
    - Preparar el sistema antes de recibir requests
    """
    global vector_store, llm_manager, rag_system
    
    print("\n" + "="*60)
    print(" INICIANDO API RAG DOCUMENT QUERY")
    print("="*60)
    
    # Validar configuración
    is_valid, errors = config.validate_config()
    if not is_valid:
        print("❌ Error en la configuración:")
        for error in errors:
            print(f"   - {error}")
        print("\nPor favor, configura las variables de entorno necesarias en el archivo .env")
        sys.exit(1)
    
    print("\n Configuración validada")
    
    try:
        # Inicializar Vector Store
        print("\n Inicializando Vector Store...")
        vector_store = VectorStoreManager(
            embedding_model=config.EMBEDDING_MODEL,
            vectorstore_path=str(config.VECTORSTORE_DIR)
        )
        vector_store.initialize_collection(reset=False)
        
        # Inicializar LLM Manager
        print("\n Inicializando LLM Manager...")
        llm_manager = LLMManager(
            provider=config.LLM_PROVIDER,
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE,
            max_tokens=config.MAX_TOKENS
        )
        
        # Inicializar Sistema RAG
        print("\n Inicializando Sistema RAG...")
        rag_system = RAGSystem(vector_store, llm_manager)
        
        print("\n" + "="*60)
        print(" API LISTA PARA RECIBIR CONSULTAS")
        print("="*60)
        print(f"\n Documentación disponible en: http://{config.API_HOST}:{config.API_PORT}/docs")
        print(f" Redoc disponible en: http://{config.API_HOST}:{config.API_PORT}/redoc")
        
    except Exception as e:
        print(f"\n Error inicializando el sistema: {str(e)}")
        sys.exit(1)

@app.get("/", response_model=HealthResponse)
async def root():
    """
    Endpoint raíz - Health check
    
    Por qué:
    - Verificar que la API está funcionando
    - útil para monitoring
    - n8n puede usar esto para verificar disponibilidad
    """
    return {
        "status": "ok",
        "message": "RAG Document Query API está funcionando correctamente",
        "config": config.get_config_info()
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check detallado
    """
    return {
        "status": "healthy",
        "message": "Todos los sistemas operativos",
        "config": config.get_config_info()
    }

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """
    Obtener estadísticas del sistema
    
    Por qué:
    - Ver cuántos documentos hay indexados
    - Verificar configuración actual
    - útil para debugging
    """
    if not vector_store or not llm_manager:
        raise HTTPException(status_code=503, detail="Sistema no inicializado")
    
    return {
        "vectorstore_stats": vector_store.get_stats(),
        "llm_config": {
            "provider": llm_manager.provider,
            "model": llm_manager.model,
            "temperature": llm_manager.temperature,
            "max_tokens": llm_manager.max_tokens
        },
        "system_ready": True
    }

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Endpoint principal: Consultar documentos
    
    Este es el endpoint que n8n llamará
    
    Flujo:
    1. Recibe la consulta
    2. Busca documentos relevantes
    3. Genera respuesta con LLM
    4. Retorna respuesta estructurada
    """
    if not rag_system:
        raise HTTPException(
            status_code=503,
            detail="Sistema RAG no inicializado. Por favor, verifica la configuración."
        )
    
    try:
        # Procesar la consulta
        result = rag_system.query(
            question=request.query,
            top_k=request.top_k
        )
        
        return result
    
    except Exception as e:
        print(f"❌ Error procesando consulta: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando la consulta: {str(e)}"
        )

@app.post("/batch-query")
async def batch_query_documents(queries: List[str], top_k: int = 4):
    """
    Procesar múltiples consultas a la vez
    
    Por qué:
    - Eficiencia: procesar varias preguntas sin múltiples llamadas HTTP
    - útil para análisis batch
    """
    if not rag_system:
        raise HTTPException(status_code=503, detail="Sistema RAG no inicializado")
    
    try:
        results = rag_system.batch_query(queries, top_k=top_k)
        return {"results": results}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/test")
async def test_query():
    """
    Endpoint de prueba con una query predefinida
    
    Por qué:
    - Prueba rápida sin necesidad de enviar JSON
    - útil para verificar que todo funciona
    """
    if not rag_system:
        raise HTTPException(status_code=503, detail="Sistema RAG no inicializado")
    
    test_question = "¿Qué información importante contienen estos documentos?"
    
    try:
        result = rag_system.query(test_question, top_k=3)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    
    # Correr el servidor
    uvicorn.run(
        "main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True  # Auto-reload durante desarrollo
    )