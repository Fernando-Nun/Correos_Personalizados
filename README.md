# Sistema de Campaña y Correo Personalizado - ELECTO

Ubicación: `D:\proyectos de software\correo_personalizado\`

Este proyecto contiene la plantilla HTML para envíos masivos personalizados de **ELECTO**, la base de datos de 100 contactos (99 ficticios y 1 destinatario de prueba real), y el simulador de envíos por terminal o SMTP directo a tu teléfono.

---

## 📁 Estructura del Proyecto

* **`contactos.json`**: Base de datos con los 100 contactos territoriales (99 ficticios con nombres, correos simulados, municipios y seccionales + 1 contacto real para ti).
* **`config.json`**: Archivo de configuración donde colocas tu correo, nombre y credenciales de envío SMTP (Gmail, Outlook, etc.).
* **`enviar_campana.py`**: Motor de envío que procesa la base de datos de 100 contactos, personaliza el HTML de cada uno, simula la entrega de los 99 falsos y realiza la entrega física del correo real a tu teléfono.
* **`email_template.html`**: Plantilla maestra de correo responsiva con variables dinámicas `{{NOMBRE}}`, `{{CTA_URL}}`, `{{WHATSAPP_URL}}`, etc.
* **`preview.html`**: Simulador visual con explorador de la base de datos de 100 usuarios en el panel lateral. Haz clic en cualquiera para previsualizar su correo personalizado en vivo.

---

## 🚀 Cómo Ejecutar la Simulación

### 1. Simulación Rápida (Dry-Run seguro)
Ejecuta en tu terminal PowerShell o CMD:
```bash
python enviar_campana.py
```
Verás en pantalla cómo se procesa la base de datos, se simulan los 99 correos falsos y se genera el correo para tu usuario.

### 2. Envío Real a tu Teléfono (Vía SMTP)
Para que el correo llegue físicamente a tu bandeja de entrada y lo abras en tu teléfono:

1. Abre `config.json` y configura tus datos:
```json
{
  "destinatario_prueba_real": {
    "tu_nombre": "TuNombre",
    "tu_correo": "tu_correo@gmail.com"
  },
  "servicio_smtp_emisor": {
    "activar_envio_real": true,
    "servidor_smtp": "smtp.gmail.com",
    "puerto": 587,
    "usar_tls": true,
    "correo_emisor": "tu_cuenta_emisora@gmail.com",
    "password_o_token": "xxxx xxxx xxxx xxxx",
    "nombre_remitente": "ELECTO | Auditoría Territorial"
  }
}
```
*(Nota para Gmail: Utiliza una "Contraseña de Aplicación" generada en tu cuenta de Google > Seguridad).*

2. Vuelve a ejecutar:
```bash
python enviar_campana.py
```
¡Y recibirás la notificación del correo en tu teléfono de inmediato!
