# -*- coding: utf-8 -*-
from data_helpers import add_header_styled, add_paragraph_styled, add_callout_box, add_file_card

def build_section_domain(doc):
    add_header_styled(doc, "4. Capa de Dominio (domain/ — Java Puro, 0 Frameworks)", level=1)
    add_paragraph_styled(doc, "El corazón del sistema. Contiene los conceptos, reglas e invariantes del negocio de administración de la plaza cívica. No tiene ninguna dependencia de bases de datos, web ni Spring. Es código 100% reutilizable y comprobable en milisegundos.")
    
    # ----------------- VALUE OBJECTS DEEP DIVE -----------------
    add_header_styled(doc, "4.1 Objetos de Valor (Value Objects — domain/vo/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: ¿Qué es un Value Object (Objeto de Valor)?", [
        "En **Domain-Driven Design (DDD)**, conceptualizado por Eric Evans, un **Objeto de Valor (Value Object)** es un elemento de software que modela una característica, medición o concepto descriptivo del dominio que **NO posee identidad conceptual propia** (carece de un ID o clave primaria persistente).",
        "A diferencia de una Entidad (que se define por 'quién es' a lo largo del tiempo), un Objeto de Valor se define exclusivamente por **'qué valores contiene'**. Por ejemplo, dos billetes de $50.000 tienen el mismo valor y son intercambiables; no importa cuál de los dos se use para pagar.",
        "**Los 4 Pilares Fundamentales de un Value Object:**",
        "1. **Inmutabilidad Absoluta:** Un Value Object nunca cambia su estado interno una vez creado. Si se requiere una modificación conceptual, no se muta el objeto existente; se retorna una **nueva instancia** con el nuevo valor (ejemplo: `dinero.sumar(otro)` devuelve un nuevo `Dinero`, no altera el original). Esto garantiza seguridad total en entornos concurrentes.",
        "2. **Auto-validación e Invariantes en Construcción:** Un Value Object no puede existir en un estado corrupto o inválido. Sus invariantes de negocio se protegen en el propio constructor o en sus métodos de fábrica (Factory Methods). Si se intenta crear un `Dinero` negativo o un `CodigoLocal` vacío, la construcción explota de inmediato arrojando una excepción de dominio.",
        "3. **Igualdad Estructural (Value Equality):** Dos instancias separadas en memoria se consideran idénticas si sus atributos son iguales. En Java esto exige sobrescribir `equals()` y `hashCode()` para comparar campo por campo, o utilizar **`records` de Java 17**, que implementan esta semántica de fábrica.",
        "4. **Métodos Libres de Efectos Secundarios (Side-Effect Free Functions):** Sus métodos realizan cálculos, comparaciones o transformaciones puras sin alterar ningún estado externo.",
        "**¿Por qué erradica el antipatrón 'Primitive Obsession'?**",
        "En el desarrollo tradicional 'anémico', los programadores abusan de tipos primitivos sueltos: usan `String` para cédulas, `String` para teléfonos, `String` para códigos de local y `BigDecimal` para plata. Esto permite errores graves como pasar un número de teléfono en el campo de una cédula, o sumar un saldo con un porcentaje. Al encapsularlos en `Documento`, `CodigoLocal` y `Dinero`, el sistema de tipos de Java impide estos errores en tiempo de compilación y concentra las reglas de formato en un solo lugar."
    ])
    
    vo_files = [
        (20, "Dinero.java", "src/main/java/com/sigepac/administracion/domain/vo/Dinero.java", "Value Object Central",
         "Modela valores monetarios en pesos colombianos. Encapsula un `BigDecimal` con escala fijada estrictamente en 2 decimales y modo de redondeo `RoundingMode.HALF_UP`. Valida que el monto nunca sea negativo.",
         "Ofrece operaciones puras inmutables (`sumar()`, `restar()`, `esMayorQueCero()`, `compareTo()`). Es utilizado por las entidades `Deuda` y `Pago`, y por el servicio de cálculo `AplicacionPagoService` para garantizar precisión financiera sin errores de punto flotante."),
        (21, "CodigoLocal.java", "src/main/java/com/sigepac/administracion/domain/vo/CodigoLocal.java", "Value Object",
         "Encapsula el código de identificación física de un local comercial dentro de la plaza (ej. 'L-101', 'ISLA-02'). En su constructor valida que la cadena no sea nula ni en blanco, elimina espacios y normaliza el texto a mayúsculas estrictas.",
         "Garantiza que 'l-101' y 'L-101' se traten como el mismo local comercial en todo el sistema. Utilizado por la entidad `Negocio` y en los puertos de búsqueda."),
        (22, "Periodo.java", "src/main/java/com/sigepac/administracion/domain/vo/Periodo.java", "Value Object Temporal",
         "Representa un mes y año fiscal específico (ejemplo: septiembre de 2026). Implementa la interfaz `Comparable<Periodo>` comparando primero el año y luego el mes.",
         "Permite que el servicio de dominio `AplicacionPagoService` ordene cronológicamente las deudas abiertas para aplicar el cobro en estricto orden **FIFO** (First-In, First-Out: amortizar primero la deuda más antigua)."),
        (23, "Documento.java", "src/main/java/com/sigepac/administracion/domain/vo/Documento.java", "Value Object de Identidad",
         "Encapsula el documento de identidad fiscal o personal del propietario del negocio (Cédula de Ciudadanía, NIT o Extranjería). Valida longitud mínima (4 caracteres), máxima (20 caracteres) y ausencia de caracteres extraños.",
         "Forma parte intrínseca del Value Object compuesto `Propietario`. Impide que se registren inquilinos con identificaciones mal estructuradas."),
        (24, "Propietario.java", "src/main/java/com/sigepac/administracion/domain/vo/Propietario.java", "Value Object Compuesto",
         "Agrupa la ficha del inquilino o dueño del establecimiento: `Documento`, nombre completo y teléfono de contacto. Al ser un Value Object compuesto, no tiene ID propio: pertenece y vive dentro de la entidad `Negocio`.",
         "Se almacena aplanado (embedded) en la base de datos dentro de la tabla `negocio`. Si el negocio cambia de inquilino, se le asigna una nueva instancia inmutable de `Propietario`."),
        (25, "ConceptoDeuda.java", "src/main/java/com/sigepac/administracion/domain/vo/ConceptoDeuda.java", "Enum de Negocio",
         "Enumeración que tipifica los cobros permitidos en la plaza cívica: `ADMINISTRACION` (cuota de mantenimiento común) y `ALQUILER` (canon de arrendamiento del espacio físico).",
         "Utilizado por la entidad `Deuda` para discriminar el tipo de cobro y por la restricción de base de datos que prohíbe deudas duplicadas para un mismo concepto en el mismo mes.")
    ]
    for item in vo_files:
        add_file_card(doc, *item)
        
    # ----------------- ENTIDADES / MODELOS DEEP DIVE -----------------
    add_header_styled(doc, "4.2 Modelos y Entidades (domain/model/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: ¿Qué es una Entidad en DDD?", [
        "A diferencia de los Objetos de Valor, una **Entidad** se caracteriza por tener un **hilo continuo de identidad propia (ID)** que trasciende el tiempo y las modificaciones de sus atributos. Un `Negocio` con ID = 1 sigue siendo el mismo negocio aunque cambie de nombre, cambie de local físico o cambie de propietario.",
        "**Modelo de Dominio Rico vs Modelo Anémico:**",
        "En el desarrollo incorrecto ('Modelo Anémico'), las clases de entidad son simples contenedores pasivos de datos con getters y setters públicos (`getSaldo()`, `setSaldo()`), dejando que los servicios manipulen la información por fuera sin control.",
        "En nuestro proyecto se implementa un **Modelo de Dominio Rico (Rich Domain Model)**: las entidades protegen sus propias invariantes. No tienen setters públicos descontrolados. Toda mutación se realiza a través de **métodos con intención de negocio** (`asegurarActivo()`, `darDeBaja(saldo)`, `actualizarValor(nuevoValor)`).",
        "**Patrón Factory Method en Entidades (Semana 7):**",
        "Nuestras entidades cuentan con constructores privados y exponen dos métodos de fábrica con nombres expresivos:",
        "• `registrar(...)`: Para cuando el negocio o deuda nace por primera vez. Valida las reglas de creación, asigna estados iniciales (`ACTIVO`, `PENDIENTE`) y deja el ID en `null` para que la base de datos lo asigne.",
        "• `reconstruir(...)`: Utilizado por los adaptadores de persistencia (mappers) para rehidratar en memoria una entidad que ya existe en la base de datos con su ID y datos consolidados, sin disparar reglas de primera creación."
    ])
    
    model_files = [
        (26, "Negocio.java", "src/main/java/com/sigepac/administracion/domain/model/Negocio.java", "Entidad Principal",
         "Representa un establecimiento comercial dentro de la plaza. Posee identidad (`Long id`), nombre comercial, `CodigoLocal`, `Propietario` y `EstadoNegocio`. Protege la regla de que un negocio no puede darse de baja si todavía presenta saldo pendiente.",
         "Contiene métodos de negocio: `asegurarActivo()`, `editar(...)` y `darDeBaja(Dinero saldoPendiente)`. Orquestado por `NegocioService` y persistido mediante `NegocioRepositoryPort`."),
        (27, "Deuda.java", "src/main/java/com/sigepac/administracion/domain/model/Deuda.java", "Entidad Financiera",
         "Representa una obligación de pago asignada a un negocio en un mes y concepto específico. Posee `negocioId`, `ConceptoDeuda`, `Periodo`, `valor` y `pagado`. Protege la invariante de que lo pagado nunca puede superar el valor total de la deuda.",
         "Calcula dinámicamente su saldo (`valor - pagado`) y su estado (`PENDIENTE` o `PAGADA`). Expone `aplicarPago(Dinero monto)` y `revertirPago(Dinero monto)`."),
        (28, "Pago.java", "src/main/java/com/sigepac/administracion/domain/model/Pago.java", "Entidad de Cobro",
         "Representa un desembolso económico efectuado por el comerciante. Es inmutable contablemente: contiene `negocioId`, `fecha`, `monto`, `fechaRegistro`, lista de `AplicacionPago` y `EstadoPago`. No se edita ni se destruye: únicamente se anula.",
         "Al anularse mediante `anular()`, cambia su estado a `ANULADO` para permitir que el servicio revierta las amortizaciones en las deudas asociadas sin borrar la evidencia histórica."),
        (29, "AplicacionPago.java", "src/main/java/com/sigepac/administracion/domain/model/AplicacionPago.java", "Registro de Imputación",
         "Describe de forma exacta cuánto dinero de un pago específico fue destinado a cubrir qué deuda (`deudaId`, `monto`).",
         "Generado por `AplicacionPagoService`. Es persistido en la tabla secundaria `pago_aplicacion` y se utiliza para saber cómo revertir los saldos si el pago es anulado."),
        (30, "EstadoNegocio.java", "src/main/java/com/sigepac/administracion/domain/model/EstadoNegocio.java", "Enum de Estado",
         "Define los estados posibles de un negocio: `ACTIVO` (operando y habilitado para transacciones) e `INACTIVO` (dado de baja).",
         "Al pasar a `INACTIVO`, el local físico queda liberado en la base de datos para que otro negocio pueda ocuparlo."),
        (31, "EstadoDeuda.java", "src/main/java/com/sigepac/administracion/domain/model/EstadoDeuda.java", "Enum de Estado",
         "Define la situación de una deuda: `PENDIENTE` (si su saldo pendiente es mayor a cero) o `PAGADA` (si ya fue amortizada en su totalidad).",
         "Calculado en caliente por el método `deuda.estado()` en función de los montos amortizados."),
        (32, "EstadoPago.java", "src/main/java/com/sigepac/administracion/domain/model/EstadoPago.java", "Enum de Estado",
         "Define la validez contable de un pago: `REGISTRADO` (vigente y amortizando deudas) o `ANULADO` (revertido sin valor financiero).",
         "Garantiza trazabilidad y previene que un pago sea revertido más de una vez.")
    ]
    for item in model_files:
        add_file_card(doc, *item)
        
    # ----------------- SERVICIOS DE DOMINIO -----------------
    add_header_styled(doc, "4.3 Servicios de Dominio (domain/service/)", level=2)
    
    add_callout_box(doc, "PROFUNDIZACIÓN TEÓRICA: ¿Qué es un Domain Service (Servicio de Dominio)?", [
        "En DDD, un **Servicio de Dominio** es una clase que encapsula lógica y reglas de negocio puras que **no encajan de manera natural dentro de una sola entidad** porque involucran la interacción de múltiples entidades o conceptos.",
        "**Características clave:**",
        "• Es completamente agnóstico de tecnología: no conoce HTTP, bases de datos ni frameworks de Spring.",
        "• Es **Stateless (sin estado)**: recibe entidades o valores por parámetro, ejecuta el algoritmo de negocio y retorna un resultado o muta los agregados respetando las reglas.",
        "• **Ejemplo en nuestro proyecto:** `AplicacionPagoService`. ¿Por qué no está dentro de `Pago` ni dentro de `Deuda`? Porque un pago debe repartirse entre una colección de múltiples deudas ordenadas en el tiempo. Si pusiéramos esa lógica dentro de `Pago`, `Pago` tendría que conocer y manipular listas de `Deuda`. Si la pusiéramos en `Deuda`, una deuda tendría que saber de las demás. La solución limpia de diseño es un Servicio de Dominio dedicado a la regla de reparto FIFO."
    ])
    
    service_files = [
        (33, "AplicacionPagoService.java", "src/main/java/com/sigepac/administracion/domain/service/AplicacionPagoService.java", "Servicio de Dominio FIFO",
         "Contiene la regla financiera central de la plaza cívica: toma un monto de pago y una lista de deudas pendientes, las ordena cronológicamente por período (y desempata por ID), valida que el pago no supere la suma de saldos, amortiza las deudas de la más antigua a la más reciente y retorna la lista de `AplicacionPago`.",
         "Es invocado por `PagoService` dentro de una transacción atómica. Si el pago excede el saldo total, lanza excepción antes de mutar ninguna entidad en memoria."),
        (34, "EstadoCuentaService.java", "src/main/java/com/sigepac/administracion/domain/service/EstadoCuentaService.java", "Servicio de Liquidación",
         "Servicio puro que toma un negocio, su histórico de deudas y su lista de pagos, totaliza la deuda contraída, resta los pagos vigentes (ignorando los anulados) y consolida el balance en un objeto `EstadoCuenta`.",
         "Invovado por `ConsultarEstadoCuentaService` y `NegocioService`. Cumple la decisión de diseño de que el estado de cuenta nunca se guarda estático en una tabla: se calcula en caliente para evitar inconsistencias contables."),
        (35, "EstadoCuenta.java", "src/main/java/com/sigepac/administracion/domain/service/EstadoCuenta.java", "Record de Balance",
         "Estructura inmutable que transporta el balance consolidado del estado de cuenta de un negocio: datos del negocio, lista de deudas con sus saldos parciales, lista de pagos y saldo total pendiente a la fecha.",
         "Generado por `EstadoCuentaService` y entregado a la capa de aplicación y adaptadores REST.")
    ]
    for item in service_files:
        add_file_card(doc, *item)
        
    # ----------------- EXCEPCIONES DE DOMINIO -----------------
    add_header_styled(doc, "4.4 Excepciones de Dominio (domain/exception/)", level=2)
    add_paragraph_styled(doc, "Excepciones tipadas que expresan fallos de reglas de negocio en el Lenguaje Ubicuo de la plaza. No conocen códigos HTTP (400, 404, 409); son traducidas en el borde por el manejador web.")
    
    exc_files = [
        (36, "DominioException.java", "src/main/java/com/sigepac/administracion/domain/exception/DominioException.java", "Excepción Raíz de Negocio",
         "Clase base abstracta que hereda de `RuntimeException`. Representa cualquier violación de invariantes o reglas del negocio en el dominio.",
         "Permite que los adaptadores de infraestructura capturen polimórficamente cualquier error generado en el corazón del sistema."),
        (37, "NoEncontradoException.java", "src/main/java/com/sigepac/administracion/domain/exception/NoEncontradoException.java", "Excepción Base de Búsqueda",
         "Subclase de `DominioException` para entidades que no existen en el sistema al ser consultadas por su identificador.",
         "Es capturada por `RestExceptionHandler` para responder un código HTTP 404 Not Found."),
        (38, "DuplicadoException.java", "src/main/java/com/sigepac/administracion/domain/exception/DuplicadoException.java", "Excepción Base de Unicidad",
         "Subclase de `DominioException` que modela colisiones de unicidad de negocio.",
         "Mapeada a HTTP 409 Conflict en la API REST."),
        (39, "LocalOcupadoException.java", "src/main/java/com/sigepac/administracion/domain/exception/LocalOcupadoException.java", "Excepción de Regla",
         "Se lanza al intentar registrar o reactivar un negocio en un local físico que ya se encuentra ocupado por otro negocio activo.",
         "Protege la regla de 'un solo negocio activo por local físico'."),
        (40, "DeudaDuplicadaException.java", "src/main/java/com/sigepac/administracion/domain/exception/DeudaDuplicadaException.java", "Excepción de Regla",
         "Se lanza si se intenta registrar una deuda con un concepto (ej. ADMINISTRACION) y período (ej. 2026-09) que ya existe para ese mismo negocio.",
         "Evita cobros dobles por el mismo canon."),
        (41, "NegocioConSaldoException.java", "src/main/java/com/sigepac/administracion/domain/exception/NegocioConSaldoException.java", "Excepción Financiera",
         "Se lanza cuando se intenta dar de baja un local que todavía presenta deuda pendiente mayor a cero.",
         "Impide que comerciantes morosos sean inactivados sin saldar sus compromisos económicos."),
        (42, "NegocioInactivoException.java", "src/main/java/com/sigepac/administracion/domain/exception/NegocioInactivoException.java", "Excepción Operativa",
         "Se lanza al intentar facturar deudas, procesar pagos o editar los datos de un negocio que ya fue dado de baja.",
         "Garantiza el congelamiento operativo de negocios inactivos."),
        (43, "PagoExcedeSaldoException.java", "src/main/java/com/sigepac/administracion/domain/exception/PagoExcedeSaldoException.java", "Excepción Financiera",
         "Se lanza cuando el monto de un pago recibido es superior a la deuda total acumulada del negocio.",
         "Hizo cumplir la decisión de diseño número 5: la plaza no maneja saldo a favor. El mensaje de error informa el saldo real adeudado."),
        (44, "PagoYaAnuladoException.java", "src/main/java/com/sigepac/administracion/domain/exception/PagoYaAnuladoException.java", "Excepción de Auditoría",
         "Se lanza cuando un operador intenta anular un pago que ya se encuentra en estado `ANULADO`.",
         "Evita reversiones duplicadas de saldo en las deudas."),
        (45, "ValorDeudaMenorQuePagadoException.java", "src/main/java/com/sigepac/administracion/domain/exception/ValorDeudaMenorQuePagadoException.java", "Excepción de Consistencia",
         "Se lanza al intentar corregir el valor total de una deuda fijándolo por debajo de lo que el comerciante ya pagó efectivamente.",
         "Previene saldos negativos o inconsistencias en auditorías contables."),
        (46, "ValorInvalidoException.java", "src/main/java/com/sigepac/administracion/domain/exception/ValorInvalidoException.java", "Excepción de Validación",
         "Se lanza ante datos inconsistentes al construir objetos: montos en cero o negativos, fechas futuras en pagos, cadenas vacías o parámetros nulos obligatorios.",
         "Mapeada a HTTP 400 Bad Request por el controlador global."),
        (47, "NegocioNoEncontradoException.java", "src/main/java/com/sigepac/administracion/domain/exception/NegocioNoEncontradoException.java", "Excepción de Búsqueda",
         "Se lanza cuando una operación solicita un negocio mediante un ID que no figura registrado en la persistencia.",
         "Traducida a HTTP 404 con mensaje explicativo."),
        (48, "DeudaNoEncontradaException.java", "src/main/java/com/sigepac/administracion/domain/exception/DeudaNoEncontradaException.java", "Excepción de Búsqueda",
         "Se lanza cuando se intenta actualizar o consultar una deuda inexistente.",
         "Traducida a HTTP 404 Not Found."),
        (49, "PagoNoEncontradoException.java", "src/main/java/com/sigepac/administracion/domain/exception/PagoNoEncontradoException.java", "Excepción de Búsqueda",
         "Se lanza cuando se intenta anular un pago cuyo ID no existe en el sistema.",
         "Traducida a HTTP 404 Not Found.")
    ]
    for item in exc_files:
        add_file_card(doc, *item)

print("Domain section generator ready.")
