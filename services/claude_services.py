import requests
import json

def analizar_factura(api_key, datos_factura):
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    
    prompt = f"""
    Analiza la siguiente información de una factura y extrae los datos necesarios para un sistema contable (Inta).
    Devuelve EXCLUSIVAMENTE un objeto JSON con los campos: 
    fecha, proveedor, nit_proveedor, numero_factura, base_imponible, iva, total.
    Si no encuentras un dato, pon null.
    
    Datos de la factura:
    {datos_factura}
    """

    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers=headers,
        json={
            "model": "claude-3-opus-20240229",
            "max_tokens": 2048,
            "messages": [{
                "role": "user",
                "content": prompt
            }]
        }
    )

    if response.status_code != 200:
        raise Exception(f"Error API Claude: {response.text}")

    texto_respuesta = response.json()["content"][0]["text"]
    
    # Limpiar posible markdown de la respuesta
    if "```json" in texto_respuesta:
        texto_respuesta = texto_respuesta.split("```json")[1].split("```")[0].strip()
    elif "```" in texto_respuesta:
        texto_respuesta = texto_respuesta.split("```")[1].split("```")[0].strip()

    try:
        return json.loads(texto_respuesta)
    except:
        raise Exception("Claude no devolvió un JSON válido: " + texto_respuesta)
