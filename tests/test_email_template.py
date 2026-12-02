"""Verifica la plantilla y el mensaje MIME sin contactar ningún servidor SMTP."""
import re
import io
import sys
import unittest
from contextlib import redirect_stdout
from email import message_from_string
from pathlib import Path
from unittest.mock import patch

import enviar_campana


class PlantillaCorreoTests(unittest.TestCase):
    def test_selecciona_exactamente_los_contactos_autorizados(self):
        contactos = [
            {"email": "uno@example.test", "es_prueba_real": 1},
            {"email": "simulado@example.test", "es_prueba_real": 0},
            {"email": "dos@example.test", "es_prueba_real": 1},
        ]

        seleccionados = enviar_campana.seleccionar_contactos_prueba(contactos, 2)

        self.assertEqual(
            [contacto["email"] for contacto in seleccionados],
            ["uno@example.test", "dos@example.test"],
        )
        self.assertEqual(len(seleccionados), 2)

    def test_rechaza_una_cantidad_de_destinatarios_distinta_de_dos(self):
        for contactos in (
            [{"email": "uno@example.test", "es_prueba_real": 1}],
            [
                {"email": "uno@example.test", "es_prueba_real": 1},
                {"email": "dos@example.test", "es_prueba_real": 1},
                {"email": "tres@example.test", "es_prueba_real": 1},
            ],
        ):
            with self.subTest(total=len(contactos)):
                with self.assertRaises(ValueError):
                    enviar_campana.seleccionar_contactos_prueba(contactos, 2)

    @patch("enviar_campana.enviar_correo_smtp")
    @patch("enviar_campana.cargar_plantilla_html", return_value="<p>{{NOMBRE}}</p>")
    @patch("enviar_campana.cargar_contactos")
    @patch("enviar_campana.cargar_configuracion")
    def test_modo_restringido_envia_solo_a_la_cantidad_autorizada(
        self, cargar_configuracion, cargar_contactos, _plantilla, enviar
    ):
        cargar_configuracion.return_value = {
            "destinatario_prueba_real": {"tu_correo": "no-usar@example.test"},
            "servicio_smtp_emisor": {"activar_envio_real": False},
        }
        cargar_contactos.return_value = [
            {
                "id": 1,
                "email": "uno@example.test",
                "nombre": "Uno",
                "apellidos": "Prueba",
                "seccional": "1",
                "cargo": "Test",
                "es_prueba_real": 1,
            },
            {
                "id": 2,
                "email": "simulado@example.test",
                "nombre": "No enviar",
                "apellidos": "Simulado",
                "seccional": "2",
                "cargo": "Test",
                "es_prueba_real": 0,
            },
            {
                "id": 3,
                "email": "dos@example.test",
                "nombre": "Dos",
                "apellidos": "Prueba",
                "seccional": "3",
                "cargo": "Test",
                "es_prueba_real": 1,
            },
            {
                "id": 4,
                "email": "tres@example.test",
                "nombre": "Tres",
                "apellidos": "Prueba",
                "seccional": "4",
                "cargo": "Test",
                "es_prueba_real": 1,
            },
        ]
        salida = io.StringIO()
        with patch.object(
            sys,
            "argv",
            [
                "enviar_campana.py",
                "--enviar-real",
                "--solo-contactos-prueba",
                "--cantidad-contactos-prueba",
                "3",
            ],
        ), redirect_stdout(salida):
            enviar_campana.main()

        self.assertEqual(
            [llamada.args[1] for llamada in enviar.call_args_list],
            ["uno@example.test", "dos@example.test", "tres@example.test"],
        )
        self.assertEqual(enviar.call_count, 3)
        self.assertNotIn("no-usar@example.test", salida.getvalue())
        self.assertNotIn("simulado@example.test", salida.getvalue())

    def test_variables_y_recursos(self):
        html = enviar_campana.cargar_plantilla_html()
        variables = {
            "NOMBRE", "UNSUBSCRIBE_URL", "RECIPIENT_ID",
        }
        self.assertEqual(set(re.findall(r"\{\{(\w+)\}\}", html)), variables)
        for ruta in re.findall(r'src="(email_assets/[^"]+)"', html):
            self.assertTrue((Path(enviar_campana.BASE_DIR) / ruta).is_file())
        self.assertNotIn("<script", html.lower())
        self.assertIn('<body bgcolor="#1d1d20"', html)
        self.assertIn('width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#1d1d20"', html)
        self.assertIn('bgcolor="#1d1d20" style="background-color:#1d1d20;"', html)
        self.assertIn('class="outer-pad" bgcolor="#1d1d20" style="padding:0;background-color:#1d1d20 !important;"', html)
        self.assertIn('<meta name="color-scheme" content="light only">', html)
        self.assertIn('<meta name="supported-color-schemes" content="light only">', html)
        self.assertEqual(html.count('href="https://amigos.red/#contacto"'), 1)
        self.assertIn('href="https://wa.me/5215578697080"', html)
        self.assertIn('href="mailto:contacto@netcity.solutions"', html)
        self.assertIn('src="email_assets/boton-plataforma.png"', html)
        self.assertIn('src="email_assets/boton-whatsapp.png"', html)
        self.assertIn('src="email_assets/boton-email.png"', html)
        self.assertIn('src="email_assets/puntos-esquina-superior.png"', html)
        self.assertIn('src="email_assets/puntos-lateral-superior.png"', html)
        self.assertIn('src="email_assets/puntos-lateral-inferior.png"', html)
        self.assertIn('src="email_assets/puntos-esquina-inferior.png"', html)
        self.assertIn('src="email_assets/icono-beneficio-facilita.png"', html)
        self.assertIn('src="email_assets/icono-beneficio-eficientiza.png"', html)
        self.assertIn('src="email_assets/icono-beneficio-ahorra.png"', html)
        self.assertIn('src="email_assets/icono-beneficio-convence.png"', html)
        self.assertIn("Cómo funciona", html)
        self.assertIn("Todo lo que tu campaña necesita", html)
        self.assertIn("Electo te acompaña de principio a fin", html)

    @patch("enviar_campana.smtplib.SMTP")
    def test_envio_incluye_imagenes_embebidas(self, smtp):
        html = enviar_campana.cargar_plantilla_html()
        for variable in re.findall(r"\{\{(\w+)\}\}", html):
            html = html.replace("{{" + variable + "}}", "valor-prueba")
        enviar_campana.enviar_correo_smtp(
            {"correo_emisor": "sender@example.invalid", "password_o_token": "test-only"},
            "recipient@example.invalid", "Prueba", "ELECTO", html,
        )
        mensaje = message_from_string(
            smtp.return_value.__enter__.return_value.sendmail.call_args.args[2]
        )
        partes = list(mensaje.walk())
        contenido = next(p for p in partes if p.get_content_type() == "text/html")
        renderizado = contenido.get_payload(decode=True).decode("utf-8")
        imagenes = [p for p in partes if p.get_content_maintype() == "image"]
        self.assertEqual(len(imagenes), 16)
        for imagen in imagenes:
            cid = imagen["Content-ID"].strip("<>")
            self.assertIn("cid:" + cid, renderizado)
            self.assertEqual(imagen.get_content_disposition(), "inline")
        self.assertNotIn('src="email_assets/', renderizado)
        self.assertNotIn("{{", renderizado)
        self.assertEqual(mensaje.get_content_type(), "multipart/alternative")


if __name__ == "__main__":
    unittest.main()
