#!/usr/bin/env python3
import sys
import argparse
from pathlib import Path
import json

# Añadir src al path
sys.path.append(str(Path(__file__).parent / "src"))

from models.vector_store import VectorStoreManager
from models.llm_manager import LLMManager, RAGSystem
import config

def print_result(result: dict):
    """Imprimir resultado de forma bonita"""
    print("\n" + "="*80)
    print(f"❓ PREGUNTA: {result['query']}")
    print("="*80)
    
    print(f"\n RESPUESTA:")
    print(f"{result['response']}")
    
    print(f"\n FUENTES ({len(result['sources'])}):")
    for i, source in enumerate(result['sources'], 1):
        print(f"\n   {i}.  {source['filename']}")
        print(f"       Relevancia: {source['relevance_score']:.2%}")
        print(f"       Fragmento: {source['text_fragment'][:150]}...")
    
    print("\n" + "="*80 + "\n")

def interactive_mode(rag_system: RAGSystem):
    """Modo interactivo para hacer múltiples consultas"""
    print("\n" + "="*80)
    print(" MODO INTERACTIVO - Sistema RAG")
    print("="*80)
    print("\nComandos:")
    print("  - Escribe tu pregunta y presiona Enter")
    print("  - 'exit' o 'quit' para salir")
    print("  - 'stats' para ver estadísticas")
    print("\n" + "="*80 + "\n")
    
    while True:
        try:
            query = input("Tu pregunta: ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['exit', 'quit', 'salir']:
                print("\n ¡Hasta luego!")
                break
            
            if query.lower() == 'stats':
                stats = rag_system.vector_store.get_stats()
                print("\n Estadísticas:")
                for key, value in stats.items():
                    print(f"   {key}: {value}")
                continue
            
            # Procesar la consulta
            result = rag_system.query(query)
            print_result(result)
        
        except KeyboardInterrupt:
            print("\n\n ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n Error: {str(e)}\n")

def single_query(rag_system: RAGSystem, query: str, output_json: bool = False):
    """Hacer una sola consulta"""
    result = rag_system.query(query)
    
    if output_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_result(result)

def main():
    parser = argparse.ArgumentParser(
        description='CLI para consultar el sistema RAG',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  # Consulta única
  python query_cli.py "¿Cuál es el objetivo del plan estratégico?"
  
  # Modo interactivo
  python query_cli.py --interactive
  
  # Salida en JSON
  python query_cli.py "pregunta" --json
        """
    )
    
    parser.add_argument(
        'query',
        nargs='?',
        help='Pregunta a consultar'
    )
    
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='Modo interactivo'
    )
    
    parser.add_argument(
        '-k', '--top-k',
        type=int,
        default=4,
        help='Número de documentos relevantes a recuperar (default: 4)'
    )
    
    parser.add_argument(
        '-j', '--json',
        action='store_true',
        help='Salida en formato JSON'
    )
    
    args = parser.parse_args()
    
    # Validar argumentos
    if not args.interactive and not args.query:
        parser.print_help()
        sys.exit(1)
    
    # Inicializar sistema
    print("\n Inicializando sistema RAG...")
    
    try:
        # Validar configuración
        is_valid, errors = config.validate_config()
        if not is_valid:
            print("\n Error en la configuración:")
            for error in errors:
                print(f"   - {error}")
            sys.exit(1)
        
        # Inicializar componentes
        vector_store = VectorStoreManager(
            embedding_model=config.EMBEDDING_MODEL,
            vectorstore_path=str(config.VECTORSTORE_DIR)
        )
        vector_store.initialize_collection(reset=False)
        
        llm_manager = LLMManager(
            provider=config.LLM_PROVIDER,
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE,
            max_tokens=config.MAX_TOKENS
        )
        
        rag_system = RAGSystem(vector_store, llm_manager)
        
        print(" Sistema inicializado\n")
        
        # Ejecutar según el modo
        if args.interactive:
            interactive_mode(rag_system)
        else:
            single_query(rag_system, args.query, args.json)
    
    except Exception as e:
        print(f"\n Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()