import chromadb
from chromadb.utils import embedding_functions
import uuid
import os

class VectorMemoryManager:
    """Gestor de Memoria Híbrida: RAG (Largo plazo) + Sliding Window (Corto plazo)."""
    
    def __init__(self, db_path="./jarvis_vectordb", short_term_limit=4):
        self.short_term_limit = short_term_limit
        self.short_term_history = []
        self.system_prompt = {}
        
        # 1. Conexión a la Base de Datos Vectorial Local
        self.client = chromadb.PersistentClient(path=db_path)
        
        # 2. Configuración del modelo de Embeddings (Ollama local)
        self.embedding_fn = embedding_functions.OllamaEmbeddingFunction(
            url="http://localhost:11434/api/embeddings",
            model_name="nomic-embed-text"
        )
        
        # 3. Creación o carga de la "Corteza Cerebral" (Colección)
        self.collection = self.client.get_or_create_collection(
            name="jarvis_long_term_memory",
            embedding_function=self.embedding_fn
        )

    def set_system_prompt(self, prompt_content: str):
        self.system_prompt = {"role": "system", "content": prompt_content}

    def save_interaction(self, user_text: str, jarvis_text: str, skip_long_term: bool = False):
        """Guarda la interacción. Si skip_long_term es True, ignora la BD Vectorial."""
        # --- A. Memoria a Corto Plazo (Siempre se guarda) ---
        self.short_term_history.append({"role": "user", "content": user_text})
        self.short_term_history.append({"role": "assistant", "content": jarvis_text})
        
        if len(self.short_term_history) > (self.short_term_limit * 2):
            self.short_term_history = self.short_term_history[-(self.short_term_limit * 2):]

        # --- B. Memoria a Largo Plazo (Seguridad) ---
        if skip_long_term:
            return # 🛡️ Abortamos el guardado si la info viene de internet
            
        document = f"El usuario dijo: {user_text} | JARVIS respondió: {jarvis_text}"
        doc_id = str(uuid.uuid4())
        
        self.collection.add(
            documents=[document],
            ids=[doc_id]
        )

    def build_context_for_llm(self, current_user_prompt: str) -> list:
        """Construye el bloque de mensajes exacto que se enviará al LLM."""
        messages = []
        if self.system_prompt:
            messages.append(self.system_prompt)

        # --- 1. Búsqueda Semántica en Base de Datos Vectorial ---
        # Buscamos los 3 recuerdos más relevantes relacionados con lo que acabas de preguntar
        results = self.collection.query(
            query_texts=[current_user_prompt],
            n_results=3
        )
        
        retrieved_docs = results['documents'][0] if results['documents'] else []
        
        # Si encontró recuerdos, los inyectamos como una nota mental del sistema
        if retrieved_docs:
            contexto_pasado = "\n".join([f"- {doc}" for doc in retrieved_docs])
            nota_mental = (
                "NOTA MENTAL DEL SISTEMA (Recuerdos recuperados de la base de datos):\n"
                f"{contexto_pasado}\n"
                "Úsalos solo si son relevantes para responder a la petición actual del usuario."
            )
            messages.append({"role": "system", "content": nota_mental})

        # --- 2. Añadimos la plática reciente (Corto plazo) ---
        messages.extend(self.short_term_history)
        
        # --- 3. Añadimos la pregunta actual ---
        messages.append({"role": "user", "content": current_user_prompt})
        
        return messages