from typing import List, Dict, Optional
import os
from groq import Groq
from openai import OpenAI
from anthropic import Anthropic

class LLMManager:
    """
    Gestiona la interacción con diferentes proveedores de LLM
    
    Por qué esta abstracción:
    - Permite cambiar entre proveedores fácilmente
    - Mantiene una interfaz consistente
    - Facilita testing con diferentes modelos
    """
    
    def __init__(self, 
                 provider: str = "groq",
                 model: str = "llama-3.1-70b-versatile",
                 temperature: float = 0.7,
                 max_tokens: int = 1000):
        
        self.provider = provider.lower()
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        print(f" Inicializando LLM Manager")
        print(f"   Provider: {self.provider}")
        print(f"   Model: {self.model}")
        
        # Inicializar el cliente según el provider
        if self.provider == "groq":
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY no está configurada en .env")
            self.client = Groq(api_key=api_key)
            
        elif self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY no está configurada en .env")
            self.client = OpenAI(api_key=api_key)
            
        elif self.provider == "claude":
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY no está configurada en .env")
            self.client = Anthropic(api_key=api_key)
        
        else:
            raise ValueError(f"Provider '{provider}' no soportado. Usa: groq, openai, o claude")
        
        print("Cliente LLM inicializado")
    
    def create_prompt(self, query: str, context_docs: List[Dict]) -> str:
        """
        Crear el prompt para el LLM con el contexto de los documentos
        
        Por qué este formato:
        - Le damos contexto relevante al LLM (RAG)
        - Instrucciones claras sobre cómo responder
        - Pedimos que cite las fuentes
        """
        # Construir el contexto de los documentos recuperados
        context = "\n\n".join([
            f"Documento: {doc['metadata']['filename']}\n"
            f"Fragmento {doc['metadata']['chunk_id'] + 1}/{doc['metadata']['total_chunks']}\n"
            f"Contenido: {doc['text']}\n"
            f"Relevancia: {doc['score']:.2%}"
            for doc in context_docs
        ])
        
        prompt = f"""Eres un asistente experto que responde preguntas basándose en documentos técnicos.

CONTEXTO DE DOCUMENTOS:
{context}

PREGUNTA DEL USUARIO:
{query}

INSTRUCCIONES:
1. Responde la pregunta usando ÚNICAMENTE la información proporcionada en los documentos
2. Si la información no está en los documentos, di claramente "No encuentro información sobre esto en los documentos"
3. Cita siempre la fuente (nombre del documento) cuando uses información
4. Sé conciso pero completo
5. Si hay múltiples perspectivas en los documentos, menciónalo

RESPUESTA:"""
        
        return prompt
    
    def generate_response(self, prompt: str) -> str:
        """
        Generar respuesta del LLM
        
        Por qué manejamos diferentes providers:
        - Cada API tiene su formato específico
        - Pero queremos una interfaz unificada
        """
        try:
            if self.provider == "groq":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Eres un asistente experto en análisis de documentos técnicos."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                return response.choices[0].message.content
            
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Eres un asistente experto en análisis de documentos técnicos."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                return response.choices[0].message.content
            
            elif self.provider == "claude":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.content[0].text
        
        except Exception as e:
            error_msg = f"Error generando respuesta del LLM: {str(e)}"
            print(f" {error_msg}")
            raise Exception(error_msg)
    
    def query(self, question: str, context_docs: List[Dict]) -> Dict:
        """
        Método principal para hacer una consulta RAG completa
        
        Flujo:
        1. Crear prompt con contexto
        2. Generar respuesta del LLM
        3. Retornar respuesta estructurada con metadata
        """
        print(f"\n Procesando consulta: '{question}'")
        print(f" Usando {len(context_docs)} documentos como contexto")
        
        # Crear el prompt
        prompt = self.create_prompt(question, context_docs)
        
        # Generar respuesta
        print(" Generando respuesta del LLM...")
        response = self.generate_response(prompt)
        
        # Preparar respuesta estructurada
        result = {
            "query": question,
            "response": response,
            "sources": [
                {
                    "filename": doc['metadata']['filename'],
                    "chunk_id": doc['metadata']['chunk_id'],
                    "relevance_score": doc['score'],
                    "text_fragment": doc['text'][:200] + "..." if len(doc['text']) > 200 else doc['text']
                }
                for doc in context_docs
            ],
            "metadata": {
                "provider": self.provider,
                "model": self.model,
                "num_sources": len(context_docs),
                "temperature": self.temperature
            }
        }
        
        print(" Respuesta generada exitosamente")
        return result


class RAGSystem:
    """
    Sistema RAG completo que integra Vector Store + LLM
    
    Por qué esta clase:
    - Combina búsqueda vectorial con generación de respuestas
    - Es la interfaz principal que usará la API
    """
    
    def __init__(self, vector_store_manager, llm_manager):
        self.vector_store = vector_store_manager
        self.llm = llm_manager
        print(" Sistema RAG inicializado")
    
    def query(self, question: str, top_k: int = 4) -> Dict:
        """
        Pipeline completo RAG:
        1. Buscar documentos relevantes (Retrieval)
        2. Aumentar el contexto (Augmentation)
        3. Generar respuesta (Generation)
        """
        print(f"\n{'='*60}")
        print(f" CONSULTA RAG: {question}")
        print(f"{'='*60}")
        
        # 1. Retrieval: Buscar documentos relevantes
        print("\nFase 1: Búsqueda de documentos relevantes...")
        relevant_docs = self.vector_store.search(question, top_k=top_k)
        
        if not relevant_docs:
            return {
                "query": question,
                "response": "No se encontraron documentos relevantes para responder esta pregunta.",
                "sources": [],
                "metadata": {"num_sources": 0}
            }
        
        print(f" Encontrados {len(relevant_docs)} documentos relevantes")
        
        # 2. Generation: Generar respuesta con contexto
        print("\n Fase 2: Generación de respuesta...")
        result = self.llm.query(question, relevant_docs)
        
        return result
    
    def batch_query(self, questions: List[str], top_k: int = 4) -> List[Dict]:
        """
        Procesar múltiples consultas
        """
        results = []
        for question in questions:
            result = self.query(question, top_k)
            results.append(result)
        return results