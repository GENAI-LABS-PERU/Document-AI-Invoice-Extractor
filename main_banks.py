import os
from google.cloud import documentai_v1 as documentai
from google.oauth2 import service_account

# Ruta a tu archivo JSON de clave de cuenta de servicio
# ¡ADVERTENCIA! No es seguro incluir esto directamente en el código en producción.
# Se prefiere usar la variable de entorno GOOGLE_APPLICATION_CREDENTIALS o las ADC.
KEY_FILE_PATH = "/mnt/projects/document_ai_invoices/service-account.json"

def process_document_with_explicit_credentials(
    project_id: str,
    location: str,
    processor_id: str,
    file_path: str,
    mime_type: str,
    key_file: str,
) -> documentai.Document:
    
    # Cargar credenciales desde el archivo de clave de cuenta de servicio
    credentials = service_account.Credentials.from_service_account_file(key_file)

    # Inicializar el cliente de Document AI con las credenciales explícitas
    client = documentai.DocumentProcessorServiceClient(credentials=credentials)

    processor_name = client.processor_path(project_id, location, processor_id)

    with open(file_path, "rb") as image:
        image_content = image.read()

    raw_document = documentai.RawDocument(content=image_content, mime_type=mime_type)
    #request = documentai.ProcessRequest(name=processor_name, raw_document=raw_document)

    # Habilitar modo imageless para documentos con más de 15 páginas

    
    request = documentai.ProcessRequest(
        name=processor_name, 
        raw_document=raw_document,
        imageless_mode=True
    )


    print(f"Enviando documento para procesamiento a {processor_name}...")
    result = client.process_document(request=request)
    print("Procesamiento completado.")

    document = result.document
    print(f"Texto completo del documento:\n{document.text}...")

    print(document.document_layout)

    if document.entities:
        print("\nEntidades extraídas:")
        for entity in document.entities:
            if entity.type_ and entity.mention_text:
                print(f"  Tipo: {entity.type_}, Valor: {entity.mention_text}")
    return document

if __name__ == "__main__":
    YOUR_PROJECT_ID = "391642024293"
    YOUR_LOCATION = "us"
    YOUR_PROCESSOR_ID = "ebaa429ea91cedcd"
    YOUR_FILE_PATH = "/mnt/projects/document_ai_invoices/data/EECC_Oct2025_018.pdf" # Reemplaza con la ruta a tu archivo
    YOUR_MIME_TYPE = "application/pdf"

    # Define la ruta a tu archivo JSON de clave de cuenta de servicio
    # ¡IMPORTANTE! Reemplaza esto con la ruta real de tu clave JSON.
    # Si estás en producción, considera alternativas más seguras como las ADC o el metadata server.
    SERVICE_ACCOUNT_KEY_FILE = "/mnt/projects/document_ai_invoices/service-account.json"

    if not os.path.exists(YOUR_FILE_PATH):
        print(f"Error: El archivo '{YOUR_FILE_PATH}' no se encontró.")
    elif not os.path.exists(SERVICE_ACCOUNT_KEY_FILE):
        print(f"Error: El archivo de clave de cuenta de servicio '{SERVICE_ACCOUNT_KEY_FILE}' no se encontró.")
        print("Asegúrate de descargar una clave JSON para tu cuenta de servicio y actualizar la variable SERVICE_ACCOUNT_KEY_FILE.")
    else:
        try:
            processed_doc = process_document_with_explicit_credentials(
                YOUR_PROJECT_ID,
                YOUR_LOCATION,
                YOUR_PROCESSOR_ID,
                YOUR_FILE_PATH,
                YOUR_MIME_TYPE,
                SERVICE_ACCOUNT_KEY_FILE,
            )
        except Exception as e:
            print(f"Ocurrió un error durante el procesamiento: {e}")

