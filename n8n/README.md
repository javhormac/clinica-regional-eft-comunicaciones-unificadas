# Flujos de n8n

Exportados directamente desde la plataforma (menú **⋯** → **Download** en cada workflow).

- **`flujo_inbound_clinica.json`** (workflow "Clinica"): `webhook clinica` → `AI Agent` (OpenRouter) → `Send a message` (Slack). Recibe la notificación del AGI cuando un paciente confirma/cancela su cita y redacta el mensaje para el canal `#clinica`.
- **`flujo_outbound_llamada_tts.json`** (workflow "llamada saliente tts"): `Slack Trigger` → `Parsear Mensaje` → `AI Agent` → `Gemini TTS` → `Convertir a WAV` → `Upload a file` (SSH) → `Originar Llamada` (SSH) → `Send a message`. Se activa cuando alguien menciona al bot en Slack (`@Clinica IA llamar <anexo> mensaje: ...`), genera el audio con IA y origina la llamada en FreePBX.

## Exposición pública para el Slack Trigger

El nodo `Slack Trigger` necesita que Slack pueda entregarle eventos por HTTP. n8n corre en el servidor FreePBX (red privada, sin IP pública), así que en el SBC (`32.199.219.220`) se configuró un Nginx (ver [`../nginx/n8n-proxy`](../nginx/n8n-proxy)) que escucha en el puerto 8080 y reenvía todo el tráfico a `http://10.0.134.179:5678`. Esa URL pública (`http://32.199.219.220:8080/...`) es la que se registra en la app de Slack.

Las capturas del lienzo completo de ambos flujos y la evidencia de su funcionamiento (mensajes reales generados automáticamente en Slack) están en el informe técnico, sección 6.7.
