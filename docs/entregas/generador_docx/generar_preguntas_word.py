# -*- coding: utf-8 -*-
"""
Script maestro para generar 'Preguntas_Sustentacion_SIGEPAC.docx'
"""
import os
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_header_styled(doc, text, level=1):
    h = doc.add_heading(level=level)
    h.paragraph_format.keep_with_next = True
    run = h.add_run(text)
    run.font.name = 'Calibri'
    
    if level == 1:
        h.paragraph_format.space_before = Pt(20)
        h.paragraph_format.space_after = Pt(6)
        run.font.size = Pt(16)
        run.bold = True
        run.font.color.rgb = RGBColor(27, 54, 93) # Navy
    elif level == 2:
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        run.font.size = Pt(13)
        run.bold = True
        run.font.color.rgb = RGBColor(41, 128, 185) # Steel Blue
    elif level == 3:
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(2)
        run.font.size = Pt(11)
        run.bold = True
        run.font.color.rgb = RGBColor(52, 73, 94) # Slate Blue
    return h

def add_question_card(doc, num, difficulty, question_text, answer_text, justification_text, file_location_text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    
    diff_lower = difficulty.lower()
    if "básica" in diff_lower:
        border_hex = "27AE60"
        bg_hex = "F4FBF7"
        badge_color = RGBColor(39, 174, 96)
    elif "avanzada" in diff_lower or "trampa" in diff_lower:
        border_hex = "C0392B"
        bg_hex = "FDF7F7"
        badge_color = RGBColor(192, 57, 43)
    else:
        border_hex = "2980B9"
        bg_hex = "F4F8FB"
        badge_color = RGBColor(41, 128, 185)
        
    set_cell_background(cell, bg_hex)
    set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/><w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/></w:tcBorders>')
    tcPr.append(borders)
    
    p_head = cell.paragraphs[0]
    p_head.paragraph_format.space_before = Pt(0)
    p_head.paragraph_format.space_after = Pt(2)
    
    r_badge = p_head.add_run(f"PREGUNTA {num}  [{difficulty.upper()}]\n")
    r_badge.font.name = 'Consolas'
    r_badge.font.size = Pt(9.0)
    r_badge.bold = True
    r_badge.font.color.rgb = badge_color
    
    r_q = p_head.add_run(f"«{question_text}»")
    r_q.font.name = 'Calibri'
    r_q.font.size = Pt(11.0)
    r_q.bold = True
    r_q.font.color.rgb = RGBColor(27, 54, 93)
    
    p_ans = cell.add_paragraph()
    p_ans.paragraph_format.space_before = Pt(4)
    p_ans.paragraph_format.space_after = Pt(3)
    p_ans.paragraph_format.line_spacing = 1.15
    
    r_lbl_ans = p_ans.add_run("Respuesta recomendada para el profesor:\n")
    r_lbl_ans.font.name = 'Calibri'
    r_lbl_ans.font.size = Pt(9.5)
    r_lbl_ans.bold = True
    r_lbl_ans.font.color.rgb = RGBColor(52, 73, 94)
    
    tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', answer_text)
    for token in tokens:
        if not token:
            continue
        if token.startswith('**') and token.endswith('**'):
            run = p_ans.add_run(token[2:-2])
            run.bold = True
            run.font.name = 'Calibri'
            run.font.size = Pt(10.0)
            run.font.color.rgb = RGBColor(30, 30, 30)
        elif token.startswith('*') and token.endswith('*'):
            run = p_ans.add_run(token[1:-1])
            run.italic = True
            run.font.name = 'Calibri'
            run.font.size = Pt(10.0)
            run.font.color.rgb = RGBColor(30, 30, 30)
        elif token.startswith('`') and token.endswith('`'):
            run = p_ans.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(9.0)
            run.font.color.rgb = RGBColor(160, 40, 40)
        else:
            run = p_ans.add_run(token)
            run.font.name = 'Calibri'
            run.font.size = Pt(10.0)
            run.font.color.rgb = RGBColor(40, 40, 40)
            
    if justification_text:
        p_just = cell.add_paragraph()
        p_just.paragraph_format.space_before = Pt(3)
        p_just.paragraph_format.space_after = Pt(2)
        p_just.paragraph_format.line_spacing = 1.15
        
        r_lbl_j = p_just.add_run("• Justificación Teórica: ")
        r_lbl_j.font.name = 'Calibri'
        r_lbl_j.font.size = Pt(9.0)
        r_lbl_j.bold = True
        r_lbl_j.font.color.rgb = RGBColor(70, 70, 70)
        
        r_j = p_just.add_run(justification_text)
        r_j.font.name = 'Calibri'
        r_j.font.size = Pt(9.0)
        r_j.font.color.rgb = RGBColor(70, 70, 70)
        
    if file_location_text:
        p_loc = cell.add_paragraph()
        p_loc.paragraph_format.space_before = Pt(1)
        p_loc.paragraph_format.space_after = Pt(2)
        p_loc.paragraph_format.line_spacing = 1.15
        
        r_lbl_l = p_loc.add_run("• Ubicación en el Proyecto: ")
        r_lbl_l.font.name = 'Calibri'
        r_lbl_l.font.size = Pt(9.0)
        r_lbl_l.bold = True
        r_lbl_l.font.color.rgb = RGBColor(70, 70, 70)
        
        r_l = p_loc.add_run(file_location_text)
        r_l.font.name = 'Consolas'
        r_l.font.size = Pt(8.5)
        r_l.font.color.rgb = RGBColor(120, 40, 40)
        
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)

def build_questions_doc():
    doc = Document()
    
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Encabezado
    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.space_before = Pt(0)
    p_inst.paragraph_format.space_after = Pt(2)
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run("UNIVERSIDAD DE PAMPLONA · INGENIERÍA DEL SOFTWARE III")
    r_inst.font.name = 'Calibri'
    r_inst.font.size = Pt(11)
    r_inst.bold = True
    r_inst.font.color.rgb = RGBColor(100, 100, 100)
    
    p_subinst = doc.add_paragraph()
    p_subinst.paragraph_format.space_before = Pt(0)
    p_subinst.paragraph_format.space_after = Pt(10)
    p_subinst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_subinst.add_run("Prof. Carlos Arturo Barrientos Suárez · Noviembre 2026")
    r_sub.font.name = 'Calibri'
    r_sub.font.size = Pt(9.5)
    r_sub.italic = True
    r_sub.font.color.rgb = RGBColor(120, 120, 120)
    
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(4)
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("BANCO MAESTRO DE PREGUNTAS Y RESPUESTAS PARA SUSTENTACIÓN")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(18)
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(27, 54, 93)
    
    p_subtitle = doc.add_paragraph()
    p_subtitle.paragraph_format.space_before = Pt(0)
    p_subtitle.paragraph_format.space_after = Pt(14)
    p_subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_subt = p_subtitle.add_run("24 Preguntas Estratégicas: 4 del Profesor + 20 de Preparación · Arquitectura Hexagonal y DDD")
    r_subt.font.name = 'Calibri'
    r_subt.font.size = Pt(11)
    r_subt.font.color.rgb = RGBColor(41, 128, 185)

    p_intro = doc.add_paragraph()
    p_intro.paragraph_format.space_after = Pt(12)
    p_intro.paragraph_format.line_spacing = 1.15
    r_in = p_intro.add_run("Esta guía reúne las 4 preguntas exactas planteadas por el profesor en la primera revisión junto con 20 preguntas estratégicas adicionales de dificultad básica, intermedia y avanzada. Las respuestas están estructuradas para ser expuestas de forma natural, segura y con rigor conceptual, acompañadas de su justificación teórica y la ubicación física de los archivos en el proyecto.")
    r_in.font.name = 'Calibri'
    r_in.font.size = Pt(10)
    r_in.font.color.rgb = RGBColor(50, 50, 50)

    # ----------------- PARTE 1: LAS 4 PREGUNTAS DEL PROFESOR -----------------
    add_header_styled(doc, "Parte 1: Las 4 Preguntas Formuladas por el Profesor", level=1)

    q1 = (
        1, "Dificultad: Básica",
        "¿Qué contiene la carpeta resources y qué hace cada archivo?",
        "Contiene 2 archivos de configuración en formato YAML que separan el entorno de desarrollo local del entorno de producción. `application.yml` es la configuración por defecto para trabajar en local: levanta el servicio en el puerto 8082, usa la base de datos H2 en memoria para no tener que instalar nada, habilita la consola web en `/h2-console`, fija la zona horaria en `America/Bogota` y le dice a Hibernate que actualice las tablas con `ddl-auto: update`. `application-prod.yml` es la configuración de producción: se activa con la variable de entorno `SPRING_PROFILES_ACTIVE=prod`, cambia H2 por un motor relacional como PostgreSQL o MySQL, toma las credenciales seguras del sistema (`DB_URL`, `DB_USER`, `DB_PASSWORD`) y apaga la consola web de H2 por seguridad.",
        "Principio de Independencia de Configuración (12-Factor App) y separación de entornos sin tocar código Java.",
        "src/main/resources/application.yml y src/main/resources/application-prod.yml"
    )

    q2 = (
        2, "Dificultad: Intermedia",
        "¿Dónde está el adaptador de la base de datos y cómo se llama el archivo?",
        "Están ubicados en la carpeta `infrastructure/adapters/out/persistence/`. No hay un solo archivo gigante porque por el Principio de Responsabilidad Única (SRP) cada entidad tiene su propio adaptador: `NegocioRepositoryAdapter.java` para los negocios y locales, `DeudaRepositoryAdapter.java` para las deudas y el control de concurrencia, `PagoRepositoryAdapter.java` para registrar pagos y sus aplicaciones, y `TransaccionSpringAdapter.java` para manejar las transacciones atómicas con Spring. Además, dentro de esa misma carpeta están las subcarpetas `repository/` con las interfaces de Spring Data JPA, `entity/` con las tablas JPA y `mapper/` con los traductores.",
        "Arquitectura Hexagonal (Adaptadores de Salida de Persistencia) y Principio de Responsabilidad Única (SRP).",
        "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/ (NegocioRepositoryAdapter.java, DeudaRepositoryAdapter.java, PagoRepositoryAdapter.java, TransaccionSpringAdapter.java)"
    )

    q3 = (
        3, "Dificultad: Intermedia / Trampa",
        "¿Qué hacen los puertos de salida en el dominio?",
        "Profesor, antes de responder debo hacer una precisión arquitectónica clave: en la Arquitectura Hexagonal estricta, los puertos de salida **NO están dentro del paquete `domain`**, sino en **`application/port/out`**. El dominio es el núcleo más puro y no sabe qué es persistir ni guardar. Es la capa de aplicación la que orquesta y define qué necesita del exterior. Lo que hacen estos puertos son interfaces Java (contratos abstractos) que declaran lo que el sistema necesita de la infraestructura (como `guardar()`, `buscarPorId()` o `ejecutarTransaccion()`). El servicio de aplicación usa el puerto para traer una entidad de la base de datos a memoria, le aplica las reglas del dominio y luego vuelve a usar el puerto para persistir el nuevo estado.",
        "Inversión de Dependencias (DIP): la aplicación define el contrato abstracto y la infraestructura se adapta a él.",
        "src/main/java/com/sigepac/administracion/application/port/out/ (NegocioRepositoryPort.java, DeudaRepositoryPort.java, PagoRepositoryPort.java, TransaccionPort.java)"
    )

    q4 = (
        4, "Dificultad: Intermedia",
        "¿Qué es un puerto de persistencia?",
        "Es una interfaz Java pura definida en la capa de aplicación (`application/port/out`) que declara los métodos que nuestro sistema necesita para interactuar con la base de datos (por ejemplo, `guardar`, `buscarPorId`, `buscarPorLocalActivo`), pero sin usar nada de SQL, tablas ni JPA. Su objetivo es desacoplar el negocio de la base de datos: el caso de uso solo conoce y llama a los métodos de esta interfaz, y luego un adaptador en la infraestructura (`NegocioRepositoryAdapter`) se encarga de implementar esa interfaz usando Spring Data JPA y Hibernate. Esto nos permite cambiar de motor de base de datos o probar todo en memoria sin tocar la lógica de negocio.",
        "Patrón Repository en Arquitectura Hexagonal y Principio de Inversión de Dependencias (DIP).",
        "src/main/java/com/sigepac/administracion/application/port/out/NegocioRepositoryPort.java, DeudaRepositoryPort.java, PagoRepositoryPort.java"
    )

    for item in [q1, q2, q3, q4]:
        add_question_card(doc, *item)

    # ----------------- PARTE 2: LAS 20 PREGUNTAS ESTRATÉGICAS -----------------
    add_header_styled(doc, "Parte 2: Las 20 Preguntas Clave para el Parcial Oral", level=1)

    questions_20 = [
        (
            5, "Dificultad: Básica",
            "¿Dónde están ubicados los casos de uso en el proyecto y cómo se representan en el código?",
            "Están en la carpeta `application/port/in`. En el código se representan como interfaces Java individuales que terminan con el sufijo `UseCase`, por ejemplo `RegistrarNegocioUseCase` o `RegistrarPagoUseCase`. Cada interfaz tiene un solo método principal para resolver una acción específica del usuario.",
            "Principio de Segregación de Interfaces (ISP): interfaces pequeñas y atómicas en vez de una interfaz gigante con decenas de métodos.",
            "src/main/java/com/sigepac/administracion/application/port/in/"
        ),
        (
            6, "Dificultad: Básica / Trampa",
            "¿Dónde está la entidad de usuarios y en qué tabla se guardan sus contraseñas en este microservicio?",
            "En este microservicio no existe ninguna entidad de usuarios ni se guardan contraseñas. De la autenticación y los usuarios se encarga el microservicio **AuthCore** (HU-1 a HU-7). Este servicio (`domain-service-sigepac`) solo administra los locales, deudas y pagos (HU-8 a HU-12), y únicamente confía en la identidad que viene firmada dentro del token JWT emitido por AuthCore.",
            "Desacoplamiento de límites de contexto (Bounded Contexts) en arquitectura de microservicios.",
            "src/main/java/com/sigepac/administracion/infrastructure/security/UsuarioAutenticado.java (solo representación en memoria del token)"
        ),
        (
            7, "Dificultad: Intermedia",
            "¿Qué es un Value Object (Objeto de Valor), en qué se diferencia de una Entidad y qué ejemplos tenemos en el código?",
            "Un Value Object es un objeto inmutable que describe una característica o medida y **no tiene un ID**; dos Value Objects son iguales si sus datos internos son idénticos (por ejemplo, `Dinero` o `CodigoLocal`). En cambio, una Entidad sí tiene un identificador único que la distingue a lo largo del tiempo aunque sus datos cambien (como `Negocio` o `Deuda`, que tienen un `Long id`).",
            "Domain-Driven Design (DDD) y erradicación del antipatrón Primitive Obsession mediante tipos fuertemente tipados.",
            "src/main/java/com/sigepac/administracion/domain/vo/ (Dinero.java, CodigoLocal.java, Periodo.java) frente a domain/model/ (Negocio.java)"
        ),
        (
            8, "Dificultad: Intermedia",
            "¿Qué hace la clase BeanConfig y por qué es tan importante en nuestra arquitectura?",
            "Es la **raíz de composición**. Como nuestras clases de dominio y aplicación son Java puro y no tienen anotaciones de Spring como `@Service`, `BeanConfig` es la clase de infraestructura que se encarga de instanciarlas manualmente (`new PagoService(...)`), entregarles los adaptadores que necesitan y registrarlas como beans dentro del contenedor de Spring.",
            "Principio de Inversión de Dependencias (DIP): preserva el núcleo agnóstico a cualquier framework de inyección.",
            "src/main/java/com/sigepac/administracion/infrastructure/config/BeanConfig.java"
        ),
        (
            9, "Dificultad: Intermedia",
            "¿Dónde vive la regla de negocio sobre cómo se reparte un pago entre varias deudas y cómo funciona?",
            "Vive en el servicio de dominio `AplicacionPagoService`. Funciona con una regla **FIFO**: toma las deudas pendientes del negocio y las ordena por período de la más antigua a la más reciente. Primero valida que el monto recibido no sea mayor a la deuda total, y luego va cubriendo deuda por deuda hasta que se agota el dinero del pago.",
            "Servicio de Dominio en DDD: regla multientidad pura que no pertenece a una sola entidad Deuda o Pago.",
            "src/main/java/com/sigepac/administracion/domain/service/AplicacionPagoService.java"
        ),
        (
            10, "Dificultad: Básica",
            "¿Cuál es la diferencia conceptual entre un Puerto de Entrada y un Puerto de Salida?",
            "El **Puerto de Entrada** es lo que el sistema **ofrece** hacia afuera (la API de casos de uso que llaman los controladores REST). El **Puerto de Salida** es lo que el sistema **necesita** del mundo exterior para poder operar (interfaces para guardar en base de datos, abrir transacciones o consultar el reloj del sistema).",
            "Arquitectura Hexagonal (Alistair Cockburn): Driving Ports (Entrada) vs Driven Ports (Salida).",
            "application/port/in/ y application/port/out/"
        ),
        (
            11, "Dificultad: Intermedia",
            "¿Por qué tenemos dos clases para negocio: Negocio.java y NegocioEntity.java? ¿No es duplicar trabajo?",
            "No es duplicación, es separación de responsabilidades. `Negocio.java` es el modelo del dominio puro, con las reglas del negocio y sin saber qué es una base de datos. `NegocioEntity.java` es la clase técnica de persistencia que lleva las anotaciones de Hibernate (`@Entity`, `@Table`, `@Column`). La clase `NegocioMapper` se encarga de traducir entre ambas para no ensuciar el dominio con JPA.",
            "Patrón Data Mapper (Semana 7) y aislamiento de tecnologías de persistencia fuera del dominio.",
            "domain/model/Negocio.java vs infrastructure/adapters/out/persistence/entity/NegocioEntity.java y persistence/mapper/NegocioMapper.java"
        ),
        (
            12, "Dificultad: Intermedia",
            "¿Por qué en la entidad Negocio hay dos métodos de creación: registrar() y reconstruir()?",
            "Porque representan dos momentos distintos del ciclo de vida. `registrar()` se usa cuando el negocio se crea por primera vez: valida los datos iniciales, lo pone en estado ACTIVO y deja el ID en `null` para que la base de datos lo asigne. `reconstruir()` lo usa el mapper para rehidratar en memoria un negocio que ya existía en la base de datos con su ID asignado, sin volver a ejecutar validaciones de primer registro.",
            "Patrón Factory Method aplicado a entidades de dominio ricas (Semana 7).",
            "src/main/java/com/sigepac/administracion/domain/model/Negocio.java"
        ),
        (
            13, "Dificultad: Intermedia",
            "¿Qué hace la clase RestExceptionHandler y por qué es necesaria?",
            "Es el manejador global de errores (`@RestControllerAdvice`). Su función es interceptar las excepciones que lanza el dominio (como `PagoExcedeSaldoException` o `LocalOcupadoException`) y traducirlas en el borde web a respuestas HTTP estándar con códigos claros (como 400, 404 o 409) acompañadas de un JSON estructurado (`ErrorResponse`).",
            "Adaptador de entrada web para traducción semántica de excepciones sin acoplar el dominio al protocolo HTTP.",
            "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/RestExceptionHandler.java"
        ),
        (
            14, "Dificultad: Intermedia",
            "¿Cómo se asegura la atomicidad en PagoService si la clase no tiene la anotación @Transactional de Spring?",
            "Se logra a través del puerto de salida `TransaccionPort`. En lugar de acoplar el servicio a Spring con una anotación, `PagoService` ejecuta su lógica dentro del método `transaccion.ejecutar(...)`. En producción, el adaptador `TransaccionSpringAdapter` le delega la transacción a Spring; y en pruebas, el doble `TransaccionDirecta` ejecuta el código directo sin base de datos.",
            "Inversión de Dependencias (DIP) y abstracción de transaccionalidad agnóstica al framework.",
            "application/port/out/TransaccionPort.java e infrastructure/adapters/out/persistence/TransaccionSpringAdapter.java"
        ),
        (
            15, "Dificultad: Avanzada / Trampa",
            "¿Cómo se conecta este servicio con AuthCore para validar el token en cada petición HTTP?",
            "No se conecta por HTTP con AuthCore en cada petición, porque sería lento y si AuthCore se cae, nadie podría cobrar. La validación se hace de forma **local en memoria** mediante criptografía simétrica (HS384). Ambos servicios comparten una clave secreta (`JWT_SECRET_BASE64`) y la clase `JwtTokenValidator` verifica matemáticamente la firma del token en microsegundos.",
            "Eliminación de puntos únicos de falla (SPOF), reducción de latencia de red y seguridad basada en tokens firmados.",
            "src/main/java/com/sigepac/administracion/infrastructure/security/JwtTokenValidator.java"
        ),
        (
            16, "Dificultad: Intermedia",
            "¿Cómo garantiza el sistema que dos negocios no ocupen el mismo local activo a la vez?",
            "Tiene dos barreras. Primero, en la lógica de aplicación se verifica que no haya otro negocio activo con ese código antes de crearlo. Y como garantía definitiva contra concurrencia, en la base de datos la tabla `negocio` tiene una restricción única (`uk_negocio_local_activo`) sobre la columna `local_activo`. Si dos altas llegan al mismo milisegundo, la base de datos rechaza la segunda con error de unicidad.",
            "Defensa en profundidad: validación a nivel de aplicación e integridad referencial garantizada por motor SQL.",
            "infrastructure/adapters/out/persistence/entity/NegocioEntity.java y domain/model/Negocio.java"
        ),
        (
            17, "Dificultad: Avanzada",
            "¿Cómo protegemos el sistema si dos cajeros intentan cobrar la misma deuda al mismo tiempo?",
            "Usamos **bloqueo optimista** con la anotación `@Version` en la entidad `DeudaEntity`. Cuando un cajero lee la deuda, se carga un número de versión. Si ambos intentan guardar al mismo tiempo, el primero actualiza la versión en la base de datos y el segundo recibe automáticamente un conflicto de concurrencia (HTTP 409) en lugar de pisar el saldo sin darse cuenta.",
            "Control de Concurrencia Optimista (Optimistic Locking) para evitar el problema de pérdida de actualización (Lost Update).",
            "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/entity/DeudaEntity.java y PagosConcurrentesTest.java"
        ),
        (
            18, "Dificultad: Intermedia",
            "¿Por qué los pagos no se pueden editar ni borrar, sino únicamente anular?",
            "Por una regla contable y de auditoría. Si permitiéramos borrar o editar un pago registrado, se perdería la trazabilidad del dinero y las deudas amortizadas quedarían desincronizadas. Al anular el pago, este se conserva en la base de datos con estado `ANULADO`, el sistema le devuelve el saldo correspondiente a cada deuda y queda el historial completo para auditorías.",
            "Inmutabilidad de asientos contables y auditoría histórica en el diseño del dominio.",
            "domain/model/Pago.java y application/service/PagoService.java"
        ),
        (
            19, "Dificultad: Avanzada / Trampa",
            "¿En qué tabla o columna de la base de datos se guarda el saldo pendiente total del negocio?",
            "En ninguna. El saldo pendiente no se guarda en ninguna tabla ni columna; **se calcula en caliente** cada vez que se consulta. El servicio `EstadoCuentaService` suma todas las deudas del negocio y les resta los pagos que no estén anulados. Así se garantiza matemáticamente que el saldo nunca se desincronice.",
            "Consistencia contable mediante valores calculados en caliente en lugar de persistencia redundante.",
            "src/main/java/com/sigepac/administracion/domain/service/EstadoCuentaService.java"
        ),
        (
            20, "Dificultad: Avanzada",
            "¿Qué es una prueba de contrato (ContractTest) en este proyecto y qué principio de SOLID demuestra?",
            "Demuestra el **Principio de Sustitución de Liskov (LSP)**. Es una prueba abstracta que define las reglas que debe cumplir cualquier repositorio. Esa misma prueba se corre contra el doble en memoria (`*EnMemoriaContractTest`) y contra la base de datos real con JPA (`*AdapterContractTest`). Al pasar ambas la misma prueba, demostramos que el repositorio en memoria puede sustituir perfectamente a la base de datos sin romper nada.",
            "Principio de Sustitución de Liskov (L de SOLID): subtipos e implementaciones intercambiables sin alterar corrección.",
            "src/test/java/com/sigepac/administracion/contract/ (NegocioRepositoryContractTest.java, DeudaRepositoryContractTest.java, PagoRepositoryContractTest.java)"
        ),
        (
            21, "Dificultad: Intermedia",
            "¿Qué hace la clase ArquitecturaHexagonalTest y con qué librería está construida?",
            "Está construida con **ArchUnit**. Es una prueba automatizada que analiza el bytecode compilado para vigilar que se cumplan las reglas de la arquitectura hexagonal. Por ejemplo, hace que el build de Maven falle si alguien agrega por error una anotación de Spring dentro del dominio, o si un controlador intenta llamar directamente a la persistencia.",
            "Pruebas de conformidad arquitectónica (Architecture Fitness Functions) ejecutadas en el ciclo CI/CD.",
            "src/test/java/com/sigepac/administracion/architecture/ArquitecturaHexagonalTest.java"
        ),
        (
            22, "Dificultad: Básica",
            "¿Qué diferencia hay entre un Command de la aplicación y un Request del controlador REST?",
            "El `Request` (como `NegocioRequest`) le pertenece a la infraestructura y mapea el cuerpo JSON que llega por HTTP. El `Command` (como `RegistrarNegocioCommand`) es un record inmutable que le pertenece a la aplicación. El controlador recibe el JSON, valida formatos y construye el comando para pasárselo al caso de uso, evitando acoplar la aplicación al formato web.",
            "Separación entre DTOs de capa web y comandos de aplicación.",
            "infrastructure/adapters/in/rest/dto/ frente a application/port/in/command/"
        ),
        (
            23, "Dificultad: Intermedia",
            "¿Por qué inyectamos un Clock en lugar de usar LocalDate.now() directamente en el código?",
            "Porque si usamos `LocalDate.now()`, el código queda atado a la fecha y hora real del computador y es imposible probar escenarios temporales. Al inyectar un `Clock`, en las pruebas unitarias podemos configurar un reloj simulado (con fecha congelada o en el pasado) para comprobar, por ejemplo, que el sistema rechace un pago con fecha futura en un milisegundo.",
            "Inversión de control y testabilidad temporal determinista.",
            "Configurado en infrastructure/config/BeanConfig.java e inyectado en application/service/PagoService.java"
        ),
        (
            24, "Dificultad: Intermedia",
            "Si el cliente nos pide migrar la base de datos de H2 a PostgreSQL, ¿cuántas clases de Java hay que modificar?",
            "Exactamente **CERO clases de código Java**. Solo se modifican 2 archivos de configuración: el `pom.xml` (para incluir la dependencia del driver de PostgreSQL) y el archivo `application-prod.yml` (para configurar la URL y credenciales de conexión). Todo el dominio, los casos de uso y los repositorios quedan intactos gracias a la arquitectura hexagonal.",
            "Aislamiento total del núcleo con respecto a la tecnología de base de datos (Semana 9 de ISIII).",
            "pom.xml y src/main/resources/application-prod.yml"
        )
    ]

    for item in questions_20:
        add_question_card(doc, *item)

    output_path = os.path.join(os.getcwd(), "Preguntas_Sustentacion_SIGEPAC.docx")
    print(f"Saving questions document to: {output_path}")
    doc.save(output_path)
    print("QUESTIONS DOCUMENT CREATED SUCCESSFULLY!")

if __name__ == "__main__":
    build_questions_doc()
