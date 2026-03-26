import google.generativeai as genai
import json

def analizar_factura_gemini(api_key, datos_factura):
    genai.configure(api_key=api_key)
    # Usamos gemini-1.5-flash por ser rápido y eficiente para extracción de datos
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    Analiza la siguiente información de una factura y extrae los datos necesarios para un sistema contable (Inta).
    Devuelve EXCLUSIVAMENTE un objeto JSON con los campos: 
    fecha, proveedor, nit_proveedor, numero_factura, base_imponible, iva, total.
    Si no encuentras un dato, pon null.
    
    Datos de la factura:
    {datos_factura}
    """

    response = model.generate_content(prompt)
    texto_respuesta = response.text
    
    # Limpiar posible markdown de la respuesta
    if "```json" in texto_respuesta:
        texto_respuesta = texto_respuesta.split("```json")[1].split("```")[0].strip()
    elif "```" in texto_respuesta:
        texto_respuesta = texto_respuesta.split("```")[1].split("```")[0].strip()

    try:
        # Gemini a veces devuelve texto antes/después del JSON, intentamos parsear la parte limpia
        return json.loads(texto_respuesta)
    except Exception as e:
        raise Exception(f"Gemini no devolvió un JSON válido. Error: {str(e)}. Respuesta: {texto_respuesta}")