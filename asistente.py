import ollama
import sys
import os
from tools import ToolManager, CalculatorTool, WeatherTool, InternetSearchTool
from memory import VectorMemoryManager

MODELO = 'gemma4'

# =================================================================
# 🛠️ INICIALIZACIÓN DE HERRAMIENTAS
# =================================================================
tool_manager = ToolManager()
tool_manager.register_tool(CalculatorTool())
tool_manager.register_tool(WeatherTool())
tool_manager.register_tool(InternetSearchTool())

# =================================================================
# 🧠 INICIALIZACIÓN DE LA BASE DE DATOS VECTORIAL
# =================================================================
memory_manager = VectorMemoryManager(db_path="./jarvis_vectordb", short_term_limit=4)

# =================================================================
# 📜 CARGA DEL SYSTEM PROMPT DESDE ARCHIVO EXTERNO
# =================================================================
def cargar_prompt():
    prompt_path = "prompt.txt"
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        print("⚠️ Advertencia: No se encontró 'prompt.txt'. Usando prompt por defecto.")
        return "Eres JARVIS, un asistente conciso. Responde siempre de forma breve y directa."

SYSTEM_PROMPT = cargar_prompt()
memory_manager.set_system_prompt(SYSTEM_PROMPT)

def main():
    print(f"🤖 Sistema J.A.R.V.I.S. iniciado.")
    print(f"🧠 Matriz lógica principal: {MODELO}")
    print(f"🧬 Subsistema de Embeddings (ChromaDB): Activo")
    print(f"🛡️ Privacidad: Prompt externo cargado exitosamente.")
    print("ESCRIBE 'salir' PARA TERMINAR.\n" + "-"*40)

    while True:
        try:
            prompt_usuario = input("\n🧑‍💻 Tú: ")
            
            if prompt_usuario.lower() in ['salir', 'exit', 'quit']:
                print("Apagando servidores periféricos. Buen día, Señor.")
                break
                
            if not prompt_usuario.strip():
                continue

            # 1. Recuperar contexto híbrido
            contexto_actual = memory_manager.build_context_for_llm(prompt_usuario)
            
            # =================================================================
            # 🌊 STREAMING INTERCEPTOR (Detecta herramientas en tiempo real)
            # =================================================================
            respuesta_agente = ""
            es_comando = None
            stream_inicial = ollama.chat(model=MODELO, messages=contexto_actual, stream=True)
            
            for chunk in stream_inicial:
                pedacito = chunk['message']['content']
                respuesta_agente += pedacito
                texto_limpio = respuesta_agente.strip()
                
                if es_comando is None:
                    if len(texto_limpio) >= 2:
                        if texto_limpio.startswith("[["):
                            es_comando = True
                        else:
                            es_comando = False
                            print("🤖 JARVIS: " + respuesta_agente, end="", flush=True)
                else:
                    if not es_comando:
                        print(pedacito, end="", flush=True)

            if es_comando is False:
                print()
            
            if es_comando is None:
                print(f"🤖 JARVIS: {respuesta_agente}")
                es_comando = False
            
            # =================================================================
            # ⚙️ EJECUCIÓN DE HERRAMIENTAS Y SEGURIDAD
            # =================================================================
            datos_contaminados = False # Bandera de seguridad para ChromaDB
            tool, argument = tool_manager.find_tool_match(respuesta_agente)
            
            if tool:
                # Si usa internet, levantamos la bandera para no guardar basura en la memoria
                if tool.name == "Búsqueda en Internet":
                    datos_contaminados = True
                    
                print(f"⚙️ JARVIS está usando: [{tool.name}]")
                resultado_herramienta = tool.execute(argument)
                
                contexto_actual.append({"role": "assistant", "content": respuesta_agente})
                contexto_actual.append({"role": "user", "content": f"RESULTADO DE {tool.name.upper()}: {resultado_herramienta}. Ahora, informa al usuario con tu personalidad habitual."})
                
                print("🤖 JARVIS: ", end="", flush=True)
                nueva_respuesta = ""
                stream_final = ollama.chat(model=MODELO, messages=contexto_actual, stream=True)
                
                for chunk in stream_final:
                    pedacito = chunk['message']['content']
                    print(pedacito, end="", flush=True)
                    nueva_respuesta += pedacito
                
                print() 
                respuesta_agente = nueva_respuesta
                
            elif es_comando is True and not tool:
                print(f"🤖 JARVIS (Error de sintaxis interna): {respuesta_agente.strip()}")

            # 2. Guardamos la interacción. Si usó internet, skip_long_term = True
            memory_manager.save_interaction(prompt_usuario, respuesta_agente, skip_long_term=datos_contaminados)
            
        except KeyboardInterrupt:
            print("\n\n⚠️ Protocolos suspendidos manualmente (Ctrl+C). ¡Adiós!")
            sys.exit()
        except Exception as e:
            print(f"\n\n❌ ERROR CRÍTICO: {e}")
            break

if __name__ == "__main__":
    main()