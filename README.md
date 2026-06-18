# Sistema Multi-Agente de Investigación (Gemini API)

Este proyecto implementa una arquitectura multi-agente asíncrona utilizando el SDK nativo de **Gemini** (`google-genai`) y Python. El sistema está diseñado para resolver de forma autónoma investigaciones de cuentas comprometidas o restringidas mediante el uso de *Function Calling* (llamada a herramientas).

## 🚀 Características
*   **Diseño Concurrente:** Utiliza `asyncio` para consultar subagentes de forma paralela, reduciendo los tiempos de respuesta.
*   **Function Calling Real:** Los subagentes tienen la autonomía de decidir cuándo invocar herramientas de Python para consultar bases de datos corporativas (`mock_data.py`).
*   **Paso de Síntesis Inteligente:** Un coordinador central unifica las respuestas parciales y redacta una resolución final clara y orientada al cliente.
*   **Mitigación de Cuotas:** Incluye un sistema de control de flujo asíncrono para respetar los límites de la API gratuita.

## 🛠️ Tecnologías Utilizadas
*   Python 3.14
*   Google GenAI SDK (`gemini-2.5-flash`)
*   Asyncio & Python Dotenv
