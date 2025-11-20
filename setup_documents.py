#!/usr/bin/env python3
import sys
from pathlib import Path

# Añadir src al path
sys.path.append(str(Path(__file__).parent / "src"))

from processing.document_loader import DocumentProcessor
from models.vector_store import VectorStoreManager
from config import config

def main():
    """
    Función principal para procesar e indexar documentos
    """
    print("\n" + "="*80)
    print("SISTEMA DE INDEXACIÓN DE DOCUMENTOS RAG")
    print("="*80)
    
    # Verificar que exista la carpeta de documentos
    if not config.DOCUMENTS_DIR.exists():
        print(f"\n❌ Error: La carpeta de documentos no existe: {config.DOCUMENTS_DIR}")
        print("Por favor, crea la carpeta 'documents' y añade tus archivos PDF, DOCX o TXT")
        return
    
    # Verificar que haya documentos
    doc_files = list(config.DOCUMENTS_DIR.glob("*.*"))
    if not doc_files:
        print(f"\n❌ Error: No hay documentos en {config.DOCUMENTS_DIR}")
        print("Por favor, añade archivos PDF, DOCX o TXT a la carpeta 'documents'")
        return
    
    print(f"\n📁 Carpeta de documentos: {config.DOCUMENTS_DIR}")
    print(f"📄 Archivos encontrados: {len(doc_files)}")
    
    # PASO 1: Procesar documentos
    print("\n" + "="*80)
    print("PASO 1: PROCESAMIENTO DE DOCUMENTOS")
    print("="*80)
    
    processor = DocumentProcessor(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP
    )
    
    print(f"\n⚙️  Configuración:")
    print(f"   - Tamaño de chunk: {config.CHUNK_SIZE} caracteres")
    print(f"   - Overlap: {config.CHUNK_OVERLAP} caracteres")
    print(f"\n💡 ¿Por qué chunks?")
    print(f"   Los chunks permiten búsquedas más precisas y evitan superar")
    print(f"   el límite de contexto del LLM")
    
    chunked_docs = processor.process_documents(str(config.DOCUMENTS_DIR))
    
    if not chunked_docs:
        print("\n❌ No se pudieron procesar los documentos")
        return
    
    # PASO 2: Crear Vector Store
    print("\n" + "="*80)
    print("PASO 2: CREACIÓN DEL VECTOR STORE")
    print("="*80)
    
    print(f"\n⚙️  Configuración:")
    print(f"   - Modelo de embeddings: {config.EMBEDDING_MODEL}")
    print(f"   - Ruta del vector store: {config.VECTORSTORE_DIR}")
    print(f"\n💡 ¿Qué son los embeddings?")
    print(f"   Son representaciones numéricas (vectores) del texto que")
    print(f"   capturan su significado semántico")
    
    vector_store = VectorStoreManager(
        embedding_model=config.EMBEDDING_MODEL,
        vectorstore_path=str(config.VECTORSTORE_DIR)
    )
    
    # Preguntar si resetear el vector store
    reset = True
    existing_data = (config.VECTORSTORE_DIR / "chroma.sqlite3").exists()
    
    if existing_data:
        print("\n⚠️  Ya existe un vector store")
        response = input("¿Deseas reemplazarlo? (s/n): ").lower()
        reset = response == 's'
    
    vector_store.initialize_collection(reset=reset)
    vector_store.add_documents(chunked_docs)
    
    # Guardar metadata
    metadata = {
        'total_documents': len(set([doc['metadata']['filename'] for doc in chunked_docs])),
        'total_chunks': len(chunked_docs),
        'chunk_size': config.CHUNK_SIZE,
        'chunk_overlap': config.CHUNK_OVERLAP,
        'embedding_model': config.EMBEDDING_MODEL
    }
    vector_store.save_metadata(metadata)
    
    # PASO 3: Verificación
    print("\n" + "="*80)
    print("PASO 3: VERIFICACIÓN")
    print("="*80)
    
    stats = vector_store.get_stats()
    print("\n✅ Vector Store creado exitosamente!")
    print("\n📊 Estadísticas finales:")
    print(f"   - Total de documentos originales: {metadata['total_documents']}")
    print(f"   - Total de chunks indexados: {metadata['total_chunks']}")
    print(f"   - Modelo de embeddings: {metadata['embedding_model']}")
    
    # Prueba de búsqueda
    print("\n" + "="*80)
    print("PRUEBA DE BÚSQUEDA")
    print("="*80)
    
    test_query = "información importante"
    print(f"\n🔍 Probando búsqueda con query: '{test_query}'")
    
    results = vector_store.search(test_query, top_k=3)
    
    if results:
        print(f"\n✅ Encontrados {len(results)} resultados relevantes:")
        for i, result in enumerate(results, 1):
            print(f"\n   {i}. {result['metadata']['filename']}")
            print(f"      Score: {result['score']:.2%}")
            print(f"      Preview: {result['text'][:100]}...")
    
    print("\n" + "="*80)
    print("✅ INDEXACIÓN COMPLETADA")
    print("="*80)
    print("\n📝 Siguientes pasos:")
    print("   1. Configura tu API key en el archivo .env")
    print("   2. Ejecuta: python src/api/main.py")
    print("   3. Accede a la documentación en: http://localhost:8000/docs")
    print("   4. Prueba consultas desde n8n")
    print("\n")

if __name__ == "__main__":
    main()