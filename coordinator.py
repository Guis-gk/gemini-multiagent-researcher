# coordinator.py
import json
import asyncio
from google import genai
from account_subagent import lookup_account
from policy_subagent import lookup_policies

async def run_account_subagent_async(customer_id: str, api_key: str) -> dict:
    return await asyncio.to_thread(lookup_account, customer_id, api_key)

async def run_policy_subagent_async(flag_type: str, api_key: str) -> dict:
    return await asyncio.to_thread(lookup_policies, flag_type, api_key)

async def investigate_flagged_account(customer_id: str, flag_reason: str, api_key: str) -> str:
    """
    Orquesta la investigación corriendo los subagentes en paralelo,
    manejando fallos parciales y consolidando el reporte final.
    """
    print(f"\n[Coordinador]: Iniciando investigacion paralela para cliente {customer_id}...")
    print(f"[Coordinador]: Buscando cuenta y politicas de '{flag_reason}' simultaneamente...")

    # Ejecución concurrente inyectando las llaves correspondientes a los hilos
    account_result, policy_result = await asyncio.gather(
        run_account_subagent_async(customer_id, api_key),
        run_policy_subagent_async(flag_reason, api_key)
    )

    print(f"[Coordinador]: Resultado Cuenta -> {account_result['status']}")
    print(f"[Coordinador]: Resultado Politica -> {policy_result['status']}")

    account_ok = account_result["status"] == "success"
    policy_ok = policy_result["status"] == "success"

    if not account_ok and not policy_ok:
        return "La investigacion no pudo completarse debido a un error critico en ambos subagentes."

    # Construcción del contexto unificado
    synthesis_input = {
        "investigation_subject": {
            "customer_id": customer_id,
            "flag_reason": flag_reason
        },
        "account_data": account_result["data"] if account_ok else None,
        "policy_data": policy_result["data"] if policy_ok else None,
        "coverage_notes": []
    }

    if not account_ok:
        synthesis_input["coverage_notes"].append({
            "source": "account_lookup",
            "message": account_result.get("message")
        })

    if not policy_ok:
        synthesis_input["coverage_notes"].append({
            "source": "policy_lookup",
            "message": policy_result.get("message")
        })

    print("[Coordinador]: Ejecutando paso de sintesis final...")

    client = genai.Client(api_key=api_key)
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        config={
            "system_instruction": (
                "You are a professional customer support synthesis agent. "
                "You receive structured data from specialized lookup agents and write a clear, "
                "honest, and grounded response for the customer.\n\n"
                "Requirements:\n"
                "- Reference specific dates, triggers, and active feature restrictions from the data.\n"
                "- Explicitly cite the exact policy_url when explaining rights or conditions.\n"
                "- If coverage_notes contains entries, do not hide it. Acknowledge the data gap honestly.\n"
                "- Do not speculate outside the provided data structure."
            ),
            "temperature": 0.2
        },
        contents=(
            "A customer wants to understand their flagged account state. "
            f"Synthesize a final direct response based on this structured research:\n\n"
            f"{json.dumps(synthesis_input, indent=2)}"
        )
    )

    return response.text