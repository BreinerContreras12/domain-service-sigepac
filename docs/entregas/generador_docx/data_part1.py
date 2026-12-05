# -*- coding: utf-8 -*-
from data_helpers import add_header_styled, add_paragraph_styled, add_callout_box, add_file_card

def build_section_root_and_docs(doc):
    add_header_styled(doc, "1. Raíz del Proyecto y Configuración Global", level=1)
    add_paragraph_styled(doc, "Archivos de arranque, gestión de compilación con Maven, control de versiones y utilidades para pruebas de endpoints.")
    
    files = [
        (1, ".gitattributes", ".gitattributes", "Control de Versiones",
         "Normaliza el tratamiento de los fines de línea (CRLF para Windows y LF para Unix/Linux) en todo el repositorio Git. Evita discrepancias en hashes de commits al colaborar entre diferentes sistemas operativos.",
         "Garantiza que los scripts de ejecución y archivos fuente mantengan consistencia entre entornos locales y servidores de despliegue."),
        (2, ".gitignore", ".gitignore", "Control de Versiones",
         "Especifica intencionalmente qué archivos y carpetas locales no deben rastrearse en el repositorio (directorio `/target/` de compilación de Maven, archivos `.class`, directorios de IDEs como `.idea/` o `.vscode/`, y variables de entorno secretas).",
         "Protege la seguridad del proyecto asegurando que archivos con secretos o binarios pesados nunca sean expuestos en Git."),
        (3, "pom.xml", "pom.xml", "Descriptor de Construcción Maven",
         "Project Object Model. Define la versión de Java (17+), el parent de Spring Boot (3.5.6), las dependencias de producción (Spring Web, Spring Data JPA, Spring Security, JJWT 0.12.6, PostgreSQL, H2) y dependencias de prueba (JUnit 5, MockMvc, ArchUnit 1.3.0).",
         "Configura los plugins de compilación (`maven-compiler-plugin`) y pruebas (`maven-surefire-plugin`). Si se introduce una violación arquitectónica, Maven falla el proceso de build."),
        (4, "README.md", "README.md", "Documentación Técnica Central",
         "Documento maestro del backend. Contiene el estado del proyecto (70 pruebas en verde), el mapeo pedagógico de las Semanas 5, 6 y 7, el listado de endpoints REST con sus historias de usuario (HU-8 a HU-12), las 10 decisiones de diseño consensuadas y la guía de arranque.",
         "Es el punto de referencia conceptual que unifica la visión técnica del equipo frente a los profesores y revisores."),
        (5, "requests.http", "requests.http", "Herramienta de Pruebas de API",
         "Archivo ejecutable para la extensión REST Client (VS Code / IntelliJ). Permite enviar peticiones HTTP autenticadas con Bearer JWT a cada endpoint del sistema (`POST /api/negocios`, `POST /api/pagos`, `GET /api/negocios/1/estado-cuenta`).",
         "Conecta directamente con los controladores REST en `infrastructure/adapters/in/rest`, permitiendo probar el sistema completo de punta a punta sin necesidad de Postman."),
        (6, "test.html", "test.html", "Soporte de Generación de Informes",
         "Archivo HTML de prueba utilizado para verificar y depurar los scripts de generación de reportes en PDF y maquetación de entregas.",
         "Utilidad auxiliar de soporte local para renderizado visual.")
    ]
    for item in files:
        add_file_card(doc, *item)

def build_section_docs_entregas(doc):
    add_header_styled(doc, "2. Documentación Académica y Entregas (docs/entregas/)", level=1)
    add_paragraph_styled(doc, "Entregables oficiales para las Semanas 9 y 10 de Ingeniería del Software III, orientados al análisis comparativo de metodologías y gestión de deuda técnica.")
    
    files = [
        (7, "export_to_docx.py", "docs/entregas/export_to_docx.py", "Script de Automatización",
         "Script en Python que utiliza la librería `python-docx` para compilar los borradores en Markdown a documentos formales de Microsoft Word con estilos universitarios limpios.",
         "Herramienta de integración documental para exportar los informes académicos sin pérdida de formato."),
        (8, "generate_pdf.py", "docs/entregas/generate_pdf.py", "Script de Automatización",
         "Script en Python para renderizar los resúmenes y fichas de cambio a formato PDF estándar de distribución.",
         "Generación de reportes estáticos para sustentación rápida."),
        (9, "RESUMEN_SUSTENTACION.pdf", "docs/entregas/RESUMEN_SUSTENTACION.pdf", "Documento de Sustentación",
         "Guía ejecutiva en formato PDF que resume en dos páginas los puntos centrales que el profesor evalúa en el parcial: diferencias Cascada vs RUP, resultados de los 3 cambios de alcance y deudas técnicas.",
         "Material de repaso rápido para el estudiante antes de la sustentación oral."),
        (10, "RESUMEN_SUSTENTACION.txt", "docs/entregas/RESUMEN_SUSTENTACION.txt", "Guía Textual de Preguntas",
         "Transcripción completa con argumentos tipo 'machete pedagógico' para responder preguntas capciosas del profesor Barrientos sobre impacto de cambios y arquitectura.",
         "Repositorio de respuestas preparadas para la sustentación oral."),
        (11, "Semana_9_Comparativo_Clasico_Actual.docx", "docs/entregas/Semana_9_Comparativo_Clasico_Actual.docx", "Informe Formal Semana 9",
         "Informe académico de 4 páginas con la justificación formal del ciclo RUP (fases de Inicio, Elaboración, Construcción y Transición) aplicado al proyecto SIGEPAC y la matriz comparativa de impacto frente a Cascada y Arquitectura Hexagonal.",
         "Entregable calificado de la Semana 9."),
        (12, "Semana_9_Comparativo_Clasico_Actual.md", "docs/entregas/Semana_9_Comparativo_Clasico_Actual.md", "Fuente Markdown Semana 9",
         "Código fuente en Markdown del informe comparativo de metodologías y principios SOLID.",
         "Documento fuente versionado en Git."),
        (13, "Taller_9_Ficha_Cambio_Alcance.docx", "docs/entregas/Taller_9_Ficha_Cambio_Alcance.docx", "Ficha Oficial Taller 9",
         "Documento formal diligenciado con las 3 fichas oficiales de cambio de alcance: Cambio 1 (10% descuento por pronto pago en dominio), Cambio 2 (migración H2 a PostgreSQL en infraestructura) y Cambio 3 (categorización de locales).",
         "Demuestra cuantitativamente que el Cambio 2 costó exactamente 0 clases Java modificadas gracias a la arquitectura hexagonal."),
        (14, "Taller_9_Ficha_Cambio_Alcance.md", "docs/entregas/Taller_9_Ficha_Cambio_Alcance.md", "Fuente Markdown Taller 9",
         "Versión editable en Markdown de las matrices de clases impactadas por cada tipo de cambio de alcance.",
         "Documento fuente versionado."),
        (15, "Semana_10_Backlog_Arquitectonico.docx", "docs/entregas/Semana_10_Backlog_Arquitectonico.docx", "Informe Formal Semana 10",
         "Documento formal sobre Deuda Técnica (Cuadrante de Fowler), especificación de 2 Spikes de investigación con timebox (Flyway vs Liquibase y Concurrencia de Pagos) y Backlog priorizado para 2 Sprints.",
         "Entregable calificado de la Semana 10 con la Definición de Terminado (DoD)."),
        (16, "Semana_10_Backlog_Arquitectonico.md", "docs/entregas/Semana_10_Backlog_Arquitectonico.md", "Fuente Markdown Semana 10",
         "Fuente Markdown del análisis de deuda técnica prudente/deliberada y tarjetas de Trello.",
         "Documento fuente versionado.")
    ]
    for item in files:
        add_file_card(doc, *item)

def build_section_resources_and_entry(doc):
    add_header_styled(doc, "3. Recursos y Punto de Entrada (resources/ y Main)", level=1)
    
    files = [
        (17, "application.yml", "src/main/resources/application.yml", "Configuración de Desarrollo",
         "Configuración por defecto de Spring Boot: puerto 8082, base de datos H2 en memoria (`jdbc:h2:mem:sigepac`), dialecto SQL, habilitación de consola H2 en `/h2-console`, zona horaria `America/Bogota` y logging detallado.",
         "Leído automáticamente por Spring Boot al arrancar sin perfiles activos. Conecta los adaptadores JPA con la base de datos de pruebas."),
        (18, "application-prod.yml", "src/main/resources/application-prod.yml", "Configuración de Producción",
         "Configuración para despliegue productivo: utiliza variables de entorno (`DB_URL`, `DB_USER`, `DB_PASSWORD`), activa el driver de PostgreSQL, deshabilita la consola H2 y ajusta el pool de conexiones HikariCP.",
         "Se activa con `SPRING_PROFILES_ACTIVE=prod`. Demuestra la independencia tecnológica: el código no cambia al pasar a producción."),
        (19, "DomainServiceApplication.java", "src/main/java/com/sigepac/administracion/DomainServiceApplication.java", "Punto de Entrada Spring Boot",
         "Clase bootstrap que contiene el método `public static void main(String[] args)`. Lleva la anotación `@SpringBootApplication` para escanear componentes de infraestructura e iniciar el contenedor de Spring.",
         "Es el disparador que arranca el framework. A partir de aquí, Spring delega el ensamblado a `BeanConfig` sin tocar el núcleo de dominio.")
    ]
    for item in files:
        add_file_card(doc, *item)
