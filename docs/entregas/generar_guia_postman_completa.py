"""
Generador de la Guía Práctica de Postman Completa para SIGEPAC
Incluye todas las Historias de Usuario (HU-8 a HU-12) y todos los métodos (POST, GET, PUT, DELETE).
"""
import os
from fpdf import FPDF
from fpdf.enums import XPos, YPos

class PostmanGuidePDF(FPDF):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_font("ArialUni", style="", fname=r"C:\Windows\Fonts\arial.ttf")
        self.add_font("ArialUni", style="B", fname=r"C:\Windows\Fonts\arialbd.ttf")
        self.add_font("ArialUni", style="I", fname=r"C:\Windows\Fonts\ariali.ttf")
        self.add_font("ArialUni", style="BI", fname=r"C:\Windows\Fonts\arialbi.ttf")

    def header(self):
        if self.page_no() > 1:
            self.set_font("ArialUni", "I", 7.5)
            self.set_text_color(120, 120, 130)
            self.cell(0, 6, "SIGEPAC · Guía Práctica de Postman en AWS (ISIII) · Todas las Historias de Usuario", border=0, align="L")
            self.ln(7)

    def footer(self):
        self.set_y(-10)
        self.set_font("ArialUni", "I", 7.5)
        self.set_text_color(130, 130, 140)
        self.cell(0, 6, f"Página {self.page_no()}/{{nb}}", border=0, align="C")

    def section_header(self, title):
        self.set_fill_color(224, 235, 250) # Light soft blue
        self.set_text_color(20, 50, 110)
        self.set_font("ArialUni", "B", 9.5)
        self.cell(0, 6, f" {title}", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.5)

    def method_url(self, method, url):
        self.set_font("ArialUni", "B", 9)
        if method == "POST":
            self.set_text_color(217, 119, 6) # Orange/Amber
        elif method == "GET":
            self.set_text_color(13, 148, 136) # Teal / Cyan
        elif method == "PUT":
            self.set_text_color(37, 99, 235) # Blue
        elif method == "DELETE":
            self.set_text_color(220, 38, 38) # Red
        else:
            self.set_text_color(50, 50, 50)
            
        w_method = self.get_string_width(f"[{method}] ") + 2
        self.cell(w_method, 4.5, f"[{method}] ")
        
        self.set_font("ArialUni", "B", 8.5)
        self.set_text_color(40, 50, 70)
        self.cell(0, 4.5, url, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    def bullet(self, label, text):
        self.set_font("ArialUni", "B", 8.2)
        self.set_text_color(30, 41, 59)
        prefix = f"• {label}: " if label else "• "
        w = self.get_string_width(prefix) + 1
        self.cell(w, 4.2, prefix)
        self.set_font("ArialUni", "", 8.2)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 4.2, text)
        self.ln(0.8)

    def code_box(self, code_str):
        self.set_fill_color(248, 249, 250)
        self.set_draw_color(220, 224, 230)
        self.set_line_width(0.2)
        
        lines = code_str.strip().split("\n")
        h = len(lines) * 3.8 + 4
        
        x = self.get_x() + 4
        y = self.get_y()
        w = self.epw - 8
        
        # Check page break
        if y + h > self.page_break_trigger:
            self.add_page()
            y = self.get_y()
            
        self.rect(x, y, w, h, style="DF")
        self.set_xy(x + 3, y + 2)
        self.set_font("ArialUni", "", 7.8)
        self.set_text_color(40, 40, 50)
        for line in lines:
            self.cell(0, 3.8, line, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_x(x + 3)
        self.set_xy(self.get_x() - 4, y + h + 1.5)

    def banner_dark(self, text):
        self.set_fill_color(26, 54, 93)
        self.set_text_color(255, 255, 255)
        self.set_font("ArialUni", "B", 9.5)
        self.cell(0, 6.5, f" {text.upper()}", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(2)

def generate():
    pdf = PostmanGuidePDF(orientation="P", unit="mm", format="Letter")
    pdf.set_margins(14, 10, 14)
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.alias_nb_pages()
    pdf.add_page()

    # Main Header
    pdf.set_font("ArialUni", "B", 13)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 6, "GUÍA PRÁCTICA DE POSTMAN · MICROSERVICIOS EN AWS", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("ArialUni", "", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, "Proyecto SIGEPAC · Sustentación Ingeniería del Software III · Grupo 4 (Todas las HU)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    # Golden rule callout
    pdf.set_fill_color(254, 249, 195) # Amber light
    pdf.set_draw_color(245, 158, 11)  # Amber border
    pdf.set_line_width(0.3)
    x = pdf.get_x()
    y = pdf.get_y()
    pdf.rect(x, y, pdf.epw, 13, style="DF")
    pdf.set_xy(x + 4, y + 2)
    pdf.set_font("ArialUni", "B", 8.5)
    pdf.set_text_color(180, 83, 9)
    pdf.cell(0, 4, "REGLA DE ORO:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(x + 4)
    pdf.set_font("ArialUni", "", 8)
    pdf.set_text_color(120, 53, 15)
    pdf.cell(0, 4, "Todas las peticiones a SIGEPAC exigen el Token JWT emitido por AuthCore. Por eso el PASO 0 siempre es el login.", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(y + 15)

    # PASO 0
    pdf.section_header("PASO 0: Autenticarse en AuthCore y Obtener JWT")
    pdf.method_url("POST", "http://18.118.93.143:8080/api/auth/login")
    pdf.bullet("Pestaña y Método", "Abre una pestaña en Postman (+), método POST e ingresa la URL de arriba.")
    pdf.bullet("Configuración Body", "Pestaña Body -> marca 'raw' -> formato 'JSON'.")
    pdf.bullet("Cuerpo JSON", "Credenciales de administrador:")
    pdf.code_box('{\n  "username": "admin",\n  "password": "password123"\n}')
    pdf.bullet("Enviar y Copiar Token", "Clic en 'Send'. Recibirás el token JWT. Cópialo completo sin comillas.")
    pdf.ln(1)

    # PASO 1
    pdf.section_header("PASO 1: Crear un Local / Negocio (HU-8)")
    pdf.method_url("POST", "http://18.118.93.143:8082/api/negocios")
    pdf.bullet("Seguridad", "Pestaña Authorization -> Type: 'Bearer Token' -> Pega tu token.")
    pdf.bullet("Datos del Local", "Body -> 'raw' -> 'JSON':")
    pdf.code_box('{\n  "nombre": "Cafeteria La Plaza",\n  "local": "L-105",\n  "documentoPropietario": "1090123456",\n  "nombrePropietario": "Daniel Celis",\n  "telefonoPropietario": "3001234567"\n}')
    pdf.bullet("Respuesta", "Estado 201 Created y el JSON del negocio con el id generado (ej: id: 2).")
    pdf.ln(1)

    # PASO 2 (FALTANTE AGREGADO)
    pdf.section_header("PASO 2: Consultar Detalle de un Negocio por ID (HU-8)")
    pdf.method_url("GET", "http://18.118.93.143:8082/api/negocios/{id}")
    pdf.bullet("URL", "Reemplaza {id} por el negocio a consultar (ej: /api/negocios/2).")
    pdf.bullet("Seguridad", "Pestaña Authorization -> 'Bearer Token' con el token activo.")
    pdf.bullet("Importante", "En peticiones GET NO se envía nada en el Body.")
    pdf.bullet("Respuesta", "Estado 200 OK con el detalle del local, propietario y estado ('ACTIVO').")
    pdf.ln(1)

    # PASO 3 (FALTANTE AGREGADO)
    pdf.section_header("PASO 3: Editar Datos de un Negocio (HU-8)")
    pdf.method_url("PUT", "http://18.118.93.143:8082/api/negocios/{id}")
    pdf.bullet("URL y Seguridad", "Método PUT. Reemplaza {id}. Authorization: 'Bearer Token'.")
    pdf.bullet("Datos a Modificar", "Body -> 'raw' -> 'JSON':")
    pdf.code_box('{\n  "nombre": "Cafeteria La Plaza Renovada",\n  "local": "L-105",\n  "documentoPropietario": "1090123456",\n  "nombrePropietario": "Daniel Celis",\n  "telefonoPropietario": "3119876543"\n}')
    pdf.bullet("Respuesta", "Estado 200 OK con los datos actualizados del negocio.")
    pdf.ln(1)

    # PASO 4 (EXISTENTE MEJORADO CON ALQUILER)
    pdf.section_header("PASO 4: Registrar Deuda de Administración o Alquiler (HU-9)")
    pdf.method_url("POST", "http://18.118.93.143:8082/api/negocios/{id}/deudas")
    pdf.bullet("URL y Seguridad", "Reemplaza {id} por tu negocio (ej: /api/negocios/2/deudas). Token activo.")
    pdf.bullet("Deuda", "Body -> 'raw' -> 'JSON'. Concepto puede ser 'ADMINISTRACION' o 'ALQUILER':")
    pdf.code_box('{\n  "concepto": "ADMINISTRACION",\n  "anio": 2026,\n  "mes": 11,\n  "valor": 150000\n}')
    pdf.bullet("Respuesta", "Estado 201 Created: La deuda queda registrada con saldo pendiente.")
    pdf.ln(1)

    # PASO 5 (FALTANTE AGREGADO)
    pdf.section_header("PASO 5: Corregir Valor de una Deuda (HU-9)")
    pdf.method_url("PUT", "http://18.118.93.143:8082/api/deudas/{id}")
    pdf.bullet("URL y Seguridad", "Método PUT. Reemplaza {id} por el id de la deuda. Token activo.")
    pdf.bullet("Nuevo Valor", "Body -> 'raw' -> 'JSON':")
    pdf.code_box('{\n  "valor": 120000\n}')
    pdf.bullet("Respuesta", "Estado 200 OK: Corrige el valor nominal adeudado.")
    pdf.ln(1)

    # PASO 6 (EXISTENTE)
    pdf.section_header("PASO 6: Registrar Pago con Abono Parcial (HU-10)")
    pdf.method_url("POST", "http://18.118.93.143:8082/api/negocios/{id}/pagos")
    pdf.bullet("URL y Seguridad", "URL terminada en /pagos (ej: /api/negocios/2/pagos). Token activo.")
    pdf.bullet("Monto Pago", "Body -> 'raw' -> 'JSON' con fecha y abono realizado:")
    pdf.code_box('{\n  "fecha": "2026-11-10",\n  "monto": 100000\n}')
    pdf.bullet("Respuesta", "Estado 201 Created. Aplica política FIFO (amortiza la deuda más antigua primero).")
    pdf.bullet("Resultado", "Respuesta muestra: saldoAnterior: 150000.00 | saldoNuevo: 50000.00.")
    pdf.ln(1)

    # PASO 7 (EXISTENTE)
    pdf.section_header("PASO 7: Consultar Estado de Cuenta del Negocio (HU-10)")
    pdf.method_url("GET", "http://18.118.93.143:8082/api/negocios/{id}/estado-cuenta")
    pdf.bullet("Método y URL", "Método GET con el id de tu negocio (ej: /api/negocios/2/estado-cuenta).")
    pdf.bullet("Seguridad", "Authorization -> 'Bearer Token'. Sin Body.")
    pdf.bullet("Consolidado", "Respuesta 200 OK con balance consolidado (deudas, pagos, saldo):")
    pdf.code_box('{\n  "totalDeudas": 150000.00,\n  "totalPagado": 100000.00,\n  "saldo": 50000.00\n}')
    pdf.ln(1)

    # PASO 8 (FALTANTE AGREGADO)
    pdf.section_header("PASO 8: Anular un Pago Registrado (HU-10)")
    pdf.method_url("POST", "http://18.118.93.143:8082/api/pagos/{id}/anulacion")
    pdf.bullet("URL y Seguridad", "Método POST. Reemplaza {id} por el id del pago. Token activo.")
    pdf.bullet("Cuerpo", "Sin Body (vacío).")
    pdf.bullet("Respuesta", "Respuesta 200 OK. El sistema revierte la afectación y repone el saldo a las deudas.")
    pdf.bullet("Regla de negocio", "Un pago no se edita ni borra: se anula. Anular un pago ya anulado da 409 Conflict.")
    pdf.ln(1)

    # PASO 9 (FALTANTE AGREGADO)
    pdf.section_header("PASO 9: Dar de Baja un Negocio (HU-8)")
    pdf.method_url("DELETE", "http://18.118.93.143:8082/api/negocios/{id}")
    pdf.bullet("URL y Seguridad", "Método DELETE. Reemplaza {id} por el negocio. Token activo. Sin Body.")
    pdf.bullet("Respuesta", "Respuesta 200 OK: Baja lógica (pasa a INACTIVO) y libera el código del local.")
    pdf.bullet("Regla crítica", "Falla con 409 Conflict si el negocio aún debe dinero. Solo permite baja con saldo en $0.")
    pdf.ln(1)

    # PASO 10 (EXISTENTE)
    pdf.section_header("PASO 10: Listar Todos los Negocios Registrados (HU-11)")
    pdf.method_url("GET", "http://18.118.93.143:8082/api/negocios?pagina=0&tamano=10")
    pdf.bullet("Listado", "Método GET con paginación. Con Authorization 'Bearer Token'. Sin Body.")
    pdf.bullet("Respuesta", "Respuesta 200 OK con listado paginado de negocios guardados en RDS MySQL.")
    pdf.ln(1)

    # PASO 11 (FALTANTE AGREGADO)
    pdf.section_header("PASO 11: Buscar y Filtrar Negocios (HU-12)")
    pdf.method_url("GET", "http://18.118.93.143:8082/api/negocios?conSaldo=true")
    pdf.bullet("Filtros en Params", "En la pestaña 'Params' de Postman combina los query params según la necesidad:")
    pdf.bullet("Filtro por Deuda", "conSaldo=true -> Muestra exclusivamente los negocios con saldo pendiente.")
    pdf.bullet("Filtro por Nombre", "nombre=Cafeteria -> Coincidencia por texto del nombre.")
    pdf.bullet("Filtro por Local", "local=L-105 -> Coincidencia exacta por código del local.")
    pdf.bullet("Filtro por Cédula", "documento=1090123456 -> Coincidencia por documento del propietario.")
    pdf.bullet("Incluir Inactivos", "incluirInactivos=true -> Muestra también los locales que fueron dados de baja.")
    pdf.bullet("Respuesta", "Respuesta 200 OK con la lista filtrada.")
    pdf.ln(2)

    # RESUMEN PARA EL PROFESOR
    pdf.banner_dark("RESUMEN PARA RESPONDERLE AL PROFESOR EN LA SUSTENTACIÓN")
    pdf.bullet("1. ¿Cómo se comunican?", "Los microservicios no hacen llamadas HTTP síncronas entre sí para no saturar la red. La comunicación es desacoplada (Stateless): AuthCore firma el JWT con HS512 y Domain Service valida la firma localmente con la misma clave.")
    pdf.bullet("2. ¿Cómo conviven en AWS?", "En EC2 coexisten mediante puertos distintos: AuthCore en 8080 y SIGEPAC en 8082, administrados por systemd con reinicio automático (Restart=always).")
    pdf.bullet("3. ¿Por qué se usó Swap?", "Se configuró un /swapfile de 1.5 GB en disco para evitar que el OOM Killer de Linux mate los procesos JVM en la t2.micro de 1 GB de RAM.")
    pdf.bullet("4. ¿Por qué 0 clases cambiaron de H2 a MySQL?", "Por arquitectura hexagonal y el principio DIP (Inversión de Dependencias). El núcleo de negocio solo conoce interfaces (puertos); el cambio de motor solo tocó pom.xml y application-prod.yml.")
    pdf.bullet("5. ¿Reglas de negocio clave?", "FIFO estricto en pagos (deuda más antigua primero); No se permite pago mayor al saldo (sin saldo a favor); Pagos inmutables (se anulan, no se borran); No dar de baja negocios con deudas (409 Conflict).")

    output_path = r"C:\Users\bcami\Desktop\domain-service-sigepac\docs\entregas\GUIA_PRACTICA_POSTMAN_COMPLETA.pdf"
    pdf.output(output_path)
    print(f"PDF generado exitosamente en: {output_path}")

if __name__ == "__main__":
    generate()
