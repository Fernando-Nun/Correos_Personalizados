"""
Generador de Base de Datos SQLite con 100 contactos (99 ficticios + 1 usuario de prueba real).
Crea 'base_datos_contactos.db' con datos territoriales realistas (seccionales, municipios, cargos).
"""

import sqlite3
import os
import random
import json

DB_PATH = os.path.join(os.path.dirname(__file__), "base_datos_contactos.db")
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

NOMBRES_HOMBRES = [
    "Juan", "Carlos", "Roberto", "Alejandro", "Fernando", "Ricardo", "Eduardo", "Jorge", 
    "Miguel Ángel", "José Luis", "Héctor", "Mauricio", "Gabriel", "Arturo", "Enrique",
    "Francisco", "Guillermo", "Adrián", "Raúl", "Manuel", "Sergio", "Diego", "Armando"
]

NOMBRES_MUJERES = [
    "Sofía", "María Elena", "Gabriela", "Patricia", "Verónica", "Claudia", "Adriana", 
    "Laura", "Daniela", "Alejandra", "Beatriz", "Lorena", "Martha", "Rosa María",
    "Karla", "Diana", "Fernanda", "Paola", "Mariana", "Silvia", "Leticia", "Lucía"
]

APELLIDOS = [
    "González", "Rodríguez", "Hernández", "García", "Martínez", "López", "Pérez", "Sánchez",
    "Ramírez", "Torres", "Flores", "Rivera", "Gómez", "Díaz", "Morales", "Reyes", "Gutiérrez",
    "Ortiz", "Castro", "Vargas", "Ramos", "Jiménez", "Mendoza", "Castillo", "Vázquez"
]

MUNICIPIOS = [
    "Monterrey", "Guadalajara", "Puebla", "Querétaro", "Mérida", 
    "León", "Toluca", "Hermosillo", "Culiacán", "San Luis Potosí"
]

def crear_base_datos(email_real="tu_correo_aqui@gmail.com", nombre_real="Juan"):
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Creación de tabla con estructura territorial
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contactos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        tratamiento TEXT DEFAULT 'Lic.',
        email TEXT NOT NULL UNIQUE,
        telefono TEXT,
        municipio TEXT,
        seccional INTEGER,
        cargo TEXT,
        es_prueba_real INTEGER DEFAULT 0,
        estado_envio TEXT DEFAULT 'PENDIENTE',
        fecha_envio TEXT
    )
    """)

    registros = []

    # 1. El usuario de prueba real (Destinatario del usuario)
    registros.append((
        nombre_real,
        "Prueba Real",
        "Lic.",
        email_real,
        "+52 55 1234 5678",
        "Central",
        1001,
        "Coordinador General de Campaña",
        1, # es_prueba_real = 1
        'PENDIENTE',
        None
    ))

    # 2. Generar los 99 usuarios ficticios
    emails_usados = {email_real.lower()}
    for i in range(2, 101):
        es_mujer = (i % 2 == 0)
        nombre = random.choice(NOMBRES_MUJERES if es_mujer else NOMBRES_HOMBRES)
        apellido1 = random.choice(APELLIDOS)
        apellido2 = random.choice(APELLIDOS)
        apellidos = f"{apellido1} {apellido2}"
        
        # Email simulado único
        nombre_limpio = nombre.lower().replace(" ", ".").replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")
        ap_limpio = apellido1.lower().replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")
        dominio_sim = random.choice(["estructura-territorial.mx", "campana2026.org", "enlace-seccional.com", "red-operativa.mx"])
        email_sim = f"{nombre_limpio}.{ap_limpio}{i}@{dominio_sim}"
        
        while email_sim.lower() in emails_usados:
            email_sim = f"{nombre_limpio}.{ap_limpio}{random.randint(100, 9999)}@{dominio_sim}"
        emails_usados.add(email_sim.lower())

        telefono = f"+52 {random.randint(55, 99)} {random.randint(1000, 9999)} {random.randint(1000, 9999)}"
        municipio = random.choice(MUNICIPIOS)
        seccional = random.randint(100, 4500)
        cargo = random.choice([
            "Coordinador Seccional", "Enlace de Estructura", "Operador Territorial",
            "Delegado Distrital", "Responsable de Zona", "Auditor Territorial"
        ])

        registros.append((
            nombre,
            apellidos,
            "Lic.",
            email_sim,
            telefono,
            municipio,
            seccional,
            cargo,
            0, # es_prueba_real = 0 (falso / simulado)
            'PENDIENTE',
            None
        ))

    cursor.executemany("""
    INSERT INTO contactos (
        nombre, apellidos, tratamiento, email, telefono, 
        municipio, seccional, cargo, es_prueba_real, estado_envio, fecha_envio
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, registros)

    conn.commit()
    conn.close()
    print(f"✅ Base de datos creada con éxito en: {DB_PATH}")
    print(f"📊 Total de registros generados: {len(registros)} (99 Ficticios + 1 Prueba Real: {email_real})")

if __name__ == "__main__":
    # Si existe config.json, lee los datos de configuración
    email_dest = "tu_correo_de_prueba@gmail.com"
    nombre_dest = "Juan"
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                email_dest = cfg.get("tu_correo_destino", email_dest)
                nombre_dest = cfg.get("tu_nombre", nombre_dest)
        except Exception:
            pass

    crear_base_datos(email_real=email_dest, nombre_real=nombre_dest)
