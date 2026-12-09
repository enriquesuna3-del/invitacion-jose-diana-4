from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlencode
from flask import Flask, render_template, request, abort, make_response

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16384

WHATSAPP = '593958867701'
EVENT_ZONE = ZoneInfo('America/Caracas')
WEDDING_DATE = datetime(2026, 12, 18, 10, 0, tzinfo=EVENT_ZONE)

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/contador')
def countdown():
    remaining = max(0, int((WEDDING_DATE - datetime.now(EVENT_ZONE)).total_seconds()))
    days, remainder = divmod(remaining, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    response = make_response(render_template(
        'contador.html',
        values=[f'{days:02}', f'{hours:02}', f'{minutes:02}', f'{seconds:02}'],
    ))
    response.headers['Cache-Control'] = 'no-store'
    return response

@app.post('/confirmar')
def confirmar():
    name = request.form.get('nombre', '').strip()
    attendance = request.form.get('asistencia', '')
    count = request.form.get('personas', '')
    wishes = request.form.get('mensaje', '').strip()

    if (not name or len(name) > 100
            or attendance not in ['Sí, allí estaré', 'No podré asistir']
            or count not in ['1', '2', '3', '4']
            or len(wishes) > 1000):
        abort(400, 'Revisa el nombre, la asistencia, las personas y el mensaje. Vuelve atrás y corrige el formulario.')

    message = (
        f'¡Hola, José y Diana! Soy {name}.\n'
        'Confirmación para la boda del viernes 18 de diciembre de 2026:\n'
        'Ceremonia: 10:00 AM — Prefectura de San José de Areocuar.\n'
        'Recepción: 7:00 PM — San José de Areocuar, Sector Corea, Calle Los Moya.\n'
        f'Asistencia: {attendance}.\n'
        f'Personas: {count}.'
    )
    if wishes:
        message += f'\nMensaje: {wishes}'

    whatsapp_url = 'https://wa.me/' + WHATSAPP + '?' + urlencode({'text': message})
    return render_template('confirmar.html', nombre=name, mensaje=message, whatsapp_url=whatsapp_url), 200

@app.get('/ping')
def ping():
    return 'ok', 200

@app.after_request
def security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; script-src 'none'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; img-src 'self'; "
        "frame-src 'self'; form-action 'self'; base-uri 'self'"
    )
    return response

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
