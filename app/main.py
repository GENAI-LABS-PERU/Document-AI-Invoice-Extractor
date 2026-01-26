from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from google import genai
from google.genai import types
import os
import json
from google.oauth2 import service_account
import tempfile
from typing import Optional
import uvicorn
from dotenv import load_dotenv
load_dotenv()
# Load environment variables from .env file

app = FastAPI(
    title="Document AI Invoice Extractor",
    description="API para extraer información de facturas usando Google GenAI",
    version="1.0.0"
)

def get_genai_client():
    """Crear cliente GenAI con autenticación por service account"""
    try:
        # Cargar credenciales desde el archivo JSON
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "/app/credentials/service-account.json")
        with open(credentials_path) as f:
            service_account_info = json.load(f)

        credentials = service_account.Credentials.from_service_account_info(
            service_account_info,
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )

        project_id = service_account_info.get("project_id")

        client = genai.Client(
            vertexai=True,
            credentials=credentials,
            project=project_id,
            location="us-central1"
        )
        return client
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al conectar con GenAI: {str(e)}")

def extract_invoice_data(data: bytes,file_type: str) -> dict:
    """Extraer datos de la factura usando GenAI"""
    client = get_genai_client()

    msg1_document1 = types.Part.from_bytes(
        data=data,
        mime_type=file_type,
    )
    
    msg1_text1 = types.Part.from_text(text="""Extrai los valores de la factura en un formato json con los valores 
    l10n_latam_invoice_document_type:
      * 01: Factura electrónica
      * 03: Boleta de venta electrónica
      * 08: Nota de débito electrónica
      * 07: Nota de crédito electrónica
      * 02: Nota de crédito electrónica
    name (String): Número de factura
    date_invoice (String): Fecha de emisión
    date_invoice_due (String): Fecha de vencimiento
    amount_total (Float): Importe total
    amount_untaxed (Float): Importe sin impuestos
    amount_free (Float): Gratuitos
    amount_exempt (Float): Exonerados
    amount_inaffected (Float): Inafectos
    amount_tax (Float): Importe de impuestos
    discount_amount (Float): Importe de descuento
    currency_id (String): Moneda de la factura (formato ISO 4217)
    currency_rate (Float): Tipo de cambio utilizado
    partner_id:
      name (String): Nombre del cliente
      vat (String): RUC del cliente
      street (String): Dirección del cliente
      city (String): Ciudad del cliente
      zip (String): Código postal del cliente
      country_id:
        code (String): Código de país del cliente (formato ISO 3166-1 alpha-2)
    supplier_id:
      name (String): Nombre de la empresa emisora
      vat (String): RUC de la empresa emisora
      street (String): Dirección de la empresa emisora
      city (String): Ciudad de la empresa emisora
      zip (String): Código postal de la empresa emisora
      country_id:
        code (String): Código de país de la empresa emisora (formato ISO 3166-1 alpha-2)
    invoice_line_ids:
      - product_id:
          ID (String): código o referencia del producto
          name (String): Descripción del producto o servicio
          serial_number (String): Número de serie del producto
        quantity (Float): Cantidad
        price_unit (Float): Precio unitario
        price_subtotal (Float): Subtotal línea (sin impuestos)
        tax_ids:
          - name (String): Nombre del impuesto
            amount (Float): Porcentaje del impuesto
    terms_and_conditions (String): Términos y condiciones de la factura
    detraccion:
      percentage (Float): Porcentaje de detracción
      amount (Float): Monto de detracción
      account_number (String): Número de cuenta para detracciones
      bank_name (String): Nombre del banco""")

    model = "gemini-2.5-flash"
    contents = [
        types.Content(
            role="user",
            parts=[msg1_document1, msg1_text1]
        ),
    ]

    generate_content_config = types.GenerateContentConfig(
        temperature=1,
        top_p=0.95,
        seed=0,
        max_output_tokens=65535,
        response_mime_type="application/json",
        safety_settings=[
            types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
            types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
            types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
            types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
        ]
    )

    # Collect all chunks and parse as JSON
    response_text = ""
    usage_info = None
    
    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        if chunk.text:
            response_text += chunk.text
        if hasattr(chunk, 'usage_metadata'):
            usage_info = chunk.usage_metadata

    # Parse the response as JSON
    try:
        result_json = json.loads(response_text)
        
        # Add usage information
        if usage_info:
            input_tokens = usage_info.prompt_token_count
            output_tokens = usage_info.candidates_token_count
            total_tokens = usage_info.total_token_count
            
            input_cost = (input_tokens / 1_000_000) * 0.075
            output_cost = (output_tokens / 1_000_000) * 0.30
            total_cost = input_cost + output_cost
            
            result_json["_metadata"] = {
                "token_usage": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": total_tokens
                },
                "cost_breakdown": {
                    "input_cost": round(input_cost, 6),
                    "output_cost": round(output_cost, 6),
                    "total_cost": round(total_cost, 6)
                }
            }
        
        return result_json
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Error: La respuesta no es un JSON válido")

@app.get("/")
async def root():
    return {"message": "Document AI Invoice Extractor API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "document-ai-invoices"}

@app.post("/extract-invoice")
async def extract_invoice(file: UploadFile = File(...)):
    """
    Extraer información de una factura en formato PDF
    """
    if file.content_type not in ["application/pdf", "image/png", "image/jpeg", "image/gif", "image/webp", "image/bmp"]:
        raise HTTPException(
            status_code=400, 
            detail="Solo se permiten archivos PDF e imágenes (PNG, JPEG, GIF, WEBP, BMP)."
        )
    
    try:
        # Leer el contenido del archivo
        data = await file.read()
        
        # Extraer información de la factura
        result = extract_invoice_data(data,file.content_type)
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error procesando la factura: {str(e)}"
        )

if __name__ == "__main__":
    
    uvicorn.run(app, host="0.0.0.0", port=8000)