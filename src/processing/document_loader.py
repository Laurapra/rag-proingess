import os
from pathlib import Path
from typing import List, Dict
import PyPDF2
from docx import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from tqdm import tqdm
import re

class DocumentProcessor:
    """Clase para procesar diferentes tipos de documentos"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def load_pdf(self, file_path: str) -> str:
        """
        Cargar texto de un archivo PDF
        
        Por qué: Los PDFs tienen estructura compleja, necesitamos extraer el texto plano
        """
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error leyendo PDF {file_path}: {str(e)}")
        return text
    
    def load_docx(self, file_path: str) -> str:
        """
        Cargar texto de un archivo DOCX
        
        Por qué: Word tiene formato XML, usamos python-docx para parsearlo
        """
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error leyendo DOCX {file_path}: {str(e)}")
        return text
    
    def load_txt(self, file_path: str) -> str:
        """
        Cargar texto de un archivo TXT
        
        Por qué: Es simple texto plano, solo necesitamos leer el archivo
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Intentar con otra codificación
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                print(f"Error leyendo TXT {file_path}: {str(e)}")
                return ""
    
    def clean_text(self, text: str) -> str:
        """
        Limpiar y normalizar el texto
        
        Por qué: Los documentos pueden tener caracteres extraños, espacios múltiples, etc.
        Esto mejora la calidad de las búsquedas
        """
        # Eliminar múltiples espacios
        text = re.sub(r'\s+', ' ', text)
        # Eliminar saltos de línea múltiples
        text = re.sub(r'\n+', '\n', text)
        # Eliminar espacios al inicio y final
        text = text.strip()
        return text
    
    def load_document(self, file_path: str) -> Dict:
        """
        Cargar un documento según su extensión
        
        Retorna un diccionario con metadata del documento
        """
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        # Cargar según el tipo
        if extension == '.pdf':
            text = self.load_pdf(str(file_path))
        elif extension in ['.docx', '.doc']:
            text = self.load_docx(str(file_path))
        elif extension == '.txt':
            text = self.load_txt(str(file_path))
        else:
            print(f"Formato no soportado: {extension}")
            return None
        
        # Limpiar el texto
        text = self.clean_text(text)
        
        return {
            'filename': file_path.name,
            'path': str(file_path),
            'text': text,
            'extension': extension,
            'size': len(text)
        }
    
    def load_documents_from_directory(self, directory: str) -> List[Dict]:
        """
        Cargar todos los documentos de un directorio
        
        Por qué: Necesitamos procesar múltiples documentos en batch
        """
        documents = []
        directory = Path(directory)
        
        # Buscar todos los archivos soportados
        supported_extensions = ['.pdf', '.docx', '.doc', '.txt']
        files = [f for f in directory.iterdir() 
                if f.is_file() and f.suffix.lower() in supported_extensions]
        
        print(f"\n Encontrados {len(files)} documentos")
        
        for file_path in tqdm(files, desc="Cargando documentos"):
            doc = self.load_document(str(file_path))
            if doc and doc['text']:
                documents.append(doc)
        
        return documents
    
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        Dividir documentos en chunks (fragmentos)
        

        - Los LLMs tienen límite de contexto
        - Chunks pequeños = búsquedas más precisas
        - Overlap = no perdemos información entre chunks
        """
        chunked_docs = []
        
        print(f"\nDividiendo documentos en chunks de {self.chunk_size} caracteres...")
        
        for doc in tqdm(documents, desc="Chunking"):
            # Dividir el texto en chunks
            chunks = self.text_splitter.split_text(doc['text'])
            
            # Crear un documento por cada chunk con metadata
            for i, chunk in enumerate(chunks):
                chunked_docs.append({
                    'text': chunk,
                    'metadata': {
                        'filename': doc['filename'],
                        'chunk_id': i,
                        'total_chunks': len(chunks),
                        'source': doc['path']
                    }
                })
        
        print(f"Total de chunks creados: {len(chunked_docs)}")
        return chunked_docs
    
    def process_documents(self, directory: str) -> List[Dict]:
        """
        Proceso completo: cargar, limpiar y dividir documentos
        
        Este es el método principal que usarás
        """
        print("Iniciando procesamiento de documentos...")
        
        # 1. Cargar documentos
        documents = self.load_documents_from_directory(directory)
        
        if not documents:
            print("No se encontraron documentos para procesar")
            return []
        
        print(f"Cargados {len(documents)} documentos exitosamente")
        
        # 2. Dividir en chunks
        chunked_docs = self.chunk_documents(documents)
        
        return chunked_docs


# Función helper para uso rápido
def process_documents_from_folder(folder_path: str, chunk_size: int = 500, chunk_overlap: int = 50):
    """
    Función simple para procesar documentos de una carpeta
    """
    processor = DocumentProcessor(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return processor.process_documents(folder_path)