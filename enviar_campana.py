"""
Simulador y Motor de Envío de Campaña Personalizada - ELECTO
Procesa 100 registros territoriales (99 ficticios + 1 destinatario real de prueba).
Soporta:
  1. Modo Simulación completa (procesa la base de datos de 100 contactos y genera el correo real).
  2. Modo Envío Real vía SMTP (hacia tu cuenta de Gmail, Outlook, etc., para que lo abras en tu teléfono).
"""

import os
import sys
import json
import sqlite3
import smtplib
import argparse
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "contactos.json")
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
TEMPLATE_PATH = os.path.join(BASE_DIR, "email_template.html")
OUTPUT_REAL_PATH = os.path.join(BASE_DIR, "ultimo_correo_real_generado.html")


def cargar_configuracion():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Error al leer {CONFIG_PATH}: {e}")
    return {}


def cargar_plantilla_html():
    if not os.path.exists(TEMPLATE_PATH):
        raise FileNotFoundError(f"No se encontró la plantilla en: {TEMPLATE_PATH}")
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return f.read()


def cargar_contactos():
    """
    Carga los 100 contactos desde 'contactos.json' e inicializa una base SQLite en memoria para consultas SQL.
    """
    if not os.path.exists(JSON_PATH):
        raise FileNotFoundError(
            f"No se encontró el archivo de base de datos en: {JSON_PATH}"
        )

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        contactos = json.load(f)
    return contactos


def enviar_correo_smtp(
    smtp_cfg, destinatario_email, destinatario_nombre, asunto, html_content
):
    servidor = smtp_cfg.get("servidor_smtp", "smtp.gmail.com")
    puerto = smtp_cfg.get("puerto", 587)
    emisor_email = smtp_cfg.get("correo_emisor", "")
    password = smtp_cfg.get("password_o_token", "")
    nombre_emisor = smtp_cfg.get("nombre_remitente", "ELECTO | Auditoría Territorial")

    if not emisor_email or not password or "tu_cuenta" in emisor_email:
        raise ValueError(
            "Credenciales SMTP incompletas en config.json.\n"
            "Debes configurar 'correo_emisor' y 'password_o_token' (por ejemplo contraseña de aplicación de Gmail)."
        )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = asunto
    msg["From"] = f"{nombre_emisor} <{emisor_email}>"
    msg["To"] = destinatario_email

    texto_plano = (
        f"Lic. {destinatario_nombre},\n\n"
        "Toda tu campaña en la palma de tu mano.\n\n"
        "ELECTO es la plataforma integral de operación electoral de tu campaña.\n"
        "Estructura, operación y control en un solo lugar.\n"
        "Gestión, validación, seguimiento y control con datos fidedignos y georreferencia.\n\n"
        "Conoce la Plataforma con nuestros expertos y sus más de 250 campañas de experiencia.\n\n"
        "Nosotros verificamos, tú decides con evidencia.\n\n"
        "Equipo ELECTO\n"
        "Tecnología y Auditoría Territorial\n"
        "Email: contacto@netcity.solutions\n"
    )
    msg.attach(MIMEText(texto_plano, "plain", "utf-8"))
    # Las rutas locales sirven para previsualizar el HTML, pero no existen en
    # el dispositivo del destinatario. Se incluyen como imágenes CID.
    contenido_html = MIMEMultipart("related")
    imagenes = []
    for nombre in (
        "electo-logo.png",
        "campana.jpg",
        "estructura.png",
        "operacion.png",
        "control.png",
        "boton-plataforma.png",
        "boton-whatsapp.png",
        "boton-email.png",
        "puntos-esquina-superior.png",
        "puntos-lateral-superior.png",
        "puntos-lateral-inferior.png",
        "puntos-esquina-inferior.png",
        "icono-beneficio-facilita.png",
        "icono-beneficio-eficientiza.png",
        "icono-beneficio-ahorra.png",
        "icono-beneficio-convence.png",
    ):
        ruta_relativa = f"email_assets/{nombre}"
        if ruta_relativa not in html_content:
            continue
        with open(os.path.join(BASE_DIR, "email_assets", nombre), "rb") as archivo:
            imagen = MIMEImage(archivo.read())
        identificador = f"electo-{nombre}"
        imagen.add_header("Content-ID", f"<{identificador}>")
        imagen.add_header("Content-Disposition", "inline", filename=nombre)
        imagenes.append(imagen)
        html_content = html_content.replace(ruta_relativa, f"cid:{identificador}")
    contenido_html.attach(MIMEText(html_content, "html", "utf-8"))
    for imagen in imagenes:
        contenido_html.attach(imagen)
    msg.attach(contenido_html)

    print(f"   📡 Conectando a {servidor}:{puerto} vía TLS...")
    with smtplib.SMTP(servidor, puerto, timeout=20) as server:
        if smtp_cfg.get("usar_tls", True):
            server.starttls()
        server.login(emisor_email, password)
        server.sendmail(emisor_email, [destinatario_email], msg.as_string())


def seleccionar_contactos_prueba(contactos, cantidad_esperada):
    """Valida y devuelve exactamente los destinatarios autorizados para prueba."""
    if not isinstance(contactos, list):
        raise ValueError("contactos.json debe contener una lista de contactos.")
    if not isinstance(cantidad_esperada, int) or cantidad_esperada < 1:
        raise ValueError("La cantidad esperada de contactos debe ser mayor que cero.")
    seleccionados = [
        dict(contacto)
        for contacto in contactos
        if isinstance(contacto, dict) and contacto.get("es_prueba_real") == 1
    ]
    if len(seleccionados) != cantidad_esperada:
        raise ValueError(
            f"El modo de prueba requiere exactamente {cantidad_esperada} contactos marcados en contactos.json."
        )

    direcciones = []
    for contacto in seleccionados:
        correo = contacto.get("email")
        if not isinstance(correo, str):
            raise ValueError("Todos los contactos de prueba deben tener correos válidos.")
        correo = correo.strip()
        if (
            not correo
            or correo.count("@") != 1
            or any(ch.isspace() for ch in correo)
            or "." not in correo.rsplit("@", 1)[1]
        ):
            raise ValueError("Todos los contactos de prueba deben tener correos válidos.")
        contacto["email"] = correo
        direcciones.append(correo.casefold())

    if len(set(direcciones)) != cantidad_esperada:
        raise ValueError("Cada contacto de prueba debe tener un correo distinto.")
    return seleccionados


def main():
    parser = argparse.ArgumentParser(
        description="Simulador de Envíos Masivos Personalizados ELECTO"
    )
    parser.add_argument(
        "--correo", help="Tu correo real para recibir la prueba en tu teléfono"
    )
    parser.add_argument(
        "--nombre", help="Tu nombre para personalizar el saludo (ej: Juan)"
    )
    parser.add_argument(
        "--enviar-real", action="store_true", help="Activar envío real vía SMTP"
    )
    parser.add_argument(
        "--solo-contactos-prueba",
        action="store_true",
        help="Enviar únicamente a los contactos marcados en contactos.json",
    )
    parser.add_argument(
        "--cantidad-contactos-prueba",
        type=int,
        help="Cantidad exacta de contactos autorizados para esta prueba",
    )
    parser.add_argument("--emisor", help="Tu correo emisor SMTP")
    parser.add_argument("--password", help="Tu contraseña o token de aplicación SMTP")
    args = parser.parse_args()

    config = cargar_configuracion()
    contactos = cargar_contactos()
    plantilla_base = cargar_plantilla_html()

    if args.solo_contactos_prueba:
        if not args.enviar_real:
            parser.error("--solo-contactos-prueba requiere --enviar-real.")
        if args.cantidad_contactos_prueba is None:
            parser.error(
                "--solo-contactos-prueba requiere --cantidad-contactos-prueba."
            )
        if args.correo or args.nombre:
            parser.error(
                "--solo-contactos-prueba no admite --correo ni --nombre; usa los contactos del archivo."
            )
        try:
            contactos = seleccionar_contactos_prueba(
                contactos, args.cantidad_contactos_prueba
            )
        except ValueError as error:
            parser.error(str(error))
        email_real = None
        nombre_real = None
    else:
        if args.cantidad_contactos_prueba is not None:
            parser.error(
                "--cantidad-contactos-prueba solo se usa con --solo-contactos-prueba."
            )
        # Resolver destinatario real de la operación normal.
        dest_cfg = config.get("destinatario_prueba_real", {})
        email_real = args.correo or dest_cfg.get(
            "tu_correo", "pon_tu_correo_aqui@gmail.com"
        )
        nombre_real = args.nombre or dest_cfg.get("tu_nombre", "Juan")

    # Resolver configuración del correo
    correo_cfg = config.get("configuracion_correo", {})
    asunto = correo_cfg.get(
        "asunto", "Lic., lo que le faltó en su campaña pasada ahora existe"
    )
    cta_url = correo_cfg.get("cta_url", "https://electo.mx/validar")
    wa_url = correo_cfg.get("whatsapp_url", "https://wa.me/5215500000000")
    onepager_url = correo_cfg.get("onepager_url", "https://electo.mx/one-pager.pdf")

    # Resolver SMTP
    smtp_cfg = config.get("servicio_smtp_emisor", {})
    if args.emisor:
        smtp_cfg["correo_emisor"] = args.emisor
    if args.password:
        smtp_cfg["password_o_token"] = args.password
    activar_envio_real = args.enviar_real or smtp_cfg.get("activar_envio_real", False)

    # El modo normal conserva su destinatario configurado. El modo restringido
    # nunca lo sustituye: envía solo a los contactos validados arriba.
    if not args.solo_contactos_prueba:
        contactos[0]["email"] = email_real
        contactos[0]["nombre"] = nombre_real

    print("=" * 76)
    print("      🚀 SIMULADOR DE ENVÍO DE CORREOS PERSONALIZADOS - ELECTO")
    print("=" * 76)
    print(f"📊 Total de registros: {len(contactos)}")
    if args.solo_contactos_prueba:
        print(
            f"👤 Destinatarios:        {len(contactos)} contactos de prueba de contactos.json"
        )
    else:
        print(f"👤 Destinatario real:     Lic. {nombre_real} <{email_real}>")
    print(f"📬 Asunto:                '{asunto}'")
    print(
        f"⚡ Modo de envío:          {'🔴 ENVÍO REAL ACTIVO (SMTP)' if activar_envio_real else '🟡 MODO SIMULACIÓN (Seguro / Dry-Run)'}"
    )
    print("=" * 76 + "\n")

    simulados = 0
    reales_enviados = 0
    fallidos = 0
    html_correo_real = ""

    # Procesar los contactos seleccionados para este modo.
    for idx, c in enumerate(contactos, start=1):
        c_id = c["id"]
        c_nombre = c["nombre"]
        c_apellidos = c["apellidos"]
        c_email = c["email"]
        c_seccional = c["seccional"]
        c_cargo = c["cargo"]
        es_real = c.get("es_prueba_real", 0) == 1

        # Personalización dinámica
        html_personalizado = plantilla_base
        html_personalizado = html_personalizado.replace("{{NOMBRE}}", c_nombre)
        html_personalizado = html_personalizado.replace(
            "{{CTA_URL}}", f"{cta_url}?id={c_id}"
        )
        html_personalizado = html_personalizado.replace("{{WHATSAPP_URL}}", wa_url)
        html_personalizado = html_personalizado.replace(
            "{{ONEPAGER_URL}}", onepager_url
        )
        html_personalizado = html_personalizado.replace(
            "{{UNSUBSCRIBE_URL}}", f"https://electo.mx/baja?id={c_id}"
        )
        html_personalizado = html_personalizado.replace(
            "{{RECIPIENT_ID}}", f"ELC-SEC{c_seccional}-{c_id:04d}"
        )

        if es_real:
            html_correo_real = html_personalizado
            print("⭐" * 38)
            if args.solo_contactos_prueba:
                print(f"🎯 [DESTINATARIO DE PRUEBA {idx}/{len(contactos)}]")
            else:
                print(f"🎯 [REGISTRO #1/100: DESTINATARIO REAL PARA TU TELÉFONO]")
                print(f"   • Nombre:    Lic. {c_nombre} {c_apellidos}")
                print(f"   • Correo:    {c_email}")
                print(f"   • Cargo:     {c_cargo} (Seccional {c_seccional})")
                print(f"   • Saludo:    'Lic. {c_nombre},'")

            # Guardar el HTML del correo real generado
            if not args.solo_contactos_prueba:
                try:
                    with open(OUTPUT_REAL_PATH, "w", encoding="utf-8") as f:
                        f.write(html_personalizado)
                    print(f"   • Archivo HTML generado: ultimo_correo_real_generado.html")
                except Exception:
                    pass

            if activar_envio_real:
                try:
                    enviar_correo_smtp(
                        smtp_cfg, c_email, c_nombre, asunto, html_personalizado
                    )
                    reales_enviados += 1
                    if args.solo_contactos_prueba:
                        print("   ✅ Prueba enviada a este contacto.")
                    else:
                        print(
                            f"   ✅ ¡ENTREGADO CON ÉXITO! El correo ya va en camino a tu teléfono ({c_email})."
                        )
                except Exception as e:
                    fallidos += 1
                    if args.solo_contactos_prueba:
                        print(
                            f"   ❌ Falló este envío de prueba ({type(e).__name__})."
                        )
                    else:
                        print(f"   ❌ Falló el envío real: {e}")
            else:
                print(
                    f"   ℹ️  Simulación lista: El correo está 100% personalizado para ti."
                )
                print(
                    f"       Para que se envíe físicamente a tu teléfono, activa el SMTP en config.json"
                )
                print(
                    f"       o ejecuta el comando con --enviar-real --emisor <tu_email> --password <token>."
                )
            print("⭐" * 38 + "\n")

        else:
            simulados += 1
            # Mostrar progreso visual
            if idx <= 10 or idx % 10 == 0 or idx == 100:
                print(
                    f"  [Simulado {idx:03d}/100] Enviando a: Lic. {c_nombre:<12} <{c_email:<36}> | Secc. {c_seccional} | OK"
                )
            elif idx == 11:
                print(
                    "  ... [procesando ráfaga de la base de datos de 100 usuarios] ..."
                )

    print("\n" + "=" * 76)
    print("                     🏁 RESUMEN DE LA SIMULACIÓN")
    print("=" * 76)
    print(f" • Total de usuarios procesados en la Base de Datos: {len(contactos)}")
    if args.solo_contactos_prueba:
            print(
                f" • Envíos de prueba exitosos:                        {reales_enviados}/{len(contactos)}"
            )
            print(
                f" • Envíos de prueba fallidos:                        {fallidos}/{len(contactos)}"
            )
    else:
        print(
            f" • Correos ficticios simulados:                      {simulados} (de 99 falsos)"
        )
        print(
            f" • Correo de prueba real:                            1 (Destino: {email_real})"
        )
    if activar_envio_real:
        if args.solo_contactos_prueba:
            print(
                f" • Resultado de las pruebas:                       {reales_enviados}/{len(contactos)} enviadas"
            )
        else:
            print(
                f" • Resultado del envío real a tu teléfono:          {'✅ ENVIADO' if reales_enviados > 0 else '❌ FALLÓ'}"
            )
    else:
        print(
            f" • Estatus de entrega física:                       Modo Simulación (HTML listo)"
        )
    print("=" * 76)


if __name__ == "__main__":
    main()
