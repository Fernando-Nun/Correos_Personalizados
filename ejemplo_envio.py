"""
Ejemplo de integración para el envío de correos personalizados desde una Base de Datos.
Este script demuestra cómo leer la plantilla 'email_template.html' y reemplazar
los datos de cada registro (ejemplo: Juan, Carlos, María) de manera automática.
"""

import os

# Ruta de la plantilla HTML
TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "email_template.html")

# Simulación de registros obtenidos de una Base de Datos (MySQL, PostgreSQL, SQL Server, etc.)
empleados_o_contactos_db = [
    {
        "id": 101,
        "nombre": "Juan",
        "email": "juan.perez@empresa.com",
        "whatsapp": "https://wa.me/5215500000001?text=Hola%20quiero%20conocer%20la%20prueba%20piloto",
        "one_pager": "https://electo.mx/one-pager.pdf",
        "cta_url": "https://electo.mx/validar?id=101"
    },
    {
        "id": 102,
        "nombre": "Carlos",
        "email": "carlos.mendoza@empresa.com",
        "whatsapp": "https://wa.me/5215500000002?text=Hola%20quiero%20conocer%20la%20prueba%20piloto",
        "one_pager": "https://electo.mx/one-pager.pdf",
        "cta_url": "https://electo.mx/validar?id=102"
    },
    {
        "id": 103,
        "nombre": "María",
        "email": "maria.gonzalez@empresa.com",
        "whatsapp": "https://wa.me/5215500000003?text=Hola%20quiero%20conocer%20la%20prueba%20piloto",
        "one_pager": "https://electo.mx/one-pager.pdf",
        "cta_url": "https://electo.mx/validar?id=103"
    }
]

def cargar_plantilla():
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return f.read()

def generar_correo_personalizado(plantilla_base, persona):
    """
    Reemplaza los tags de la plantilla con los datos específicos de la persona.
    """
    correo_html = plantilla_base
    correo_html = correo_html.replace("{{NOMBRE}}", persona["nombre"])
    correo_html = correo_html.replace("{{CTA_URL}}", persona.get("cta_url", "https://electo.mx/validar"))
    correo_html = correo_html.replace("{{WHATSAPP_URL}}", persona.get("whatsapp", "https://wa.me/5215500000000"))
    correo_html = correo_html.replace("{{ONEPAGER_URL}}", persona.get("one_pager", "https://electo.mx/one-pager.pdf"))
    correo_html = correo_html.replace("{{UNSUBSCRIBE_URL}}", f"https://electo.mx/unsubscribe?id={persona['id']}")
    correo_html = correo_html.replace("{{RECIPIENT_ID}}", f"ELC-250-{persona['id']}")
    return correo_html

def main():
    plantilla = cargar_plantilla()
    print("--- GENERANDO CORREOS PERSONALIZADOS ---")

    for persona in empleados_o_contactos_db:
        html_personalizado = generar_correo_personalizado(plantilla, persona)
        
        # Aquí es donde se conectaría con la librería del servicio que elijan:
        # Por ejemplo: smtplib, SendGrid, Amazon SES, Resend, Brevo, Mailgun, etc.
        print(f"\n[OK] Correo preparado para: {persona['nombre']} <{persona['email']}>")
        print(f"     Saludo generado en el correo: 'Lic. {persona['nombre']},'")
        print(f"     Longitud del HTML: {len(html_personalizado)} caracteres")

    print("\n¡Todos los correos han sido procesados y personalizados correctamente!")

if __name__ == "__main__":
    main()
