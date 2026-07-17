# Sistema Automatizado de Confirmación de Citas Médicas
### Clínica Regional "Salud Integral" — Evaluación Final Transversal (CUY5132, Comunicaciones Unificadas, Sección 001V)

Repositorio de evidencia técnica y código fuente del sistema de confirmación automática de citas médicas, desarrollado como Evaluación Final Transversal de la asignatura Comunicaciones Unificadas (Duoc UC).

**Informe técnico completo:** [`docs/Informe_Tecnico_EFT_Clinica_Regional.pdf`](docs/Informe_Tecnico_EFT_Clinica_Regional.pdf)

## Resumen de la arquitectura

Infraestructura desplegada sobre AWS (EC2), con segmentación perimetral: el SBC Kamailio es la única entidad con IP pública, mientras que FreePBX, la base de datos MariaDB y n8n residen en una subred privada.

| Componente | Detalle |
|---|---|
| VPC | `vpc-clinica-vpc` (10.0.0.0/16) |
| SBC (Kamailio) | EC2 t3.micro — IP pública (EIP) 32.199.219.220 / IP privada 10.0.15.193 |
| FreePBX / Asterisk | EC2 t3.small — IP privada 10.0.134.179 (subred privada, sin IP pública) |
| Base de datos | MariaDB local en el servidor FreePBX — BD `clinica`, tabla `citas` |
| n8n | Contenedor Docker en el servidor FreePBX (10.0.134.179:5678). El webhook de Slack se expone públicamente vía Nginx en el SBC (puerto 8080 → 5678); la administración de la interfaz se hace vía túnel SSH (MobaSSHTunnel) a través del SBC |

Diagrama completo en la sección 3 del informe técnico.

## Estructura del repositorio

```
agi/            Script AGI en Python (confirmacion_citas.py) que atiende la llamada,
                 genera el audio con espeak+sox, captura el DTMF, actualiza la base de
                 datos y notifica a n8n vía webhook.
kamailio/        Configuración real del SBC: kamailio.cfg (TLS + TopoH + rtpengine),
                 tls.cfg, rtpengine.conf.
nginx/           Configuración real del proxy Nginx en el SBC (n8n-proxy) que expone el
                 puerto 8080 público y lo reenvía al webhook de n8n en la red privada.
freepbx/         Dialplan personalizado (extensions_custom.conf).
database/        Esquema real de la base de datos de citas (schema.sql).
docker/          docker-compose.yml del contenedor n8n.
n8n/             Flujos de n8n exportados directamente desde la plataforma:
                 flujo_inbound_clinica.json y flujo_outbound_llamada_tts.json.
docs/            Informe técnico (PDF y DOCX) con toda la evidencia: capturas de
                 despliegue, grupos de seguridad, configuración de Kamailio/TLS,
                 validación end-to-end del AGI, integración con Slack/IA/TTS y
                 evidencia de los flujos n8n funcionando de extremo a extremo.
```

Todos los archivos de `agi/`, `kamailio/`, `freepbx/` y `database/` son el contenido real
extraído directamente de los servidores (`cat` de cada archivo), no una reconstrucción.
La única credencial reemplazada por una variable de entorno es la contraseña de MariaDB
(`CLINICA_DB_PASSWORD`); el resto del código es exactamente el desplegado en AWS.

## Declaración de uso de IA

Ver la sección 1 del informe técnico.
