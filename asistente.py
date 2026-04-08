import ollama
import sys
import os
from tools import ToolManager, CalculatorTool, WeatherTool, InternetSearchTool
from memory import VectorMemoryManager
from audio import AudioInterceptor

MODELO = 'gemma4'

# =================================================================
# 🛠️ INICIALIZACIÓN DE SUBSISTEMAS
# =================================================================
tool_manager = ToolManager()
tool_manager.register_tool(CalculatorTool())
tool_manager.register_tool(WeatherTool())
tool_manager.register_tool(InternetSearchTool())

memory_manager = VectorMemoryManager(db_path="./jarvis_vectordb", short_term_limit=4)
audio_interceptor = AudioInterceptor()

def cargar_prompt():
    prompt_path = "prompt.txt"
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()
    return "Eres JARVIS, un asistente conciso y educado."

SYSTEM_PROMPT = cargar_prompt()
memory_manager.set_system_prompt(SYSTEM_PROMPT)

def main():
    print(f"🤖 Sistema J.A.R.V.I.S. Online.")
    print(f"🧠 Cerebro: {MODELO} | 👂 Oídos: Whisper Base")
    print("-" * 40)

    while True:
        try:
            print("\n" + "="*40)
            print("📝 Escribe texto o 🎙️ Presiona ENTER vacío para iniciar el micrófono.")
            prompt_input = input("🧑‍💻 Tú: ")
            
            if prompt_input.lower() in ['salir', 'exit', 'quit']:
                break
                
            # --- INTERCEPCIÓN DE AUDIO ---
            if not prompt_input.strip():
                # Si el usuario no escribió, transcribimos la voz
                texto_voz = audio_interceptor.record_and_transcribe()
                
                if not texto_voz:
                    print("🤖 JARVIS: No logré captar su voz, Señor.")
                    continue
                
                print(f"🗣️ Entendí: \"{texto_voz}\"")
                prompt_input = texto_voz

            # 1. Recuperar contexto de memoria
            contexto_actual = memory_manager.build_context_for_llm(prompt_input)
            
            # 2. Generar respuesta (Streaming)
            print("🤖 JARVIS: ", end="", flush=True)
            respuesta_agente = ""
            es_comando = None
            
            stream = ollama.chat(model=MODELO, messages=contexto_actual, stream=True)
            
            for chunk in stream:
                pedacito = chunk['message']['content']
                respuesta_agente += pedacito
                
                # Lógica para detectar si es un comando [[TOOL]]
                if es_comando is None and len(respuesta_agente.strip()) >= 2:
                    es_comando = respuesta_agente.strip().startswith("[[")
                
                if es_comando is False:
                    print(pedacito, end="", flush=True)

            if es_comando is False: print()
            
            # 3. Procesar Herramientas si aplica
            datos_contaminados = False
            tool, argument = tool_manager.find_tool_match(respuesta_agente)
            
            if tool:
                if tool.name == "Búsqueda en Internet": datos_contaminados = True
                print(f"⚙️  Ejecutando: {tool.name}...")
                
                resultado = tool.execute(argument)
                
                # Feedback al modelo
                contexto_actual.append({"role": "assistant", "content": respuesta_agente})
                contexto_actual.append({"role": "user", "content": f"RESULTADO: {resultado}. Responde al usuario."})
                
                print("🤖 JARVIS: ", end="", flush=True)
                respuesta_agente = "" # Reset para guardar la versión final
                stream_final = ollama.chat(model=MODELO, messages=contexto_actual, stream=True)
                for chunk in stream_final:
                    p = chunk['message']['content']
                    print(p, end="", flush=True)
                    respuesta_agente += p
                print()

            # 4. Guardar en memoria
            memory_manager.save_interaction(prompt_input, respuesta_agente, skip_long_term=datos_contaminados)
            
        except KeyboardInterrupt:
            sys.exit()
        except Exception as e:
            print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    main()