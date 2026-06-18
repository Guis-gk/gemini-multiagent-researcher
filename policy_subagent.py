# policy_subagent.py
import json
from google import genai
from google.genai import types
from mock_data import POLICIES

def lookup_policies(flag_type: str, api_key: str) -> dict:
    """
    Subagente especialista en políticas corporativas. Corre un bucle autónomo
    de Function Calling independiente.
    """
    client = genai.Client(api_key=api_key)

    def get_policies(flag_type: str) -> str:
        """
        Busca las políticas de cumplimiento corporativo que se aplican a un tipo específico de flag.
        """
        policy = POLICIES.get(flag_type)
        if policy:
            return json.dumps(policy)
        return json.dumps({
            "error": "policy_not_found",
            "message": f"No se encontro ninguna politica para el flag: {flag_type}"
        })

    available_tools = {"get_policies": get_policies}
    prompt_usuario = f"Find the policies that apply to a '{flag_type}' account flag. Return the customer rights, appeal process, and conditions for flag removal."

    try:
        config = types.GenerateContentConfig(
            system_instruction=(
                "You are a corporate policy research specialist. "
                "Use the get_policies tool to look up applicable corporate policies. "
                "Always ensure the exact policy_url is fetched and preserved. Do not alter text."
            ),
            tools=[get_policies],
            temperature=0.0
        )

        chat = client.chats.create(model="gemini-2.5-flash", config=config)
        response = chat.send_message(prompt_usuario)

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
            "message": f"Error en bucle de políticas: {str(e)}"
        }