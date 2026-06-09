from flask import Flask
import os
import psycopg2

app = Flask(__name__)

APP_NAME = os.getenv("APP_NAME")
APP_VERSION = os.getenv("APP_VERSION")

DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")
DB_HOST = os.getenv("DB_HOST")

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS productos(
        id SERIAL PRIMARY KEY,
        nombre VARCHAR(100),
        precio NUMERIC(10,2),
        stock INTEGER
    );
    """)

    cur.execute("SELECT COUNT(*) FROM productos")
    total = cur.fetchone()[0]

    if total == 0:
        cur.execute("""
        INSERT INTO productos(nombre,precio,stock)
        VALUES
        ('Laptop',1200,5),
        ('Mouse',25,50),
        ('Teclado',40,20),
        ('Monitor',250,10),
        ('Impresora',180,8)
        """)
    
    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def home():
    try:
        conn = get_connection()
        conn.close()
        estado = "Conectado"
    except:
        estado = "Error de conexión"

    return f"""
    <h1>{APP_NAME}</h1>
    <h2>Version: {APP_VERSION}</h2>
    <h3>PostgreSQL: {estado}</h3>
    """

@app.route("/productos")
def productos():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM productos")
    datos = cur.fetchall()

    html = "<h1>Lista de Productos</h1><ul>"

    for p in datos:
        html += f"<li>{p[1]} - ${p[2]} - Stock:{p[3]}</li>"

    html += "</ul>"

    cur.close()
    conn.close()

    return html

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)