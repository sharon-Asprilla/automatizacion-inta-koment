import streamlit as st
import pandas as pd
import os
import pdfplumber
from services.claude_services import analizar_factura
from services.gemini_services import analizar_factura_gemini
from utils.excel_generador import generar_excel
from services.inta_services import enviar_a_inta

st.title(" Puente Contable Multi-IA → Inta")
st.subheader("Automatización de cuentas por pagar")

modelo_ia = st.radio("Selecciona el motor de IA", ["Claude (Anthropic)", "Gemini (Google)"])
api_key = st.text_input(f" Tu API Key de {modelo_ia}", type="password")
archivo = st.file_uploader(" Subir archivo de factura", type=["xlsx", "xls", "csv", "pdf"])

def leer_archivo(uploaded_file):
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    
    if ext in [".xlsx", ".xls"]:
        return pd.read_excel(uploaded_file, header=None)
    elif ext == ".csv":
        return pd.read_csv(uploaded_file, header=None)
    elif ext == ".pdf":
        texto = ""
        with pdfplumber.open(uploaded_file) as pdf:
            for pagina in pdf.pages:
                contenido = pagina.extract_text()
                if contenido:
                    texto += contenido + "\n"
        return pd.DataFrame([[texto]])  # ✅ una sola columna
    else:
        raise ValueError("❌ Tipo de documento no soportado. Usa Excel, CSV o PDF.")

if st.button("Procesar Factura"):
    if api_key and archivo:
        try:
            with st.spinner(f"Leyendo y analizando factura con {modelo_ia}..."):
                factura_df = leer_archivo(archivo)
                
                # Convertimos el contenido a texto para que Claude lo entienda mejor
                # El type varía según el navegador/SO, así que comprobamos extensión o tipo
                if archivo.name.lower().endswith('.pdf'):
                    datos_para_claude = factura_df.iloc[0, 0]
                else:
                    datos_para_claude = factura_df.to_csv(index=False)

                # Llamada dinámica según el modelo seleccionado
                if "Claude" in modelo_ia:
                    analisis_json = analizar_factura(api_key, datos_para_claude)
                else:
                    analisis_json = analizar_factura_gemini(api_key, datos_para_claude)
                
                excel_file_path = generar_excel(analisis_json)
            resultado = enviar_a_inta(excel_file_path)
            st.success(resultado)

            with open(excel_file_path, "rb") as f:
                st.download_button(
                    label="⬇️ Descargar archivo para Inta",
                    data=f,
                    file_name="factura_para_inta.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        except Exception as e:
            st.error(f"❌ Error al procesar la factura: {e}")
    else:
        st.error("Por favor ingresa tu API Key y sube un archivo.")
