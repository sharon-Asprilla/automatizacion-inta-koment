import pandas as pd

def generar_excel(analisis_dict, filename="factura_para_inta.xlsx"):
    # Convertimos el diccionario de Claude en un DataFrame
    # Si es un solo registro, lo ponemos en una lista
    if isinstance(analisis_dict, dict):
        df_final = pd.DataFrame([analisis_dict])
    else:
        df_final = pd.DataFrame(analisis_dict)
    
    # Guardar usando pandas que es más directo para estructuras de tabla
    df_final.to_excel(filename, index=False)
    
    return filename
