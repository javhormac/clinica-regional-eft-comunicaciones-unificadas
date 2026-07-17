#!/usr/bin/env python3
import sys
import os
import subprocess
import pymysql

def agi_command(command):
    sys.stdout.write(f"{command}\n")
    sys.stdout.flush()
    return sys.stdin.readline().strip()

# Leer variables iniciales de Asterisk
agi_vars = {}
while True:
    line = sys.stdin.readline().strip()
    if not line:
        break
    if ":" in line:
        key, val = line.split(":", 1)
        agi_vars[key.strip()] = val.strip()

cita_id = "12345"

try:
    # 1. Consultar la base de datos para obtener los datos de la cita
    conexion = pymysql.connect(
        host='localhost',
        user='clinica_user',
        password=os.environ.get("CLINICA_DB_PASSWORD", "CHANGE_ME"),
        db='clinica'
    )
    cursor = conexion.cursor()
    cursor.execute("SELECT id, paciente, fecha, hora FROM citas WHERE id = %s", (cita_id,))
    cita = cursor.fetchone()

    if cita:
        nombre = cita[1]
        fecha = str(cita[2])
        hora = str(cita[3])

        # 2. Construir el mensaje personalizado en espanol
        mensaje = (
            f"Hola {nombre}. "
            f"Le llamamos de la Clinica Regional Salud Integral. "
            f"Usted tiene una cita programada para el dia {fecha} a las {hora}. "
            f"Presione 1 para confirmar su asistencia. "
            f"Presione 2 para cancelar la cita. "
            f"Presione 3 para solicitar reprogramacion."
        )

        # 3. Generar audio con espeak (voz en espanol)
        audio_tmp = "/tmp/mensaje_cita_tmp.wav"
        audio_final = "/var/lib/asterisk/sounds/custom/mensaje_cita.wav"

        subprocess.run(
            ["espeak", "-v", "es", "-s", "130", "-w", audio_tmp, mensaje],
            check=True
        )

        # 4. Convertir a formato telefonico (8kHz, mono, 16-bit) con sox
        subprocess.run(
            ["sox", audio_tmp, "-r", "8000", "-c", "1", "-b", "16", audio_final],
            check=True
        )

        agi_command('VERBOSE "Audio TTS generado correctamente" 1')

        # 5. Reproducir el mensaje y esperar DTMF (10 segundos, 1 digito)
        res = agi_command('GET DATA custom/mensaje_cita 10000 1')

        try:
            dtmf = res.split("=")[1].split()[0].strip()
        except Exception:
            dtmf = ""

        agi_command(f'VERBOSE "Paciente ingreso DTMF: {dtmf}" 1')

        # 6. Determinar el estado segun la respuesta
        estado = "No respondio"
        if dtmf == "1":
            estado = "Confirmada"
        elif dtmf == "2":
            estado = "Cancelada"
        elif dtmf == "3":
            estado = "Reprogramar"

        # 7. Actualizar la base de datos
        cursor.execute(
            "UPDATE citas SET estado_confirmacion = %s WHERE id = %s",
            (estado, cita_id)
        )
        conexion.commit()
        agi_command(f'VERBOSE "BD actualizada: {estado}" 1')

        # 8. Notificar a n8n via Webhook para que avise a Slack
        json_payload = (
            f'{{"evento":"Confirmacion_Cita",'
            f'"cita_id":"{cita_id}",'
            f'"paciente":"{nombre}",'
            f'"fecha":"{fecha}",'
            f'"hora":"{hora}",'
            f'"estado_paciente":"{estado}"}}'
        )
        os.system(
            f"curl -s -X POST 'http://localhost:5678/webhook-test/llamadas-entrantes' "
            f"-H 'Content-Type: application/json' "
            f"-d '{json_payload}' > /dev/null 2>&1"
        )
        agi_command('VERBOSE "Webhook enviado a n8n" 1')

        # 9. Despedida
        agi_command('STREAM FILE auth-thankyou ""')
    else:
        agi_command('VERBOSE "No se encontro la cita en la BD" 1')
        agi_command('STREAM FILE tt-weasels ""')

    conexion.close()

except Exception as e:
    agi_command(f'VERBOSE "Error critico: {e}" 1')
