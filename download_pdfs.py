import requests
import os
from pathlib import Path

# Crear directorio si no existe
data_dir = Path("data/raw")
data_dir.mkdir(parents=True, exist_ok=True)

# URLs y nombres de archivos
documentos = [
    {
        "url": "http://biblioteca.udgvirtual.udg.mx/jspui/bitstream/123456789/664/1/Informe%20mundial%20sobre%20la%20diabetes.pdf",
        "nombre": "diabetes_tipo_1_OMS.pdf",
        "descripcion": "Informe Mundial sobre Diabetes - OMS"
    },
    {
        "url": "https://semergen.es/files/docs/biblioteca/guias/2024/guiasClinicasDiabetes2024.pdf",
        "nombre": "diabetes_tipo_2_SEMERGEN.pdf",
        "descripcion": "Guías Clínicas Diabetes Tipo 2 - SEMERGEN 2024"
    }
]

print("Iniciando descarga de 2 documentos PDF sobre diabetes...\n")

for doc in documentos:
    try:
        print(f"Descargando: {doc['descripcion']}")
        print(f"URL: {doc['url']}")

        # Descargar archivo con headers apropiados
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(doc['url'], timeout=30, allow_redirects=True, headers=headers)
        response.raise_for_status()

        # Guardar archivo
        filepath = data_dir / doc['nombre']
        with open(filepath, 'wb') as f:
            f.write(response.content)

        # Verificar tamaño
        file_size = os.path.getsize(filepath) / (1024 * 1024)  # MB
        print(f"[OK] Descargado exitosamente: {doc['nombre']} ({file_size:.2f} MB)\n")

    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Error al descargar {doc['nombre']}: {str(e)}\n")
    except Exception as e:
        print(f"[ERROR] Error inesperado con {doc['nombre']}: {str(e)}\n")

print("Proceso de descarga completado.")
print(f"\nArchivos guardados en: {data_dir.absolute()}")
