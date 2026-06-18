# main.py
import asyncio
import os
from dotenv import load_dotenv
from coordinator import investigate_flagged_account

# Carga la GEMINI_API_KEY desde tu archivo .env local
load_dotenv()

async def main():
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ Error: No se encontro la variable GEMINI_API_KEY en tu archivo .env")
        return

    print("\n" + "=" * 50)
    print("  SISTEMA MULTI-AGENTE DE INVESTIGACIÓN (GEMINI)")
    print("=" * 50 + "\n")

    # CASO DE PRUEBA 1: Ambos subagentes encuentran los datos (Camino Feliz)
    print("TEST CASE 1: Cliente restringido con datos completos")
    print("-" * 50)
    result_1 = await investigate_flagged_account(
        customer_id="CUST-4492",
        flag_reason="payment_dispute",
        api_key=api_key
    )
    print("\n--- REPORTE FINAL GENERADO POR SÍNTESIS ---")
    print(result_1)

    print("\n" + "=" * 50 + "\n")

    # ⏳ CONTROL DE CUOTA CRÍTICO
    print("⏱️  Esperando 60 segundos exactos para limpiar el limite por minuto (RPM) de Gemini...")
    await asyncio.sleep(60)
    print("🚀 Reanudando ejecucion de forma segura...\n")

    # CASO DE PRUEBA 2: El cliente existe pero no tiene restricciones activas
    print("TEST CASE 2: Cliente activo sin restricciones")
    print("-" * 50)
    result_2 = await investigate_flagged_account(
        customer_id="CUST-2201",
        flag_reason="payment_dispute",
        api_key=api_key
    )
    print("\n--- REPORTE FINAL GENERADO POR SÍNTESIS ---")
    print(result_2)

if __name__ == "__main__":
    asyncio.run(main())