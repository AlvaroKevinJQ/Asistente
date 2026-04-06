from abc import ABC, abstractmethod
from fractions import Fraction
import requests
import urllib.parse
import re

class Tool(ABC):
    """Interfaz abstracta para todas las herramientas (Principio de Inversión de Dependencias)."""
    @property
    @abstractmethod
    def pattern(self) -> str:
        """El patrón regex que activa esta herramienta."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Nombre legible de la herramienta."""
        pass

    @abstractmethod
    def execute(self, argument: str) -> str:
        pass

class ToolManager:
    """Gestor que orquestra todas las herramientas (Principio Open/Closed)."""
    def __init__(self):
        self._tools: list[Tool] = []

    def register_tool(self, tool: Tool):
        self._tools.append(tool)

    def find_tool_match(self, text: str):
        """Busca qué herramienta coincide con el texto y devuelve la herramienta y el argumento."""
        for tool in self._tools:
            match = re.search(tool.pattern, text)
            if match:
                return tool, match.group(1)
        return None, None

class CalculatorTool(Tool):
    """Calculadora avanzada que soporta aritmética básica y fracciones."""
    
    @property
    def pattern(self) -> str:
        return r"\[\[CALC:\s*(.*?)\s*\]\]"

    @property
    def name(self) -> str:
        return "Calculadora"

    def execute(self, expression: str) -> str:
        try:
            safe_dict = {
                "Fraction": Fraction,
                "abs": abs,
                "round": round,
                "float": float,
                "int": int
            }
            if "__" in expression or "import" in expression:
                return "Error: Expresión no permitida por razones de seguridad."

            resultado = eval(expression, {"__builtins__": None}, safe_dict)
            return str(resultado)
        except Exception as e:
            return f"Error en el cálculo: {str(e)}"

class WeatherTool(Tool):
    """Herramienta para consultar el clima actual en cualquier ciudad usando wttr.in."""
    
    @property
    def pattern(self) -> str:
        return r"\[\[WEATHER:\s*(.*?)\s*\]\]"

    @property
    def name(self) -> str:
        return "Consulta de Clima"

    # ¡CORRECCIÓN AQUÍ! Ahora está correctamente indentado dentro de la clase
    def execute(self, location: str) -> str:
        try:
            safe_location = urllib.parse.quote(location)
            url = f"https://wttr.in/{safe_location}?format=%C+%t+Viento:%w+Humedad:%h"
            
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.text
            return f"Error HTTP {response.status_code}: No se pudo obtener el clima."
        except Exception as e:
            return f"Error de conexión con wttr.in: {str(e)}"