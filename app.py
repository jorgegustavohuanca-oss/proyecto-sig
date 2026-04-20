import os
from flask import Flask, render_template, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from reportlab.pdfgen import canvas
from io import BytesIO
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env
load_dotenv()

app = Flask(__name__)

# --- ESTA ES LA PARTE QUE DEBES EDITAR ---
# He reemplazado 'tu_password' por 'admin' para que coincida con tu PC.
# La estructura es: postgresql://usuario:contraseña@servidor:puerto/nombre_base_datos
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL', 
    'postgresql://postgres:admin@localhost:5432/sig_db'
)
# -----------------------------------------

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# MODELO DE LA BASE DE DATOS (Punto B del laboratorio)
# Define la estructura de la tabla 'coordenada'
class Coordenada(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    latitud = db.Column(db.Float, nullable=False)
    longitud = db.Column(db.Float, nullable=False)

# CREACIÓN AUTOMÁTICA DE TABLAS
# Esto crea las tablas en Postgres si no existen al iniciar el programa
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    # Carga la página principal (index.html)
    return render_template('index.html')

@app.route('/guardar', methods=['POST'])
def guardar_coordenadas():
    # Recibe la lista de coordenadas desde el frontend y las guarda en la DB
    data = request.get_json()
    try:
        # Recorremos la lista enviada por el mapa y guardamos cada punto
        for coord in data:
            nueva_coord = Coordenada(latitud=coord['lat'], longitud=coord['lng'])
            db.session.add(nueva_coord)
        
        db.session.commit()
        return jsonify({"message": "Coordenadas guardadas exitosamente en Postgres"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/reporte')
def generar_pdf():
    # Genera un reporte PDF con las coordenadas guardadas (Punto C del laboratorio)
    coordenadas = Coordenada.query.all()
    
    buffer = BytesIO()
    p = canvas.Canvas(buffer)
    
    # Diseño del PDF
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 800, "Reporte de Coordenadas Geográficas - SIG-747")
    
    p.setFont("Helvetica", 12)
    y = 770
    p.drawString(100, y, "ID | Latitud | Longitud")
    p.line(100, y-5, 500, y-5)
    
    y -= 25
    for c in coordenadas:
        p.drawString(100, y, f"{c.id} | {c.latitud:.6f} | {c.longitud:.6f}")
        y -= 20
        if y < 50: 
            p.showPage()
            y = 800

    p.showPage()
    p.save()
    
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="reporte_coordenadas.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    # Ejecución del servidor local
    app.run(debug=True)