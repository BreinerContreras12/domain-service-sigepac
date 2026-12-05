# -*- coding: utf-8 -*-
from data_helpers import add_header_styled, add_paragraph_styled, add_callout_box, add_file_card

def build_section_application(doc):
    add_header_styled(doc, "5. Capa de Aplicación (application/ — Orquestación de Casos de Uso)", level=1)
    add_paragraph_styled(doc, "Coordina la ejecución de las historias de usuario (HU-8 a HU-12). Conoce el dominio pero no conoce ningún detalle técnico de bases de datos, HTTP ni frameworks (Java puro). Define qué ofrece el sistema hacia afuera (puertos de entrada) y qué necesita del entorno (puertos de salida).")
    
    # ----------------- PUERTOS DE ENTRADA -----------------
    add_header_styled(doc, "5.1 Puertos de Entrada (application/port/in/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Puertos de Entrada y el Principio de Segregación de Interfaces (ISP)", [
        "Un **Puerto de Entrada (Inbound Port / Driving Port)** es una interfaz Java que define formalmente **un caso de uso que el sistema ofrece al mundo exterior** (a los controladores REST, colas de mensajería o consolas CLI).",
        "**Principio de Segregación de Interfaces (ISP - la 'I' de SOLID):**",
        "En arquitecturas antiguas mal diseñadas, se acostumbraba crear una única interfaz gigantesca (ej. `PlazaCivicaService`) con 25 métodos distintos. Esto forzaba a que cualquier cliente dependiera de métodos que jamás utilizaba.",
        "En nuestra Arquitectura Hexagonal aplicamos **ISP estricto**: cada caso de uso se modela en su **propia interfaz atómica y especializada** (`RegistrarPagoUseCase`, `AnularPagoUseCase`, `RegistrarNegocioUseCase`).",
        "Esto desacopla a los controladores web: `PagoController` solo inyecta `RegistrarPagoUseCase` y `AnularPagoUseCase`. No tiene acceso accidental ni depende de los casos de uso de crear negocios o deudas."
    ])
    
    port_in_files = [
        (50, "RegistrarNegocioUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/RegistrarNegocioUseCase.java", "Puerto de Entrada (HU-8)",
         "Interfaz funcional para el alta de un negocio en la plaza. Recibe un `RegistrarNegocioCommand` y retorna el `Negocio` creado.",
         "Invocada por `NegocioController.crear()`. Implementada por `NegocioService`."),
        (51, "EditarNegocioUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/EditarNegocioUseCase.java", "Puerto de Entrada (HU-8)",
         "Interfaz para actualizar la información de un negocio activo (nombre comercial, reubicación de local o cambio de propietario).",
         "Invocada por `NegocioController.editar()`. Implementada por `NegocioService`."),
        (52, "DarDeBajaNegocioUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/DarDeBajaNegocioUseCase.java", "Puerto de Entrada (HU-8)",
         "Interfaz para ejecutar la baja lógica de un establecimiento. Verifica que el saldo sea exactamente cero antes de marcarlo como inactivo.",
         "Invocada por `NegocioController.darDeBaja()`. Implementada por `NegocioService`."),
        (53, "ConsultarNegocioUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/ConsultarNegocioUseCase.java", "Puerto de Entrada (HU-8)",
         "Interfaz para recuperar la ficha completa de un negocio mediante su identificador numérico único.",
         "Invocada por `NegocioController.consultar()`. Implementada por `NegocioService`."),
        (54, "RegistrarDeudaUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/RegistrarDeudaUseCase.java", "Puerto de Entrada (HU-9)",
         "Interfaz para asignar una deuda de administración o alquiler a un negocio para un mes determinado.",
         "Invocada por `DeudaController.crear()`. Implementada por `DeudaService`."),
        (55, "ActualizarDeudaUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/ActualizarDeudaUseCase.java", "Puerto de Entrada (HU-9)",
         "Interfaz para rectificar el monto de una deuda previamente cargada, validando que no quede por debajo de lo amortizado.",
         "Invocada por `DeudaController.actualizar()`. Implementada por `DeudaService`."),
        (56, "RegistrarPagoUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/RegistrarPagoUseCase.java", "Puerto de Entrada (HU-10)",
         "Interfaz para procesar un pago de inquilino, amortizar deudas en orden FIFO y emitir el comprobante transaccional.",
         "Invocada por `PagoController.pagar()`. Implementada por `PagoService`."),
        (57, "AnularPagoUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/AnularPagoUseCase.java", "Puerto de Entrada (HU-10)",
         "Interfaz para revertir contablemente un pago, restaurando los saldos a las deudas que habían sido cubiertas.",
         "Invocada por `PagoController.anular()`. Implementada por `PagoService`."),
        (58, "ConsultarEstadoCuentaUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/ConsultarEstadoCuentaUseCase.java", "Puerto de Entrada (HU-10)",
         "Interfaz para consultar el consolidado histórico de cobros, abonos y saldo pendiente de un establecimiento.",
         "Invocada por `NegocioController.estadoCuenta()`. Implementada por `ConsultarEstadoCuentaService`."),
        (59, "ListarNegociosUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/ListarNegociosUseCase.java", "Puerto de Entrada (HU-11)",
         "Interfaz para obtener el listado paginado de negocios activos junto con su saldo pendiente calculado.",
         "Invocada por el endpoint unificado de listado. Implementada por `BuscarNegociosService`."),
        (60, "BuscarNegociosUseCase.java", "src/main/java/com/sigepac/administracion/application/port/in/BuscarNegociosUseCase.java", "Puerto de Entrada (HU-12)",
         "Interfaz para realizar búsquedas combinadas con filtros múltiples (nombre comercial, local, documento del propietario y con saldo).",
         "Invocada por `NegocioController.listar()`. Implementada por `BuscarNegociosService`.")
    ]
    for item in port_in_files:
        add_file_card(doc, *item)
        
    # ----------------- COMANDOS DE ENTRADA -----------------
    add_header_styled(doc, "5.2 Comandos y Consultas de Entrada (application/port/in/command/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Patrón Command y Segregación CQRS Ligera", [
        "Los **Commands** y **Queries** son DTOs inmutables implementados como `records` en Java 17. Cumplen el principio de **separación entre intenciones de mutación y consulta**:",
        "• Un **Command** (ej. `RegistrarPagoCommand`, `RegistrarNegocioCommand`) transporta de forma segura todos los parámetros requeridos para alterar el estado del sistema.",
        "• Un **Query** (ej. `BuscarNegociosQuery`) empaqueta criterios de filtrado y paginación para consultas sin efectos secundarios.",
        "Evitan que los controladores expongan entidades de infraestructura o mapas genéricos sueltos hacia los servicios de aplicación."
    ])
    
    cmd_files = [
        (61, "RegistrarNegocioCommand.java", "src/main/java/com/sigepac/administracion/application/port/in/command/RegistrarNegocioCommand.java", "Command Inmutable",
         "Record que transporta los datos de alta de un negocio: nombre comercial, código de local, documento, nombre del propietario y teléfono.",
         "Recibido por `RegistrarNegocioUseCase` desde `NegocioController`."),
        (62, "EditarNegocioCommand.java", "src/main/java/com/sigepac/administracion/application/port/in/command/EditarNegocioCommand.java", "Command Inmutable",
         "Record con los parámetros requeridos para modificar la ficha de un establecimiento existente: ID del negocio, nuevo nombre, nuevo local y nuevo propietario.",
         "Recibido por `EditarNegocioUseCase`."),
        (63, "RegistrarDeudaCommand.java", "src/main/java/com/sigepac/administracion/application/port/in/command/RegistrarDeudaCommand.java", "Command Inmutable",
         "Record que transporta el ID del negocio deudor, el concepto ('ADMINISTRACION' / 'ALQUILER'), año, mes y valor monetario en `BigDecimal`.",
         "Recibido por `RegistrarDeudaUseCase`."),
        (64, "ActualizarDeudaCommand.java", "src/main/java/com/sigepac/administracion/application/port/in/command/ActualizarDeudaCommand.java", "Command Inmutable",
         "Record con el identificador de la deuda a rectificar y el nuevo valor monetario propuesto.",
         "Recibido por `ActualizarDeudaUseCase`."),
        (65, "RegistrarPagoCommand.java", "src/main/java/com/sigepac/administracion/application/port/in/command/RegistrarPagoCommand.java", "Command Inmutable",
         "Record con los datos de una transacción de pago: ID del negocio pagador, fecha del desembolso y monto en `BigDecimal`.",
         "Recibido por `RegistrarPagoUseCase`."),
        (66, "BuscarNegociosQuery.java", "src/main/java/com/sigepac/administracion/application/port/in/command/BuscarNegociosQuery.java", "Query Inmutable",
         "Record que agrupa los criterios opcionales de búsqueda: término de nombre, código de local, documento de identidad, bandera `conSaldo`, bandera `incluirInactivos`, número de página y tamaño de página.",
         "Recibido por `BuscarNegociosUseCase` para ejecutar búsquedas dinámicas.")
    ]
    for item in cmd_files:
        add_file_card(doc, *item)
        
    # ----------------- RESULTADOS DE APLICACIÓN -----------------
    add_header_styled(doc, "5.3 Resultados de Casos de Uso (application/port/in/result/)", level=2)
    
    result_files = [
        (67, "ComprobantePago.java", "src/main/java/com/sigepac/administracion/application/port/in/result/ComprobantePago.java", "Resultado Transaccional",
         "Record de salida emitido al registrar un pago. Agrupa la entidad `Pago` recién creada, el desglose de deudas amortizadas, el saldo total anterior y el nuevo saldo pendiente restante.",
         "Entregado a los adaptadores REST para construir la respuesta HTTP 201 con toda la información requerida por el cajero."),
        (68, "ResumenNegocio.java", "src/main/java/com/sigepac/administracion/application/port/in/result/ResumenNegocio.java", "DTO de Aplicación",
         "Record que empaqueta los datos de un negocio acompañados de su saldo pendiente consolidado a la fecha.",
         "Utilizado en grillas de visualización y listados administrativos masivos."),
        (69, "PaginaNegocios.java", "src/main/java/com/sigepac/administracion/application/port/in/result/PaginaNegocios.java", "Envoltorio Paginado",
         "Record genérico que contiene la lista de elementos `ResumenNegocio` correspondientes a la página solicitada, número de página actual, total de páginas y total de registros encontrados.",
         "Permite desacoplar la paginación de la aplicación respecto a la clase `org.springframework.data.domain.Page` de Spring Data.")
    ]
    for item in result_files:
        add_file_card(doc, *item)
        
    # ----------------- PUERTOS DE SALIDA -----------------
    add_header_styled(doc, "5.4 Puertos de Salida (application/port/out/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Puertos de Salida y la Inversión de Dependencias (DIP)", [
        "Un **Puerto de Salida (Outbound Port / Driven Port)** es una interfaz que define **lo que la aplicación necesita del exterior** para poder cumplir con su lógica (almacenar en base de datos, abrir una transacción atómica, consultar la hora del sistema).",
        "**Principio de Inversión de Dependencias (DIP - la 'D' de SOLID):**",
        "En una arquitectura clásica en capas, la lógica de negocio depende directamente de la capa de persistencia (`Service` $\rightarrow$ `DAO` $\rightarrow$ Base de Datos).",
        "En la **Arquitectura Hexagonal**, esa flecha se invierte: la aplicación define la interfaz (`NegocioRepositoryPort`), y es la capa de infraestructura externa la que depende del puerto para implementarlo (`NegocioRepositoryAdapter`).",
        "Esto otorga **independencia total de la tecnología**: la aplicación guarda y busca negocios sin tener la menor idea de si abajo hay una base de datos MySQL, PostgreSQL, un archivo JSON o un `HashMap` en memoria de pruebas."
    ])
    
    port_out_files = [
        (70, "NegocioRepositoryPort.java", "src/main/java/com/sigepac/administracion/application/port/out/NegocioRepositoryPort.java", "Puerto de Salida",
         "Contrato para persistir y consultar entidades `Negocio`. Métodos: `guardar(Negocio)`, `buscarPorId(long)`, `buscarPorLocalActivo(CodigoLocal)`, `buscarTodos()`, `buscar(FiltroNegocio)`.",
         "Implementado en producción por `NegocioRepositoryAdapter` (JPA) y en pruebas por `NegocioRepositoryEnMemoria`."),
        (71, "DeudaRepositoryPort.java", "src/main/java/com/sigepac/administracion/application/port/out/DeudaRepositoryPort.java", "Puerto de Salida",
         "Contrato para persistencia de deudas. Métodos: `guardar(Deuda)`, `guardarTodas(List<Deuda>)`, `buscarPorId(long)`, `buscarPorNegocio(long)`, `buscarPorNegocioYConceptoYPeriodo(...)`.",
         "Permite consultar deudas pendientes y actualizar saldos amortizados bajo bloqueo optimista."),
        (72, "PagoRepositoryPort.java", "src/main/java/com/sigepac/administracion/application/port/out/PagoRepositoryPort.java", "Puerto de Salida",
         "Contrato para registrar transacciones de pago. Métodos: `guardar(Pago)`, `buscarPorId(long)`, `buscarPorNegocio(long)`.",
         "Persiste el comprobante y el detalle de cómo se distribuyó el dinero en las deudas."),
        (73, "TransaccionPort.java", "src/main/java/com/sigepac/administracion/application/port/out/TransaccionPort.java", "Puerto de Transaccionalidad",
         "Contrato que abstrae el manejo de transacciones atómicas ('todo o nada'). Define `ejecutar(Supplier<T>)` y `ejecutar(Runnable)`.",
         "Evita colocar la anotación `@Transactional` de Spring en `PagoService`. En producción se implementa con `TransaccionSpringAdapter`; en pruebas se implementa con `TransaccionDirecta`."),
        (74, "FiltroNegocio.java", "src/main/java/com/sigepac/administracion/application/port/out/FiltroNegocio.java", "Criterio de Búsqueda",
         "Record que transporta los criterios de filtrado que la capa de infraestructura debe aplicar en sus consultas SQL/JPA.",
         "Desacopla los comandos de entrada web de los criterios de consulta de persistencia.")
    ]
    for item in port_out_files:
        add_file_card(doc, *item)
        
    # ----------------- SERVICIOS DE APLICACIÓN -----------------
    add_header_styled(doc, "5.5 Servicios de Aplicación (application/service/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: Servicios de Aplicación como Directores de Orquesta", [
        "Los **Servicios de Aplicación** son las clases que implementan los puertos de entrada (`implements RegistrarPagoUseCase, AnularPagoUseCase`).",
        "**Regla fundamental: NO CONTIENEN REGLAS DE NEGOCIO PROPIAS.**",
        "Su responsabilidad es puramente **orquestadora**:",
        "1. Inician el contexto transaccional a través del puerto `TransaccionPort`.",
        "2. Cargan del repositorio las entidades requeridas (vía `port/out`).",
        "3. Delegan la validación y el cálculo a las entidades de dominio o a los servicios de dominio (`AplicacionPagoService`).",
        "4. Persisten los cambios resultantes llamando a los puertos de salida.",
        "5. Devuelven el resultado a la capa externa.",
        "Son clases escritas en **Java Puro sin anotaciones de Spring** (`@Service` no se utiliza aquí). La inyección se configura en el borde exterior en `BeanConfig`."
    ])
    
    app_service_files = [
        (75, "NegocioService.java", "src/main/java/com/sigepac/administracion/application/service/NegocioService.java", "Servicio Orquestador",
         "Implementa 4 casos de uso: `RegistrarNegocioUseCase`, `EditarNegocioUseCase`, `DarDeBajaNegocioUseCase` y `ConsultarNegocioUseCase`. Verifica unicidad de local activo mediante `NegocioRepositoryPort` y corrobora que el saldo sea cero con `EstadoCuentaService` antes de dar de baja.",
         "Es el orquestador principal del ciclo de vida de los locales comerciales de la plaza."),
        (76, "DeudaService.java", "src/main/java/com/sigepac/administracion/application/service/DeudaService.java", "Servicio Orquestador",
         "Implementa `RegistrarDeudaUseCase` y `ActualizarDeudaUseCase`. Verifica que el negocio exista y esté activo antes de cargar una deuda; corrobora que no exista una deuda previa para el mismo concepto/período y persiste los cambios.",
         "Gestiona las obligaciones fiscales y de arrendamiento."),
        (77, "PagoService.java", "src/main/java/com/sigepac/administracion/application/service/PagoService.java", "Servicio Orquestador Transaccional",
         "Implementa `RegistrarPagoUseCase` y `AnularPagoUseCase`. Ejecuta todo su flujo dentro de `TransaccionPort.ejecutar(...)`. Carga negocio y deudas, delega el reparto FIFO a `AplicacionPagoService`, guarda entidades en bloque y emite el `ComprobantePago`. En caso de anulación, invoca `pago.anular()` y revierte los abonos en cada deuda.",
         "Es la clase orquestadora de mayor criticidad financiera en el backend."),
        (78, "ConsultarEstadoCuentaService.java", "src/main/java/com/sigepac/administracion/application/service/ConsultarEstadoCuentaService.java", "Servicio de Consulta",
         "Implementa `ConsultarEstadoCuentaUseCase`. Recupera el negocio, todas sus deudas y todos sus pagos desde los puertos de salida, y delega la consolidación matemática a `EstadoCuentaService`.",
         "Genera la vista contable del inquilino sin persistir saldos estáticos."),
        (79, "BuscarNegociosService.java", "src/main/java/com/sigepac/administracion/application/service/BuscarNegociosService.java", "Servicio de Búsqueda y Paginación",
         "Implementa `ListarNegociosUseCase` y `BuscarNegociosUseCase`. Aplica filtros en base de datos mediante `NegocioRepositoryPort`, calcula el saldo de cada negocio resultante con `EstadoCuentaService` y resuelve la paginación solicitada.",
         "Alimenta las pantallas de búsqueda y administración del frontend.")
    ]
    for item in app_service_files:
        add_file_card(doc, *item)

print("Application section generator ready.")
