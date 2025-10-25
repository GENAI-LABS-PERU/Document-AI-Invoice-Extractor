# 🧾 Document AI Invoice Extractor

API REST para extracción automática de datos de facturas usando Google GenAI.

## 🚀 Características

- ✅ Extracción automática de datos de facturas PDF
- 📊 Información detallada de costos y tokens utilizados
- 🔒 Autenticación segura con Google Cloud Service Account
- 🇵🇪 Optimizada para facturas peruanas (SUNAT)
- 📝 Documentación interactiva automática
- 🐳 Dockerizado para fácil despliegue

## 📋 Requisitos

- Python 3.12+
- Google Cloud Project con GenAI habilitado
- Service Account con permisos para GenAI
- Facturas en formato PDF

## ⚡ Inicio rápido

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd document_ai_invoices
```

### 2. Configurar entorno
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# o
.venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### 3. Configurar credenciales
```bash
# Crear archivo .env
GOOGLE_APPLICATION_CREDENTIALS=./path/to/service-account.json
```

### 4. Ejecutar
```bash
python app.py
# o
uvicorn app:app --reload
```

## 📖 Documentación

Una vez ejecutándose, la documentación está disponible en:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 API Endpoints

### GET `/health`
Health check del servicio.

### POST `/extract-invoice`
Extrae datos de una factura PDF.

**Parámetros:**
- `file`: Archivo PDF (multipart/form-data)

**Respuesta:**
```json
{
  "l10n_latam_invoice_document_type": "01",
  "name": "F001-00000123",
  "date_invoice": "2024-01-15",
  "amount_total": 1180.00,
  "currency_id": "PEN",
  "partner_id": {
    "name": "Cliente SAC",
    "vat": "20123456789"
  },
  "_metadata": {
    "token_usage": {...},
    "cost_breakdown": {...}
  }
}
```

## 💡 Ejemplos de uso

### cURL
```bash
curl -X POST "http://localhost:8000/extract-invoice" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@factura.pdf"
```

### Python
```python
import requests

with open('factura.pdf', 'rb') as f:
    files = {'file': ('factura.pdf', f, 'application/pdf')}
    response = requests.post(
        'http://localhost:8000/extract-invoice',
        files=files
    )
    
print(response.json())
```

### JavaScript
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('/extract-invoice', {
    method: 'POST',
    body: formData
});

const result = await response.json();
```

## 🐳 Docker

```bash
# Construir imagen
docker build -t invoice-extractor .

# Ejecutar contenedor
docker run -p 8000:8000 \
  -v ./credentials.json:/app/credentials/service-account.json:ro \
  invoice-extractor
```

### Docker Compose
```bash
docker-compose up --build
```

## ⚙️ Configuración

### Variables de entorno
```env
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json
PORT=8000
DEBUG=False
```

## 🔍 Tipos de documento soportados

| Código | Descripción |
|--------|-------------|
| 01 | Factura electrónica |
| 03 | Boleta de venta electrónica |
| 07 | Nota de crédito electrónica |
| 08 | Nota de débito electrónica |

## 🚨 Límites y restricciones

- **Tamaño máximo**: 50MB por archivo
- **Formato**: Solo PDF
- **Timeout**: 60 segundos máximo por procesamiento
- **Rate limit**: 100 requests por minuto

## 🛠️ Desarrollo

### Estructura del proyecto
```
document_ai_invoices/
├── app.py              # Aplicación principal
├── requirements.txt    # Dependencias
├── .env.example       # Variables de entorno ejemplo
├── Dockerfile         # Imagen Docker
├── docker-compose.yml # Orquestación
└── README.md          # Documentación
```

### Ejecutar tests
```bash
pytest tests/
```

### Linting
```bash
flake8 app.py
black app.py
```

## 📞 Soporte

- **Email**: danielvdmlfiis@gmail.com
- **Issues**: GitHub Issues
- **Documentación**: `/docs` endpoint

## 📄 Licencia

MIT License - ver [LICENSE](LICENSE) para más detalles.