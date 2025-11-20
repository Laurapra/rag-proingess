from typing import List, Dict, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import json
from pathlib import Path

class VectorStoreManager:
    """
    Gestiona el almacenamiento y búsqueda vectorial
    
    Por qué usamos esto:
    - Los embeddings convierten texto en vectores numéricos
    - Permite búsqueda por similitud semántica (no solo palabras exactas)
    - ChromaDB es como una base de datos pero para vectores
    """
    
    def __init__(self, 
                 embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
                 vectorstore_path: str = "./data/vectorstore",
                 collection_name: str = "documents"):
        
        print(f"   Inicializando Vector Store Manager...")
        print(f"   Modelo de embeddings: {embedding_model}")
        print(f"   Ruta del vector store: {vectorstore_path}")
        
        # Cargar modelo de embeddings
        print("Cargando modelo de embeddings (puede tardar la primera vez)...")
        self.embedding_model = SentenceTransformer(embedding_model)
        print("Modelo de embeddings cargado")
        
        # Configurar ChromaDB
        self.vectorstore_path = Path(vectorstore_path)
        self.vectorstore_path.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=str(self.vectorstore_path),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        self.collection_name = collection_name
        self.collection = None
    
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Convertir textos a embeddings (vectores numéricos)
        
        Por qué esto funciona:
        - El modelo está entrenado para que textos similares tengan vectores similares
        - Ej: "perro" y "canino" estarán cerca en el espacio vectorial
        """
        print(f"Generando embeddings para {len(texts)} textos...")
        embeddings = self.embedding_model.encode(
            texts, 
            show_progress_bar=True,
            convert_to_numpy=True
        )
        return embeddings
    
    def initialize_collection(self, reset: bool = False):
        """
        Inicializar o resetear la colección de ChromaDB
        
        Por qué: ChromaDB organiza los vectores en "colecciones" (como tablas en SQL)
        """
        if reset:
            try:
                self.client.delete_collection(name=self.collection_name)
                print(f"Colección '{self.collection_name}' eliminada")
            except:
                pass
        
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Colección de documentos procesados"}
        )
        print(f"Colección '{self.collection_name}' inicializada")
    
    def add_documents(self, documents: List[Dict], batch_size: int = 100):
        """
        Añadir documentos al vector store
        
        Por qué en batches:
        - Procesar muchos documentos a la vez puede consumir mucha memoria
        - Los batches permiten mostrar progreso
        """
        if self.collection is None:
            self.initialize_collection()
        
        print(f"\nAñadiendo {len(documents)} documentos al vector store...")
        
        # Preparar datos
        texts = [doc['text'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]
        ids = [f"doc_{i}" for i in range(len(documents))]
        
        # Generar embeddings
        embeddings = self.create_embeddings(texts)
        
        # Añadir en batches
        for i in range(0, len(documents), batch_size):
            batch_end = min(i + batch_size, len(documents))
            
            self.collection.add(
                embeddings=embeddings[i:batch_end].tolist(),
                documents=texts[i:batch_end],
                metadatas=metadatas[i:batch_end],
                ids=ids[i:batch_end]
            )
            
            print(f"   Procesados {batch_end}/{len(documents)} documentos")
        
        print("Todos los documentos añadidos al vector store")
    
    def search(self, query: str, top_k: int = 4) -> List[Dict]:
        """
        Buscar documentos similares a una consulta
        
        Cómo funciona:
        1. Convierte la query a embedding
        2. Busca los K vectores más cercanos (usando distancia coseno)
        3. Retorna los textos originales + metadata
        """
        if self.collection is None:
            self.initialize_collection()
        
        # Convertir query a embedding
        query_embedding = self.embedding_model.encode([query])[0]
        
        # Buscar en ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        
        # Formatear resultados
        formatted_results = []
        
        if results['documents'][0]:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None,
                    'score': 1 - results['distances'][0][i] if 'distances' in results else None
                })
        
        return formatted_results
    
    def get_stats(self) -> Dict:
        """
        Obtener estadísticas del vector store
        """
        if self.collection is None:
            self.initialize_collection()
        
        count = self.collection.count()
        
        return {
            'total_documents': count,
            'collection_name': self.collection_name,
            'embedding_model': str(self.embedding_model),
            'vectorstore_path': str(self.vectorstore_path)
        }
    
    def save_metadata(self, metadata: Dict):
        """
        Guardar metadata adicional del vector store
        """
        metadata_path = self.vectorstore_path / "metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"Metadata guardada en {metadata_path}")
    
    def load_metadata(self) -> Dict:
        """
        Cargar metadata del vector store
        """
        metadata_path = self.vectorstore_path / "metadata.json"
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                return json.load(f)
        return {}


def build_vector_store(documents: List[Dict], 
                      embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
                      vectorstore_path: str = "./data/vectorstore",
                      reset: bool = True) -> VectorStoreManager:
    """
    Función helper para construir el vector store desde documentos procesados
    """
    print("\n" + "="*60)
    print("CONSTRUYENDO VECTOR STORE")
    print("="*60)
    
    manager = VectorStoreManager(
        embedding_model=embedding_model,
        vectorstore_path=vectorstore_path
    )
    
    manager.initialize_collection(reset=reset)
    manager.add_documents(documents)
    
    stats = manager.get_stats()
    print("\n Estadísticas del Vector Store:")
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    return manager