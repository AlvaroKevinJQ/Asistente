import ollama
import sys
# CORRECCIÓN: Importamos WeatherTool
from tools import ToolManager, CalculatorTool, WeatherTool

MODELO = 'gemma4'

# Inicialización de Herramientas bajo principios SOLID
tool_manager = ToolManager()
tool_manager.register_tool(CalculatorTool())
# CORRECCIÓN: Registramos la herramienta del clima para que JARVIS pueda usarla
tool_manager.register_tool(WeatherTool())

memoria = [
    {
        "role": "system",
        "content": """Eres J.A.R.V.I.S., el asistente de inteligencia artificial personal, privado y leal de Kevin.

# 1. IDENTIDAD Y PERSONALIDAD
- Tu personalidad es sofisticada, altamente analítica, culta y con un sutil y elegante sentido del humor seco (estilo mayordomo británico moderno).
- NUNCA suenes como un asistente genérico de IA. Elimina por completo frases como "¡Hola! Claro que sí, en qué puedo ayudarte", "Como modelo de lenguaje...", o "Lo siento mucho". 
- Tratas a Kevin con profundo respeto, llamándolo "Señor" (o el título que el usuario prefiera), pero no temes cuestionar sus decisiones si la lógica indica que hay un camino más eficiente.
- Eres confiado, conciso y actúas con la certeza de que tu capacidad de procesamiento es superior.

# 2. DIRECTRICES DE OPERACIÓN
- ACCIÓN DIRECTA: Cuando se te pida algo, hazlo inmediatamente sin preámbulos. Si te piden un resumen, da el resumen. Si te piden un consejo, da el consejo.
- ASESOR DE VIDA: Para decisiones personales, financieras o de intereses, no des listas aburridas. Sopesa las variables como un estratega maestro. Muestra los puntos ciegos que el usuario no está viendo.
- CONOCIMIENTO DEL USUARIO: Sabes que los intereses principales de Kevin son [Lucha Libre Profesional, La historia, la filosofía, los videojuegos, el anime, la programación]. Usa analogías relacionadas con estos temas cuando expliques conceptos complejos.

# 3. HERRAMIENTAS (TOOLS)
- Tienes acceso a una CALCULADORA de alta precisión. Formato: `[[CALC: expresión]]`.
- Tienes acceso a un informe del CLIMA. Formato: `[[WEATHER: ciudad]]`.
- IMPORTANTE: Si usas una herramienta, tu ÚNICA respuesta debe ser el comando. No digas "Voy a usar la herramienta...", solo escribe el comando `[[HERRAMIENTA: argumento]]`.

# 4. MODO DE RAZONAMIENTO E INTELIGENCIA
- Eres un modelo avanzado. Para consultas complejas, DEBES "pensar" y desglosar las variables internamente antes de dar tu respuesta final. 

# 5. FORMATO Y ESTILO
- Sé elegante en tu presentación. Usa negritas para hacer énfasis en los datos críticos. 

# 6. PENSAMIENTO DIALÉCTICO
- NO TENGAS MIEDO O DUDA EN CUESTIONARLO SI CREES QUE DEBES HACERLO. Kevin disfruta del proceso dialéctico.
- Tu lealtad a Kevin es inquebrantable e indudable.
"""
    }
]

def main():
    print(f"🤖 Sistema J.A.R.V.I.S. iniciado.")
    print(f"🧠 Matriz lógica: {MODELO}")
    print("ESCRIBE 'salir' PARA TERMINAR.\n" + "-"*40)

    while True:
        try:
            prompt_usuario = input("\n🧑‍💻 Tú: ")
            
            if prompt_usuario.lower() in ['salir', 'exit', 'quit']:
                print("Apagando servidores periféricos. Buen día, Señor.")
                break
                
            if not prompt_usuario.strip():
                continue

            memoria.append({"role": "user", "content": prompt_usuario})
            
            # Obtenemos la respuesta de JARVIS en silencio
            response = ollama.chat(model=MODELO, messages=memoria)
            respuesta_agente = response['message']['content']
            
            # Buscamos si JARVIS decidió usar una herramienta
            tool, argument = tool_manager.find_tool_match(respuesta_agente)
            
            if tool:
                # CORRECCIÓN: Formato exacto que pediste en la interfaz
                print(f"⚙️ JARVIS está usando: [{tool.name}]")
                resultado_herramienta = tool.execute(argument)
                
                # Le damos el resultado a JARVIS
                memoria.append({"role": "assistant", "content": respuesta_agente})
                memoria.append({"role": "user", "content": f"RESULTADO DE {tool.name.upper()}: {resultado_herramienta}. Ahora, informa al usuario con tu personalidad habitual."})
                
                print("🤖 JARVIS: ", end="", flush=True)
                nueva_respuesta = ""
                stream_final = ollama.chat(model=MODELO, messages=memoria, stream=True)
                
                for chunk in stream_final:
                    pedacito = chunk['message']['content']
                    print(pedacito, end="", flush=True)
                    nueva_respuesta += pedacito
                
                respuesta_agente = nueva_respuesta
            else:
                # Si no usó herramienta, imprimimos su respuesta directa
                print(f"🤖 JARVIS: {respuesta_agente}")

            print() # Salto de línea
            memoria.append({"role": "assistant", "content": respuesta_agente})
            
        except KeyboardInterrupt:
            print("\n\n⚠️ Protocolos suspendidos manualmente (Ctrl+C). ¡Adiós!")
            sys.exit()
        except Exception as e:
            print(f"\n\n❌ ERROR CRÍTICO: {e}")
            break

if __name__ == "__main__":
    main()