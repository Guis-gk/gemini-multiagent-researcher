# account_subagent.py
import json
from google import genai
from google.genai import types
from mock_data import ACCOUNTS

def lookup_account(customer_id: str, api_key: str) -> dict:
    """
    Subagente especialista en cuentas. Ejecuta un bucle agentivo interno 
    usando las herramientas asignadas antes de responder.
    """
    client = genai.Client(api_key=api_key)

    def get_account_details(customer_id: str) -> str:
        """
        Busca el registro de la cuenta de un cliente, incluyendo el estado del flag,
        restricciones de funciones e historial de la cuenta.
        """
        account = ACCOUNTS.get(customer_id)
        if account:
            return json.dumps(account)
        return json.dumps({
            "error": "account_not_found",
            "message": f"No se encontro ninguna cuenta para el ID: {customer_id}"
        })

    available_tools = {"get_account_details": get_account_details}
    prompt_usuario = f"Look up the account details for customer {customer_id}. Return the full account record including any flags and feature restrictions."

    try:
        config = types.GenerateContentConfig(
            system_instruction=(
                "You are an account investigation specialist. "
                "Use the get_account_details tool to look up customer accounts. "
                "Return only what the account record contains, do not infer "
                "or guess any values that are not explicitly in the record."
            ),
            tools=[get_account_details],
            temperature=0.0
        )

        chat = client.chats.create(model="gemini-2.5-flash", config=config)
        response = chat.send_message(prompt_usuario)

        # Bucle Agentivo: Resuelve las llamadas a funciones solicitadas por Gemini
        while response.function_calls:
            tool_results = []
            for call in response.function_calls:
                name = call.name
                args = call.args
                
                if name in available_tools:
                    output = available_tools[name](**args)
                    tool_results.append(
                        types.Part.from_function_response(
                            name=name,
                            response={"result": output}
                        )
                    )
            response = chat.send_message(tool_results)

        texto_final = response.text.strip()
        try:
            return {"status": "success", "data": json.loads(texto_final)}
        except json.JSONDecodeError:
            return {"status": "success", "data": {"raw_response": texto_final}}

    except Exception as e:
        return {
            "status": "failed",
            "message": f"Error en bucle de cuenta: {str(e)}"
        }