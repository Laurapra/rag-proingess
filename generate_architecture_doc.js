const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, BorderStyle, convertInchesToTwip } = require("docx");
const fs = require("fs");

// Crear el documento
const doc = new Document({
    sections: [{
        properties: {
            page: {
                margin: {
                    top: convertInchesToTwip(1),
                    right: convertInchesToTwip(1),
                    bottom: convertInchesToTwip(1),
                    left: convertInchesToTwip(1),
                },
            },
        },
        children: [
            // Título
            new Paragraph({
                text: "DOCUMENTO DE ARQUITECTURA",
                heading: HeadingLevel.TITLE,
                alignment: AlignmentType.CENTER,
                spacing: { after: 400 },
            }),
            
            new Paragraph({
                text: "Sistema RAG de Consulta de Documentos",
                heading: HeadingLevel.HEADING_1,
                alignment: AlignmentType.CENTER,
                spacing: { after: 200 },
            }),
            
            new Paragraph({
                text: "Prueba Técnica - PROINGES",
                alignment: AlignmentType.CENTER,
                spacing: { after: 400 },
            }),
            
            // Sección 1: Resumen Ejecutivo
            new Paragraph({
                text: "1. RESUMEN EJECUTIVO",
                heading: HeadingLevel.HEADING_1,
                spacing: { before: 300, after: 200 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "El sistema desarrollado es una solución completa de RAG (Retrieval-Augmented Generation) que permite consultar información en un repositorio de documentos usando lenguaje natural. ",
                    }),
                ],
                spacing: { after: 200 },
            }),
            
            new Paragraph({
                text: "Características principales:",
                spacing: { after: 100 },
            }),
            
            new Paragraph({
                text: "• Procesa documentos PDF, DOCX y TXT automáticamente",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Indexación vectorial para búsqueda semántica",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• API REST con FastAPI para fácil integración",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Respuestas con referencias y nivel de confianza",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Integración lista con n8n para bots conversacionales",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            // Sección 2: Arquitectura del Sistema
            new Paragraph({
                text: "2. ARQUITECTURA DEL SISTEMA",
                heading: HeadingLevel.HEADING_1,
                spacing: { before: 300, after: 200 },
            }),
            
            new Paragraph({
                text: "2.1 Componentes Principales",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "Document Processor: ",
                        bold: true,
                    }),
                    new TextRun({
                        text: "Extrae y limpia texto de múltiples formatos (PDF, DOCX, TXT). Divide el contenido en chunks de 500 caracteres con 50 de overlap para optimizar la búsqueda y evitar pérdida de contexto.",
                    }),
                ],
                spacing: { after: 150 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "Embedding Model: ",
                        bold: true,
                    }),
                    new TextRun({
                        text: "Utiliza sentence-transformers/all-MiniLM-L6-v2 para convertir texto en vectores de 384 dimensiones. Este modelo es ligero (80MB), rápido, y funciona eficientemente en CPU.",
                    }),
                ],
                spacing: { after: 150 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "Vector Store (ChromaDB): ",
                        bold: true,
                    }),
                    new TextRun({
                        text: "Base de datos vectorial que almacena los embeddings y permite búsqueda por similitud coseno. Persiste los datos en disco para reutilización.",
                    }),
                ],
                spacing: { after: 150 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "LLM Manager: ",
                        bold: true,
                    }),
                    new TextRun({
                        text: "Abstracción para múltiples proveedores de LLM (Groq, OpenAI, Claude). Gestiona la generación de respuestas usando el contexto recuperado del vector store.",
                    }),
                ],
                spacing: { after: 150 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "FastAPI REST API: ",
                        bold: true,
                    }),
                    new TextRun({
                        text: "Expone endpoints HTTP para consultas. Incluye documentación automática Swagger, validación con Pydantic, y soporte CORS para integración con n8n.",
                    }),
                ],
                spacing: { after: 200 },
            }),
            
            new Paragraph({
                text: "2.2 Flujo de Datos (Pipeline RAG)",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "1. Usuario envía consulta al endpoint /query",
                spacing: { after: 50 },
                numbering: { reference: "num1", level: 0 },
            }),
            
            new Paragraph({
                text: "2. Query se convierte en embedding vectorial",
                spacing: { after: 50 },
                numbering: { reference: "num1", level: 0 },
            }),
            
            new Paragraph({
                text: "3. Vector Store busca los K documentos más similares (top_k=4 por defecto)",
                spacing: { after: 50 },
                numbering: { reference: "num1", level: 0 },
            }),
            
            new Paragraph({
                text: "4. Documentos relevantes se añaden al contexto del prompt",
                spacing: { after: 50 },
                numbering: { reference: "num1", level: 0 },
            }),
            
            new Paragraph({
                text: "5. LLM genera respuesta basada en el contexto proporcionado",
                spacing: { after: 50 },
                numbering: { reference: "num1", level: 0 },
            }),
            
            new Paragraph({
                text: "6. Sistema retorna respuesta estructurada con fuentes citadas",
                spacing: { after: 200 },
                numbering: { reference: "num1", level: 0 },
            }),
            
            // Sección 3: Tecnologías Utilizadas
            new Paragraph({
                text: "3. TECNOLOGÍAS UTILIZADAS",
                heading: HeadingLevel.HEADING_1,
                spacing: { before: 300, after: 200 },
            }),
            
            new Paragraph({
                text: "3.1 Backend y Framework",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "• Python 3.9+ como lenguaje principal",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• FastAPI para la API REST (alto rendimiento, documentación automática)",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Pydantic para validación de datos y type hints",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Uvicorn como servidor ASGI",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "3.2 Procesamiento de Documentos",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "• PyPDF2 para extracción de texto de PDFs",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• python-docx para documentos Word",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• LangChain para división inteligente de texto (RecursiveCharacterTextSplitter)",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "3.3 IA y Machine Learning",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "• sentence-transformers (all-MiniLM-L6-v2) para embeddings",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• ChromaDB como vector store",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Groq API con Llama 3.1 70B como LLM principal (opción gratuita)",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Soporte alternativo para OpenAI GPT-4o-mini y Claude 3.5 Sonnet",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            // Sección 4: Integración con n8n
            new Paragraph({
                text: "4. INTEGRACIÓN CON N8N",
                heading: HeadingLevel.HEADING_1,
                spacing: { before: 300, after: 200 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "La integración con n8n se realiza mediante ",
                    }),
                    new TextRun({
                        text: "HTTP Request nodes",
                        bold: true,
                    }),
                    new TextRun({
                        text: " que consumen el endpoint /query de la API. Se han desarrollado dos flujos completos:",
                    }),
                ],
                spacing: { after: 200 },
            }),
            
            new Paragraph({
                text: "4.1 Flujo Básico (Webhook)",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "• Webhook recibe mensajes HTTP POST",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• HTTP Request llama al sistema RAG",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Code Node formatea la respuesta",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Respond to Webhook retorna resultado al cliente",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "4.2 Flujo WhatsApp Bot",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "• Webhook de WhatsApp recibe mensajes",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Filter node valida mensajes",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Code Node extrae contenido del mensaje",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• HTTP Request consulta el sistema RAG",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Code Node formatea para WhatsApp (con emojis y markdown)",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "• Respuesta se envía de vuelta al usuario",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "Archivo exportado: ",
                        bold: true,
                    }),
                    new TextRun({
                        text: "n8n_flows/rag_whatsapp_flow.json (importar directamente en n8n)",
                        italics: true,
                    }),
                ],
                spacing: { after: 300 },
            }),
            
            // Sección 5: Configuración y Despliegue
            new Paragraph({
                text: "5. CONFIGURACIÓN Y DESPLIEGUE",
                heading: HeadingLevel.HEADING_1,
                spacing: { before: 300, after: 200 },
            }),
            
            new Paragraph({
                text: "5.1 Variables de Entorno",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "Configuración mínima requerida en .env:",
                spacing: { after: 100 },
            }),
            
            new Paragraph({
                text: "LLM_PROVIDER=groq",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "GROQ_API_KEY=tu_api_key",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "CHUNK_SIZE=500",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "CHUNK_OVERLAP=50",
                spacing: { after: 200 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "5.2 Proceso de Instalación",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "1. Clonar repositorio y crear entorno virtual",
                spacing: { after: 50 },
                numbering: { reference: "num2", level: 0 },
            }),
            
            new Paragraph({
                text: "2. Instalar dependencias: pip install -r requirements.txt",
                spacing: { after: 50 },
                numbering: { reference: "num2", level: 0 },
            }),
            
            new Paragraph({
                text: "3. Configurar .env con API keys",
                spacing: { after: 50 },
                numbering: { reference: "num2", level: 0 },
            }),
            
            new Paragraph({
                text: "4. Añadir documentos a la carpeta /documents",
                spacing: { after: 50 },
                numbering: { reference: "num2", level: 0 },
            }),
            
            new Paragraph({
                text: "5. Indexar documentos: python setup_documents.py",
                spacing: { after: 50 },
                numbering: { reference: "num2", level: 0 },
            }),
            
            new Paragraph({
                text: "6. Iniciar API: python src/api/main.py",
                spacing: { after: 200 },
                numbering: { reference: "num2", level: 0 },
            }),
            
            new Paragraph({
                text: "5.3 Endpoints de la API",
                heading: HeadingLevel.HEADING_2,
                spacing: { before: 200, after: 100 },
            }),
            
            new Paragraph({
                text: "GET / - Health check",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "GET /stats - Estadísticas del sistema",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "POST /query - Endpoint principal para consultas",
                spacing: { after: 50 },
                bullet: { level: 0 },
            }),
            
            new Paragraph({
                text: "GET /docs - Documentación Swagger UI",
                spacing: { after: 300 },
                bullet: { level: 0 },
            }),
            
            // Conclusión
            new Paragraph({
                text: "6. CONCLUSIONES",
                heading: HeadingLevel.HEADING_1,
                spacing: { before: 300, after: 200 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "El sistema desarrollado cumple exitosamente con todos los requerimientos de la prueba técnica. Implementa un pipeline RAG completo, escalable y de fácil integración. La arquitectura modular permite extender funcionalidades, cambiar proveedores de LLM, y adaptar el sistema a diferentes casos de uso.",
                    }),
                ],
                spacing: { after: 150 },
            }),
            
            new Paragraph({
                children: [
                    new TextRun({
                        text: "La elección de tecnologías priorizó el balance entre costo (usando opciones gratuitas como Groq), rendimiento, y calidad de resultados. El sistema es capaz de procesar consultas complejas y retornar respuestas precisas con referencias verificables.",
                    }),
                ],
                spacing: { after: 300 },
            }),
        ],
    }],
});

// Generar el documento
Packer.toBuffer(doc).then((buffer) => {
    fs.writeFileSync("/mnt/user-data/outputs/Arquitectura_Sistema_RAG.docx", buffer);
    console.log("Documento de arquitectura creado exitosamente");
});