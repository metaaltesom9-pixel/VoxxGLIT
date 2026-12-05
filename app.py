import os
import re
import asyncio
import tempfile
import edge_tts
import gradio as gr

def limpiar_texto(texto):
    texto = str(texto)
    texto = re.sub(r'(?:^|(?<=\s))(\d+)\.\s+', r'\1, ', texto)
    numeros_letras = (
        r'uno|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|'
        r'once|doce|trece|catorce|quince|dieciséis|dieciseis|diecisiete|dieciocho|diecinueve|veinte|'
        r'veintiuno|veintidós|veintidos|veintitrés|veintitres|veinticuatro|veinticinco|treinta|cuarenta|cincuenta|'
        r'primero|primera|segundo|segunda|tercero|tercera|cuarto|cuarta|quinto|quinta|'
        r'sexto|sexta|séptimo|septimo|séptima|septima|octavo|octava|noveno|novena|décimo|decimo|décima|decima'
    )
    patron_letras = rf'(?:^|(?<=\s))({numeros_letras})\.\s+'
    texto = re.sub(patron_letras, r'\1, ', texto, flags=re.IGNORECASE)
    texto = re.sub(r'\.{2,}', ', ', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

async def generar_voz_ilimitada(texto, audio_ref=None, texto_ref="", velocidad=1.0):
    texto_limpio = limpiar_texto(texto)
    if not texto_limpio:
        return None

    porcentaje = int((float(velocidad) - 1.0) * 100)
    rate_str = f"{porcentaje:+d}%"

    # Voz masculina latina natural y firme (otras opciones: es-ES-AlvaroNeural, es-AR-TomasNeural, es-MX-DaliaNeural)
    voz = "es-MX-JorgeNeural"

    out_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    comunicador = edge_tts.Communicate(texto_limpio, voz, rate=rate_str)
    await comunicador.save(out_file.name)
    return out_file.name

demo = gr.Interface(
    fn=generar_voz_ilimitada,
    inputs=[
        gr.Textbox(label="Texto"),
        gr.Audio(type="filepath", label="Muestra"),
        gr.Textbox(value="", label="Transcripcion"),
        gr.Slider(0.5, 1.5, value=1.0, label="Velocidad")
    ],
    outputs=gr.Audio(type="filepath"),
    api_name="predict"
)

puerto = int(os.environ.get("PORT", 7860))
demo.launch(server_name="0.0.0.0", server_port=puerto)
