# -*- coding: utf-8 -*-
from data_helpers import add_header_styled, add_paragraph_styled, add_callout_box, add_file_card

def build_section_infrastructure(doc):
    add_header_styled(doc, "6. Capa de Infraestructura (infrastructure/ — El Borde Tecnológico)", level=1)
    add_paragraph_styled(doc, "Implementa los detalles técnicos del sistema: controladores HTTP/REST, persistencia con Spring Data JPA, entidades relacionales de base de datos, seguridad JWT y la raíz de composición (`BeanConfig`). Esta capa puede cambiarse (ej. migrar de base de datos) sin tocar una sola línea del dominio ni de la aplicación.")
    
    # ----------------- ADAPTADORES REST -----------------
    add_header_styled(doc, "6.1 Adaptadores de Entrada REST (infrastructure/adapters/in/rest/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Adaptadores Web y Manejo Global de Errores", [
        "Un **Adaptador de Entrada (Driving Adapter)** traduce las señales del protocolo de transporte (en este caso peticiones HTTP con cuerpos JSON) hacia el lenguaje interno de la aplicación (Comandos y Puertos de Entrada).",
        "**Responsabilidades de un Controlador Hexagonal:**",
        "• No contiene lógica de negocio ni valida reglas financieras.",
        "• Recibe el DTO web (`NegocioRequest`), lo desempaqueta y construye un comando inmutable (`RegistrarNegocioCommand`).",
        "• Llama al caso de uso a través de su **interfaz** (`RegistrarNegocioUseCase`).",
        "• Toma el resultado de dominio, lo convierte en un DTO de respuesta (`NegocioResponse`) y responde con el código HTTP apropiado (`201 Created`, `200 OK`).",
        "**El papel de `@RestControllerAdvice` (`RestExceptionHandler`):**",
        "Desacopla totalmente el dominio del protocolo HTTP. Cuando el dominio lanza `NegocioConSaldoException` o `LocalOcupadoException`, esta clase intercepta la excepción en el borde y la traduce de forma limpia a un código HTTP (`409 Conflict`, `404 Not Found`, `400 Bad Request`) con un JSON estructurado (`ErrorResponse`)."
    ])
    
    rest_files = [
        (80, "NegocioController.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/NegocioController.java", "Controlador REST",
         "Expone la ruta `/api/negocios`. Mapea `POST` para creación, `PUT /{id}` para edición, `DELETE /{id}` para baja lógica, `GET /{id}` para consulta individual, `GET /{id}/estado-cuenta` para balance y `GET` con query params para listado/búsqueda paginada.",
         "Inyecta únicamente interfaces de casos de uso (`RegistrarNegocioUseCase`, `EditarNegocioUseCase`, etc.)."),
        (81, "DeudaController.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/DeudaController.java", "Controlador REST",
         "Expone `/api/negocios/{negocioId}/deudas` (`POST`) para cargar deudas y `/api/deudas/{id}` (`PUT`) para actualizar el valor total de una deuda.",
         "Inyecta `RegistrarDeudaUseCase` y `ActualizarDeudaUseCase`."),
        (82, "PagoController.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/PagoController.java", "Controlador REST",
         "Expone `/api/negocios/{negocioId}/pagos` (`POST`) para registrar cobros y `/api/pagos/{id}/anulacion` (`POST`) para revertir pagos.",
         "Inyecta `RegistrarPagoUseCase` y `AnularPagoUseCase`."),
        (83, "RestExceptionHandler.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/RestExceptionHandler.java", "Manejador Global de Excepciones",
         "Clase con anotación `@RestControllerAdvice`. Captura excepciones de dominio y del sistema y las convierte a códigos HTTP estándar: `404` para `NoEncontradoException`, `409` para `DuplicadoException`, `PagoExcedeSaldoException`, `NegocioConSaldoException`, `400` para `ValorInvalidoException` y `500` para errores no controlados.",
         "Garantiza que la API devuelva siempre un JSON homogéneo (`ErrorResponse`) ante cualquier fallo.")
    ]
    for item in rest_files:
        add_file_card(doc, *item)
        
    # ----------------- DTOS WEB -----------------
    add_header_styled(doc, "6.2 DTOs de Entrada y Salida (adapters/in/rest/dto/)", level=2)
    
    dto_files = [
        (84, "NegocioRequest.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/NegocioRequest.java", "DTO JSON Request",
         "Record que mapea el cuerpo JSON para crear o editar un negocio: nombre, local, documentoPropietario, nombrePropietario y telefonoPropietario.",
         "Deserializado por Jackson desde peticiones HTTP."),
        (85, "NegocioResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/NegocioResponse.java", "DTO JSON Response",
         "Record que transporta los datos públicos de un negocio devueltos al frontend.",
         "Construido a partir de la entidad `Negocio` mediante método de fábrica `de(Negocio)`."),
        (86, "DeudaRequest.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/DeudaRequest.java", "DTO JSON Request",
         "Record con los datos para facturar una deuda: concepto ('ADMINISTRACION' / 'ALQUILER'), año, mes y valor monetario.",
         "Entrada de `DeudaController.crear()`."),
        (87, "DeudaUpdateRequest.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/DeudaUpdateRequest.java", "DTO JSON Request",
         "Record con el campo numérico `valor` para rectificar el importe de una deuda.",
         "Entrada de `DeudaController.actualizar()`."),
        (88, "DeudaResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/DeudaResponse.java", "DTO JSON Response",
         "Record que serializa la ficha de una deuda: ID, negocioId, concepto, período, valor total, pagado, saldo pendiente y estado.",
         "Respuesta de endpoints de deudas."),
        (89, "PagoRequest.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/PagoRequest.java", "DTO JSON Request",
         "Record con los datos de pago: fecha (en formato ISO 'YYYY-MM-DD') y monto económico.",
         "Entrada de `PagoController.pagar()`."),
        (90, "PagoResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/PagoResponse.java", "DTO JSON Response",
         "Record que representa un pago: ID, negocioId, fecha, monto, estado y desglose de amortizaciones por deuda.",
         "Respuesta de consulta y anulación de pagos."),
        (91, "ComprobantePagoResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/ComprobantePagoResponse.java", "DTO JSON Response",
         "Record que representa el comprobante contable: recibo del pago, saldo anterior del negocio, nuevo saldo restante y deudas amortizadas.",
         "Respuesta HTTP 201 Created devuelta al registrar un pago exitoso."),
        (92, "EstadoCuentaResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/EstadoCuentaResponse.java", "DTO JSON Response",
         "Record que serializa el balance financiero completo: negocio, listado de deudas con detalle, listado de pagos y saldo total pendiente a la fecha.",
         "Respuesta de `GET /api/negocios/{id}/estado-cuenta`."),
        (93, "ResumenNegocioResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/ResumenNegocioResponse.java", "DTO JSON Response",
         "Record que empaqueta un negocio de forma resumida junto con su saldo pendiente calculado.",
         "Elemento individual dentro de las listas paginadas de negocios."),
        (94, "PaginaNegociosResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/PaginaNegociosResponse.java", "DTO JSON Response",
         "Record envoltorio para listados paginados: array de `elementos`, `pagina`, `tamano`, `totalPaginas` y `totalElementos`.",
         "Respuesta del endpoint unificado de búsqueda y listado."),
        (95, "ErrorResponse.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/in/rest/dto/ErrorResponse.java", "DTO JSON Error",
         "Estructura estándar de errores: código de estado HTTP (`status`), mensaje explicativo del problema (`mensaje`) y marca de tiempo (`timestamp`).",
         "Emitido por `RestExceptionHandler` ante cualquier fallo.")
    ]
    for item in dto_files:
        add_file_card(doc, *item)
        
    # ----------------- ADAPTADORES DE PERSISTENCIA -----------------
    add_header_styled(doc, "6.3 Adaptadores de Salida de Persistencia (adapters/out/persistence/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Adaptadores de Salida y Aislamiento de Persistencia", [
        "Un **Adaptador de Salida (Driven Adapter)** es la clase que implementa físicamente un puerto de salida definido en la aplicación (`implements NegocioRepositoryPort`).",
        "**El papel del Patrón Mapper (Semana 7):**",
        "¿Por qué no le pusimos anotaciones de Hibernate (`@Entity`, `@Table`, `@Column`, `@Id`) a la clase `Negocio` del dominio?",
        "Porque si lo hiciéramos, el dominio quedaría atado de por vida a la base de datos relacional y a la librería de Jakarta/Hibernate. Para evitarlo, creamos dos clases separadas:",
        "1. La clase pura del dominio (`domain.model.Negocio`), sin frameworks.",
        "2. La entidad JPA de persistencia (`NegocioEntity`), con todas las anotaciones de base de datos.",
        "3. El traductor bidireccional (`NegocioMapper`), que convierte de `Negocio` a `NegocioEntity` y viceversa.",
        "**Bloqueo Optimista (`@Version`):** Las entidades JPA llevan una columna de versión para evitar que dos cajeros cobren la misma deuda al mismo tiempo sin darse cuenta.",
        "**Restricción inteligente de local activo:** La tabla `negocio` tiene una restricción única sobre la columna `local_activo`. Cuando un negocio está activo, `local_activo = 'L-101'`. Al darse de baja, pasa a `null`. Como en SQL los `null` no colisionan en índices únicos, la base de datos garantiza automáticamente que solo haya un negocio activo por local físico sin bloquear el historial de inactivos."
    ])
    
    persistence_adapter_files = [
        (96, "NegocioRepositoryAdapter.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/NegocioRepositoryAdapter.java", "Adaptador JPA",
         "Implementa `NegocioRepositoryPort`. Lleva anotaciones `@Component` y `@Transactional`. Utiliza `NegocioJpaRepository` para ejecutar operaciones en base de datos y `NegocioMapper` para transformar entre `Negocio` y `NegocioEntity`.",
         "Conecta los casos de uso de negocios con la base de datos relacional."),
        (97, "DeudaRepositoryAdapter.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/DeudaRepositoryAdapter.java", "Adaptador JPA",
         "Implementa `DeudaRepositoryPort`. Realiza consultas de deudas por negocio, guarda listas de deudas modificadas en lote y maneja excepciones de versión para concurrencia.",
         "Persiste el balance de obligaciones tributarias y de arriendo."),
        (98, "PagoRepositoryAdapter.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/PagoRepositoryAdapter.java", "Adaptador JPA",
         "Implementa `PagoRepositoryPort`. Guarda los registros de pago y sus aplicaciones asociadas a través de `PagoJpaRepository`.",
         "Persiste los comprobantes y desgloses de abonos contables."),
        (99, "TransaccionSpringAdapter.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/TransaccionSpringAdapter.java", "Adaptador Transaccional",
         "Implementa `TransaccionPort`. Utiliza la clase `TransactionOperations` de Spring Framework para ejecutar lambdas dentro de una transacción física administrada por el contenedor.",
         "Permite que la aplicación mantenga atomicidad sin importar librerías de Spring.")
    ]
    for item in persistence_adapter_files:
        add_file_card(doc, *item)
        
    # ----------------- ENTIDADES JPA -----------------
    add_header_styled(doc, "6.4 Entidades Relacionales JPA (persistence/entity/)", level=2)
    
    entity_files = [
        (100, "NegocioEntity.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/entity/NegocioEntity.java", "Entidad JPA",
         "Tabla relacional `negocio`. Contiene campos: `id` (IDENTITY), `nombre`, `local_codigo`, `local_activo` (con restricción única `uk_negocio_local_activo`), `documento_propietario`, `nombre_propietario`, `telefono_propietario`, `estado` y `version` (`@Version` para bloqueo optimista).",
         "Mapea directamente contra las tablas físicas de la base de datos."),
        (101, "DeudaEntity.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/entity/DeudaEntity.java", "Entidad JPA",
         "Tabla relacional `deuda`. Contiene campos: `id`, `negocio_id`, `concepto`, `anio`, `mes`, `valor`, `pagado` y `version`. Posee restricción única compuesta `uk_deuda_negocio_concepto_periodo` sobre `(negocio_id, concepto, anio, mes)`.",
         "Impide que a nivel de base de datos se registren dos deudas del mismo tipo para el mismo período."),
        (102, "PagoEntity.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/entity/PagoEntity.java", "Entidad JPA",
         "Tabla relacional `pago`. Contiene `id`, `negocio_id`, `fecha`, `monto`, `estado`, `version` y una colección `@ElementCollection` con la tabla secundaria `pago_aplicacion`.",
         "Almacena la cabecera del pago y el detalle de cada imputación."),
        (103, "AplicacionPagoEmbeddable.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/entity/AplicacionPagoEmbeddable.java", "Objeto Embebible JPA",
         "Clase con anotación `@Embeddable`. Modela una fila en la tabla `pago_aplicacion`: `deudaId` y `montoAplicado`.",
         "Forma parte de la relación de detalles del pago.")
    ]
    for item in entity_files:
        add_file_card(doc, *item)
        
    # ----------------- MAPPERS Y REPOSITORIOS -----------------
    add_header_styled(doc, "6.5 Mappers y Repositorios Spring Data (mapper/ y repository/)", level=2)
    
    map_rep_files = [
        (104, "NegocioMapper.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/mapper/NegocioMapper.java", "Mapper Bidireccional",
         "Clase estática utilitaria. Traduce de `NegocioEntity` al modelo de dominio `Negocio` (usando `Negocio.reconstruir()`), y copia atributos de `Negocio` hacia `NegocioEntity` para persistencia.",
         "Asegura la separación total de conceptos entre dominio y JPA."),
        (105, "DeudaMapper.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/mapper/DeudaMapper.java", "Mapper Bidireccional",
         "Traduce de `DeudaEntity` a `Deuda` (vía `Deuda.reconstruir()`) y viceversa, convirtiendo entre `BigDecimal` y el Value Object `Dinero`.",
         "Mantiene la pureza de tipos monetarios en el núcleo."),
        (106, "PagoMapper.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/mapper/PagoMapper.java", "Mapper Bidireccional",
         "Traduce entre `PagoEntity` y `Pago`, incluyendo la lista de aplicaciones amortizadas y las conversiones de estado.",
         "Conecta la persistencia de pagos con el dominio."),
        (107, "NegocioJpaRepository.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/repository/NegocioJpaRepository.java", "Interfaz Spring Data",
         "Interfaz que extiende `JpaRepository<NegocioEntity, Long>` y `JpaSpecificationExecutor<NegocioEntity>`. Define consultas derivadas: `findByLocalActivo(String local)`.",
         "Spring Data genera en runtime las consultas SQL y transacciones de base de datos."),
        (108, "DeudaJpaRepository.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/repository/DeudaJpaRepository.java", "Interfaz Spring Data",
         "Interfaz `JpaRepository<DeudaEntity, Long>`. Define consultas: `findByNegocioIdOrderByAnioAscMesAsc(Long negocioId)` y `findByNegocioIdAndConceptoAndAnioAndMes(...)`.",
         "Permite traer deudas ordenadas de la más antigua a la más nueva directamente desde SQL."),
        (109, "PagoJpaRepository.java", "src/main/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/repository/PagoJpaRepository.java", "Interfaz Spring Data",
         "Interfaz `JpaRepository<PagoEntity, Long>`. Define consulta `findByNegocioIdOrderByFechaDesc(Long negocioId)`.",
         "Recupera el historial de pagos de un comerciante.")
    ]
    for item in map_rep_files:
        add_file_card(doc, *item)
        
    # ----------------- CONFIG Y SEGURIDAD -----------------
    add_header_styled(doc, "6.6 Raíz de Composición y Seguridad JWT (config/ y security/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: La Raíz de Composición (BeanConfig) y Seguridad JWT", [
        "**Raíz de Composición (Composition Root - Semana 5):**",
        "En `BeanConfig.java`, la capa de infraestructura instancia explícitamente los servicios de aplicación (`new PagoService(...)`) inyectándoles sus dependencias (`NegocioRepositoryPort`, `Clock`, etc.).",
        "Esto demuestra el **Principio de Inversión de Dependencias**: el framework de Spring no invade el código de negocio; la infraestructura actúa como el ensamblador exterior que conecta las piezas.",
        "**Seguridad e Integración con AuthCore:**",
        "• **Autenticación sin Estado (Stateless):** La aplicación no guarda sesiones en memoria ni emite cookies. Cada petición HTTP debe acompañarse con el encabezado `Authorization: Bearer <token>` emitido por AuthCore.",
        "• **Validación Criptográfica Local (HS384):** El microservicio **NUNCA llama a AuthCore por HTTP en cada petición**. Ambos servicios comparten un secreto de al menos 48 bytes (`JWT_SECRET_BASE64`). `JwtTokenValidator` verifica matemáticamente la firma del token en memoria en microsegundos.",
        "• **Autorización Estricta:** Todas las rutas bajo `/api/**` exigen obligatoriamente el rol `ROLE_ADMIN`. Si el usuario no tiene token recibe 401; si tiene token pero es solo `ROLE_USER` recibe 403."
    ])
    
    sec_files = [
        (110, "BeanConfig.java", "src/main/java/com/sigepac/administracion/infrastructure/config/BeanConfig.java", "Raíz de Composición",
         "Clase `@Configuration` de Spring. Declara los `@Bean` de los servicios puros: `negocioService(...)`, `deudaService(...)`, `pagoService(...)`, `consultarEstadoCuentaService(...)`, `buscarNegociosService(...)` y el `Clock` del sistema configurado con la zona horaria del archivo YAML.",
         "Es el pegamento del sistema: conecta los puertos de salida con sus adaptadores y se los entrega a los servicios sin ensuciar el dominio con anotaciones de Spring."),
        (111, "SecurityConfig.java", "src/main/java/com/sigepac/administracion/infrastructure/security/SecurityConfig.java", "Configuración Spring Security",
         "Define el `SecurityFilterChain`: deshabilita CSRF (API stateless), configura CORS, exige autenticación y rol `ADMIN` en `/api/**`, configura manejadores de error 401/403 en JSON y añade el filtro `JwtAuthenticationFilter` antes del filtro estándar.",
         "Establece las políticas de acceso y protección de la API."),
        (112, "JwtAuthenticationFilter.java", "src/main/java/com/sigepac/administracion/infrastructure/security/JwtAuthenticationFilter.java", "Filtro de Seguridad HTTP",
         "Filtro que extiende `OncePerRequestFilter`. Intercepta cada petición HTTP, extrae la cabecera `Authorization: Bearer <token>`, delega la validación a `JwtTokenValidator` y, si el token es legítimo, registra al `UsuarioAutenticado` en el `SecurityContextHolder` de Spring.",
         "Puerta de entrada de la seguridad del sistema."),
        (113, "JwtTokenValidator.java", "src/main/java/com/sigepac/administracion/infrastructure/security/JwtTokenValidator.java", "Validador Criptográfico Local",
         "Verifica la firma del token usando la clave compartida con AuthCore (algoritmo HMAC-SHA384). Comprueba que el secreto tenga mínimo 48 bytes, verifica fechas con tolerancia de 30 segundos (`clockSkewSeconds`) y extrae `sub` (nombre de usuario), `uid` y roles.",
         "No hace llamadas de red: validación matemática pura de alta velocidad."),
        (114, "JwtProperties.java", "src/main/java/com/sigepac/administracion/infrastructure/security/JwtProperties.java", "Propiedades de Configuración",
         "Record con `@ConfigurationProperties(prefix = \"jwt\")`. Mapea la variable de entorno `JWT_SECRET_BASE64` hacia una propiedad fuertemente tipada en Spring.",
         "Si la variable de entorno no existe o está en blanco, la aplicación se niega a arrancar por seguridad."),
        (115, "UsuarioAutenticado.java", "src/main/java/com/sigepac/administracion/infrastructure/security/UsuarioAutenticado.java", "Modelo de Seguridad en Memoria",
         "Record que modela la identidad del usuario extraída del JWT: nombre de usuario (`username`), ID numérico (`idUsuario`) y lista de roles (`roles`).",
         "Representa quién hizo la petición sin requerir una tabla de usuarios en este microservicio.")
    ]
    for item in sec_files:
        add_file_card(doc, *item)

def build_section_tests(doc):
    add_header_styled(doc, "7. Suite de Pruebas Automatizadas (src/test/java/ — 31 Archivos)", level=1)
    add_paragraph_styled(doc, "Estrategia integral de verificación. Cubre desde pruebas unitarias puras de milisegundos en dominio y aplicación, pasando por pruebas de arquitectura con ArchUnit y pruebas de contrato (LSP), hasta pruebas completas de integración web y concurrencia.")
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Pruebas de Contrato y Principio de Sustitución de Liskov (LSP)", [
        "El **Principio de Sustitución de Liskov (LSP - la 'L' de SOLID)** establece que cualquier implementación de una abstracción debe poder reemplazar a otra sin alterar la corrección del programa.",
        "**¿Cómo se demuestra en este proyecto?**",
        "Creamos una prueba de contrato abstracta (`NegocioRepositoryContractTest`, `DeudaRepositoryContractTest`, `PagoRepositoryContractTest`) que define la suite completa de verificación de comportamiento que cualquier repositorio debe satisfacer.",
        "Luego, **dos implementaciones completamente distintas** ejecutan exactamente la misma suite:",
        "1. `NegocioRepositoryEnMemoriaContractTest` (corre contra el doble en memoria basado en un `ConcurrentHashMap` de Java).",
        "2. `NegocioRepositoryAdapterContractTest` (corre contra el adaptador JPA real sobre la base de datos SQL H2).",
        "Al pasar ambas implementaciones las mismas pruebas, se demuestra científicamente que el doble en memoria es un sustituto 100% fiel de la base de datos, lo que permite que las 70 pruebas del núcleo corran en 50 milisegundos sin levantar contenedores."
    ])
    
    test_files = [
        (116, "ArquitecturaHexagonalTest.java", "src/test/java/com/sigepac/administracion/architecture/ArquitecturaHexagonalTest.java", "Pruebas de Arquitectura (ArchUnit)",
         "Pruebas automáticas con ArchUnit que auditan el bytecode compilado. Verifican que el dominio no dependa de aplicación ni de infraestructura, que el dominio no conozca frameworks, que los puertos de salida sean interfaces y que los controladores no conozcan la persistencia.",
         "Garantiza que la arquitectura no sea solo un diagrama, sino una regla inviolable de compilación."),
        (117, "DineroTest.java", "src/test/java/com/sigepac/administracion/domain/DineroTest.java", "Prueba Unitaria de Dominio",
         "Prueba sumas, restas, precisiones a 2 decimales, inmutabilidad y validación de montos no negativos en `Dinero`.",
         "Verifica la corrección del Value Object financiero."),
        (118, "ValoresTest.java", "src/test/java/com/sigepac/administracion/domain/ValoresTest.java", "Prueba Unitaria de Dominio",
         "Prueba validaciones, normalizaciones a mayúsculas y restricciones de `CodigoLocal`, `Periodo`, `Documento` y `Propietario`.",
         "Comprueba las reglas de los Value Objects."),
        (119, "NegocioTest.java", "src/test/java/com/sigepac/administracion/domain/NegocioTest.java", "Prueba Unitaria de Dominio",
         "Prueba el ciclo de vida de `Negocio`: creación con `registrar()`, edición, aseguramiento de estado activo y rechazo de baja lógica si tiene saldo pendiente.",
         "Verifica los métodos de comportamiento de la entidad principal."),
        (120, "DeudaTest.java", "src/test/java/com/sigepac/administracion/domain/DeudaTest.java", "Prueba Unitaria de Dominio",
         "Prueba cálculo de saldos, cambios de estado a PAGADA, amortizaciones y la prohibición de reducir el valor por debajo de lo ya pagado.",
         "Valida la integridad financiera de las deudas."),
        (121, "PagoTest.java", "src/test/java/com/sigepac/administracion/domain/PagoTest.java", "Prueba Unitaria de Dominio",
         "Prueba creación inmutable del pago, detalle de aplicaciones y la transición de estado ante anulación.",
         "Comprueba las invariantes contables del pago."),
        (122, "AplicacionPagoServiceTest.java", "src/test/java/com/sigepac/administracion/domain/AplicacionPagoServiceTest.java", "Prueba de Servicio de Dominio",
         "Prueba exhaustiva del algoritmo FIFO: un pago que cubre una deuda completa y deja otra parcial, pagos exactos y rechazo atómico si el pago supera la deuda total.",
         "Asegura la exactitud del motor de imputación de cobros."),
        (123, "EstadoCuentaServiceTest.java", "src/test/java/com/sigepac/administracion/domain/EstadoCuentaServiceTest.java", "Prueba de Servicio de Dominio",
         "Prueba la consolidación del balance de cuenta: total adeudado, total amortizado y exclusión de pagos que hayan sido anulados.",
         "Valida la liquidación contable."),
        (124, "NegocioServiceTest.java", "src/test/java/com/sigepac/administracion/application/NegocioServiceTest.java", "Prueba de Casos de Uso",
         "Prueba de los casos de uso de negocio (alta, edición, baja, consulta) utilizando repositorios en memoria sin levantar bases de datos.",
         "Prueba completa de la orquestación de `NegocioService`."),
        (125, "DeudaServiceTest.java", "src/test/java/com/sigepac/administracion/application/DeudaServiceTest.java", "Prueba de Casos de Uso",
         "Prueba registro de deudas de administración/alquiler, verificación de negocio activo y actualización de montos.",
         "Verifica el servicio de aplicación `DeudaService`."),
        (126, "PagoServiceTest.java", "src/test/java/com/sigepac/administracion/application/PagoServiceTest.java", "Prueba de Casos de Uso Transaccional",
         "Prueba el flujo completo de pago: apertura de transacción, cobro en orden cronológico, guardado atómico y anulación con reversión de saldos.",
         "Verifica la atomicidad y control de orquestación de `PagoService`."),
        (127, "BuscarNegociosServiceTest.java", "src/test/java/com/sigepac/administracion/application/BuscarNegociosServiceTest.java", "Prueba de Casos de Uso",
         "Prueba búsquedas con filtros combinados (nombre, documento, local, con saldo) y cálculo correcto de páginas.",
         "Valida los casos de uso HU-11 y HU-12."),
        (128, "Escenario.java", "src/test/java/com/sigepac/administracion/application/Escenario.java", "Soporte de Pruebas",
         "Clase de soporte que instancia y conecta en memoria todos los servicios con sus repositorios dobles para configurar escenarios de prueba limpios.",
         "Facilita la escritura de pruebas de casos de uso legibles."),
        (129, "NegocioRepositoryContractTest.java", "src/test/java/com/sigepac/administracion/contract/NegocioRepositoryContractTest.java", "Prueba de Contrato Abstracta (LSP)",
         "Suite de pruebas abstracta que define las especificaciones que cualquier implementación de `NegocioRepositoryPort` debe cumplir.",
         "Base del Principio de Sustitución de Liskov."),
        (130, "NegocioRepositoryEnMemoriaContractTest.java", "src/test/java/com/sigepac/administracion/contract/NegocioRepositoryEnMemoriaContractTest.java", "Prueba de Contrato",
         "Hereda de `NegocioRepositoryContractTest` y la ejecuta contra `NegocioRepositoryEnMemoria`.",
         "Demuestra que el doble en memoria cumple estrictamente el contrato."),
        (131, "DeudaRepositoryContractTest.java", "src/test/java/com/sigepac/administracion/contract/DeudaRepositoryContractTest.java", "Prueba de Contrato Abstracta (LSP)",
         "Suite abstracta de especificación de persistencia de deudas.",
         "Define el contrato de persistencia de deudas."),
        (132, "DeudaRepositoryEnMemoriaContractTest.java", "src/test/java/com/sigepac/administracion/contract/DeudaRepositoryEnMemoriaContractTest.java", "Prueba de Contrato",
         "Ejecuta las pruebas de contrato contra `DeudaRepositoryEnMemoria`.",
         "Valida el doble de prueba de deudas."),
        (133, "PagoRepositoryContractTest.java", "src/test/java/com/sigepac/administracion/contract/PagoRepositoryContractTest.java", "Prueba de Contrato Abstracta (LSP)",
         "Suite abstracta de especificación de persistencia de pagos y aplicaciones.",
         "Define el contrato de persistencia de pagos."),
        (134, "PagoRepositoryEnMemoriaContractTest.java", "src/test/java/com/sigepac/administracion/contract/PagoRepositoryEnMemoriaContractTest.java", "Prueba de Contrato",
         "Ejecuta las pruebas de contrato contra `PagoRepositoryEnMemoria`.",
         "Valida el doble de prueba de pagos."),
        (135, "NegocioRepositoryAdapterContractTest.java", "src/test/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/NegocioRepositoryAdapterContractTest.java", "Prueba de Contrato JPA",
         "Ejecuta la misma suite abstracta de contrato contra `NegocioRepositoryAdapter` sobre Spring Data JPA y la base de datos real H2.",
         "Cierra el ciclo LSP: demuestra que el adaptador JPA y el doble en memoria son intercambiables."),
        (136, "DeudaRepositoryAdapterContractTest.java", "src/test/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/DeudaRepositoryAdapterContractTest.java", "Prueba de Contrato JPA",
         "Ejecuta la suite de contrato de deudas contra `DeudaRepositoryAdapter` en base de datos H2.",
         "Garantiza que las consultas JPQL cumplan el contrato de dominio."),
        (137, "PagoRepositoryAdapterContractTest.java", "src/test/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/PagoRepositoryAdapterContractTest.java", "Prueba de Contrato JPA",
         "Ejecuta la suite de contrato de pagos contra `PagoRepositoryAdapter` en base de datos H2.",
         "Verifica la persistencia de relaciones `@ElementCollection`."),
        (138, "NegocioUnicidadLocalActivoTest.java", "src/test/java/com/sigepac/administracion/infrastructure/adapters/out/persistence/NegocioUnicidadLocalActivoTest.java", "Prueba de Base de Datos",
         "Prueba de integración que intenta persistir directamente dos entidades `NegocioEntity` activas en el mismo local para comprobar que la restricción única `uk_negocio_local_activo` de la base de datos falle.",
         "Comprueba la protección física contra condiciones de carrera."),
        (139, "SigepacRestTest.java", "src/test/java/com/sigepac/administracion/infrastructure/adapters/in/rest/SigepacRestTest.java", "Prueba de Integración Web",
         "Prueba de punta a punta con `MockMvc`. Envía peticiones HTTP reales con tokens JWT, probando respuestas 201, 200, 400, 401, 403, 404 y 409 a lo largo de todo el ciclo de negocio.",
         "Verifica la integración entre seguridad, controladores, casos de uso y base de datos."),
        (140, "PagosConcurrentesTest.java", "src/test/java/com/sigepac/administracion/infrastructure/adapters/in/rest/PagosConcurrentesTest.java", "Prueba de Concurrencia Multihilo",
         "Lanza peticiones simultáneas desde múltiples hilos para pagar la misma deuda, comprobando que el bloqueo optimista (`@Version`) detecte el conflicto y rechace la segunda petición con HTTP 409 en lugar de descuadrar la plata.",
         "Valida la protección contra el problema de 'Lost Update'."),
        (141, "JwtTokenValidatorTest.java", "src/test/java/com/sigepac/administracion/infrastructure/security/JwtTokenValidatorTest.java", "Prueba de Seguridad",
         "Prueba tokens válidos, expirados, tokens con firmas manipuladas, tokens emitidos con algoritmos incorrectos y tolerancia de desincronización de reloj.",
         "Garantiza la solidez del motor criptográfico del microservicio."),
        (142, "Datos.java", "src/test/java/com/sigepac/administracion/testsupport/Datos.java", "Fábrica de Datos de Prueba",
         "Object Mother / Test Data Builder. Métodos estáticos para construir instancias válidas de `Negocio`, `Deuda`, `Pago` y comandos listos para pruebas.",
         "Elimina duplicación de código en la suite de pruebas."),
        (143, "NegocioRepositoryEnMemoria.java", "src/test/java/com/sigepac/administracion/testsupport/NegocioRepositoryEnMemoria.java", "Doble de Prueba (Fake)",
         "Implementación en memoria de `NegocioRepositoryPort` utilizando un `ConcurrentHashMap` e IDs atómicos (`AtomicLong`).",
         "Permite ejecutar pruebas de casos de uso a velocidad de microsegundos."),
        (144, "DeudaRepositoryEnMemoria.java", "src/test/java/com/sigepac/administracion/testsupport/DeudaRepositoryEnMemoria.java", "Doble de Prueba (Fake)",
         "Implementación en memoria de `DeudaRepositoryPort`.",
         "Doble de prueba para deudas."),
        (145, "PagoRepositoryEnMemoria.java", "src/test/java/com/sigepac/administracion/testsupport/PagoRepositoryEnMemoria.java", "Doble de Prueba (Fake)",
         "Implementación en memoria de `PagoRepositoryPort`.",
         "Doble de prueba para pagos."),
        (146, "TransaccionDirecta.java", "src/test/java/com/sigepac/administracion/testsupport/TransaccionDirecta.java", "Doble Transaccional",
         "Implementación de `TransaccionPort` que ejecuta la operación recibida de manera directa e inmediata, sin interacción con Spring ni bases de datos.",
         "Permite probar flujos transaccionales completos en pruebas unitarias puras.")
    ]
    for item in test_files:
        add_file_card(doc, *item)

print("Infrastructure and tests section generator ready.")
