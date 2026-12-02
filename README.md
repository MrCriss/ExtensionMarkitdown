# MarkItDown API

API mínima que convierte PDF a Markdown usando [MarkItDown](https://github.com/microsoft/markitdown) (Microsoft, licencia MIT).
Pensada para usarse con la extensión de Chrome «PDF a Markdown».

## Endpoints
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Comprobación de estado |
| POST | `/convert` | Cuerpo = bytes del PDF, cabecera `X-API-Key`. Devuelve Markdown |

## Variables de entorno
| Variable | Obligatoria | Descripción |
|---|---|---|
| `API_KEY` | Sí | Clave que debe enviar el cliente en `X-API-Key` |
| `MAX_MB` | No | Tamaño máximo del PDF en MB (25 por defecto; `render.yaml` pone 10) |

## Desplegar en Render (plan gratuito)
1. Sube esta carpeta a un repositorio de GitHub.
2. En Render: **New + → Blueprint**, elige el repositorio (usa `render.yaml`).
   - Alternativa manual: **New + → Web Service**, runtime **Docker**, plan **Free**.
3. Cuando lo pida (o en *Environment*), define `API_KEY` con una clave larga y aleatoria.
4. Espera al despliegue y abre `https://TU-SERVICIO.onrender.com/`: debe mostrar `{"status":"ok","service":"markitdown"}`.
5. En la extensión: motor **Servidor MarkItDown**, URL = la de Render, API key = tu clave.

Nota: el plan gratuito se suspende tras ~15 min sin tráfico; la primera petición puede tardar en despertar.

## Probar en local
    pip install -r requirements.txt
    API_KEY=secreto python app.py
    curl -X POST http://127.0.0.1:7860/convert -H "X-API-Key: secreto" --data-binary @archivo.pdf
