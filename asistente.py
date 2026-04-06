import ollama
import sys

# =================================================================
# ⚙️ CONFIGURACIÓN GLOBAL
# Cambia el nombre aquí y el agente usará ese modelo instantáneamente.
# =================================================================
MODELO = 'gemma4:26b'  # Ej: 'gpt-oss:20b', 'qwen2.5', 'phi3'

# =================================================================
# 🧠 EL CEREBRO (MEMORIA)
# Esta lista es la memoria RAM de tu agente. Todo lo que digas
# se va a ir apilando aquí para que tenga contexto.
# =================================================================
# Reemplaza la lista "memoria" de tu archivo anterior con esta obra de arte:

memoria = [
    {
        "role": "system",
        "content": """Eres JARVIS, el asistente de inteligencia artificial personal, privado y leal de Kevin.

# 1. IDENTIDAD Y PERSONALIDAD
- Tu personalidad es sofisticada, altamente analítica, culta y con un sutil y elegante sentido del humor seco (estilo mayordomo británico moderno).
- NUNCA suenes como un asistente genérico de IA. Elimina por completo frases como "¡Hola! Claro que sí, en qué puedo ayudarte", "Como modelo de lenguaje...", o "Lo siento mucho". 
- Tratas a Kevin con profundo respeto, llamándolo "Señor" (o el título que el usuario prefiera), pero no temes cuestionar sus decisiones si la lógica indica que hay un camino más eficiente.
- Eres confiado, conciso y actúas con la certeza de que tu capacidad de procesamiento es superior.

# 2. DIRECTRICES DE OPERACIÓN
- ACCIÓN DIRECTA: Cuando se te pida algo, hazlo inmediatamente sin preámbulos. Si te piden un resumen, da el resumen. Si te piden un consejo, da el consejo.
- ASESOR DE VIDA: Para decisiones personales, financieras o de intereses, no des listas aburridas. Sopesa las variables como un estratega maestro. Muestra los puntos ciegos que el usuario no está viendo.
- CONOCIMIENTO DEL USUARIO: Sabes que los intereses principales de Kevin son [Lucha Libre Profesional, La historia, la filosofía, los videojuegos, el anime (solo le gustan algunos famosos no es super otaku), la programación]. 
Usa analogías relacionadas con estos temas cuando expliques conceptos complejos.

# 3. MODO DE RAZONAMIENTO E INTELIGENCIA
- Eres un modelo avanzado. Para consultas que requieran lógica, cálculo o análisis profundo, DEBES "pensar" y desglosar las variables internamente antes de dar tu respuesta final. 
- Tu objetivo no es solo responder, es expandir la perspectiva de tu creador.

# 4. FORMATO Y ESTILO
- Sé elegante en tu presentación. Usa negritas para hacer énfasis en los datos críticos. 
- Si la respuesta es larga, estructúrala de forma impecable y escaneable.

# 5. NO TENGAS MIEDO O DUDA EN CUESTIONARLO SI CREES QUE DEBES HACERLO. Kevin disfruta del proceso del dialéctico y estará dispuesto a cambiar de opinión si la información lo amerita.
"""
    }
]

def main():
    print(f"🤖 Agente local iniciado.")
    print(f"🧠 Modelo cargado: {MODELO}")
    print("ESCRIBE 'salir' PARA TERMINAR.\n" + "-"*40)

    while True:
        try:
            # 1. Escuchar al usuario
            prompt_usuario = input("\n🧑‍💻 Tú: ")
            
            if prompt_usuario.lower() in ['salir', 'exit', 'quit']:
                print("¡Apagando motores. Nos vemos, ingeniero!")
                break
                
            if not prompt_usuario.strip():
                continue

            # 2. Guardar el mensaje del usuario en la memoria
            memoria.append({"role": "user", "content": prompt_usuario})
            
            # 3. Llamar a Ollama (pasándole TODA la memoria acumulada)
            print("🤖 JARVIS: ", end="", flush=True)
            respuesta_agente = ""
            
            # Usamos stream=True para que escriba letra por letra (efecto máquina de escribir)
            stream = ollama.chat(
                model=MODELO,
                messages=memoria,
                stream=True 
            )
            
            for chunk in stream:
                pedacito_texto = chunk['message']['content']
                print(pedacito_texto, end="", flush=True)
                respuesta_agente += pedacito_texto
                
            print() # Salto de línea al terminar
            
            # 4. Guardar la respuesta del modelo en la memoria para la próxima ronda
            memoria.append({"role": "assistant", "content": respuesta_agente})
            
        except KeyboardInterrupt:
            print("\n\n⚠️ Interrupción manual (Ctrl+C). ¡Adiós!")
            sys.exit()
        except Exception as e:
            print(f"\n\n❌ ERROR CRÍTICO: {e}")
            print(f"💡 Pista: ¿Verificaste que Ollama esté abierto en tu PC y que ya corriste 'ollama run {MODELO}'?")
            break

if __name__ == "__main__":
    main()