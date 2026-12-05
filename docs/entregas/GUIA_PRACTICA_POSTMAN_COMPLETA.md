# GUÍA PRÁCTICA DE POSTMAN · MICROSERVICIOS EN AWS
**Proyecto SIGEPAC · Sustentación Ingeniería del Software III · Grupo 4**
*(Todas las Historias de Usuario: HU-8 a HU-12)*

---

> [!IMPORTANT]
> **REGLA DE ORO:**
> Todas las peticiones a SIGEPAC exigen el Token JWT emitido por AuthCore. Por eso el **PASO 0** siempre es el login.

---

### PASO 0: Autenticarse en AuthCore y Obtener JWT
**[POST]** `http://18.118.93.143:8080/api/auth/login`
* **Pestaña:** En Postman, haz clic en el botón `+` arriba para abrir una nueva pestaña.
* **Método y URL:** Cambia el método a `POST` e ingresa la URL de arriba.
* **Configuración Body:** Ve a la pestaña **Body** -> marca **raw** -> selecciona formato **JSON**.
* **Cuerpo JSON:** Pega las credenciales de administrador en el cuadro de texto:
```json
{
  "username": "admin",
  "password": "password123"
}
```
* **Enviar:** Haz clic en el botón azul **Send**. Abajo en la respuesta recibirás el JSON con el token.
* **Copiar Token:** Copia todo el texto del `token` (sin comillas). Se usará en los pasos siguientes.

---

### PASO 1: Crear un Local / Negocio (HU-8)
**[POST]** `http://18.118.93.143:8082/api/negocios`
* **Pestaña y URL:** Abre una nueva pestaña (`+`), selecciona `POST` y pon la URL indicada.
* **Seguridad:** Ve a la pestaña **Authorization** -> Type: **Bearer Token** -> Pega tu token copiado.
* **Datos del Local:** Ve a la pestaña **Body** -> marca **raw** -> **JSON** y pega los datos del local:
```json
{
  "nombre": "Cafeteria La Plaza",
  "local": "L-105",
  "documentoPropietario": "1090123456",
  "nombrePropietario": "Daniel Celis",
  "telefonoPropietario": "3001234567"
}
```
* **Respuesta:** Clic en **Send**. Recibirás estado `201 Created` y el JSON con el id generado (ej: `id: 2`).

---

### PASO 2: Consultar Detalle de un Negocio por ID (HU-8)
**[GET]** `http://18.118.93.143:8082/api/negocios/{id}`
* **Método y URL:** Nueva pestaña (`+`), selecciona método `GET`. Reemplaza `{id}` por el id de tu negocio (ej: `/api/negocios/2`).
* **Seguridad:** Pestaña **Authorization** -> Type: **Bearer Token** -> Pega tu token activo.
* **Importante:** En las peticiones GET **NO** se llena nada en la pestaña Body.
* **Respuesta:** Clic en **Send**. Recibirás respuesta `200 OK` con el JSON completo del negocio, local, propietario y estado (`ACTIVO`).

---

### PASO 3: Editar Datos de un Negocio (HU-8)
**[PUT]** `http://18.118.93.143:8082/api/negocios/{id}`
* **Método y URL:** Nueva pestaña (`+`), selecciona método `PUT`. Reemplaza `{id}` por el id del negocio a editar (ej: `/api/negocios/2`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token** -> Token activo.
* **Datos Actualizados:** Pestaña **Body** -> **raw** -> **JSON**:
```json
{
  "nombre": "Cafeteria La Plaza Renovada",
  "local": "L-105",
  "documentoPropietario": "1090123456",
  "nombrePropietario": "Daniel Celis",
  "telefonoPropietario": "3119876543"
}
```
* **Respuesta:** Clic en **Send**. Recibirás respuesta `200 OK` con la información modificada.

---

### PASO 4: Registrar Deuda de Administración o Alquiler (HU-9)
**[POST]** `http://18.118.93.143:8082/api/negocios/{id}/deudas`
* **URL:** Nueva pestaña (`+`), método `POST`. Reemplaza `{id}` por el id de tu negocio (ej: `/api/negocios/2/deudas`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token** -> Asegúrate de tener el token pegado.
* **Deuda:** Pestaña **Body** -> **raw** -> **JSON** -> Pega el concepto, año, mes y valor a cobrar (*concepto admite `ADMINISTRACION` o `ALQUILER`*):
```json
{
  "concepto": "ADMINISTRACION",
  "anio": 2026,
  "mes": 11,
  "valor": 150000
}
```
* **Respuesta:** Clic en **Send**. Respuesta `201 Created`: La deuda queda registrada con saldo de $150.000.

---

### PASO 5: Corregir Valor de una Deuda (HU-9)
**[PUT]** `http://18.118.93.143:8082/api/deudas/{id}`
* **URL:** Nueva pestaña (`+`), método `PUT`. Reemplaza `{id}` por el id de la deuda creada (ej: `/api/deudas/1`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token**.
* **Nuevo Valor:** Pestaña **Body** -> **raw** -> **JSON**:
```json
{
  "valor": 120000
}
```
* **Respuesta:** Clic en **Send**. Respuesta `200 OK` con el valor nominal corregido. *(Nota: no permite un valor menor a lo que ya se haya amortizado con pagos).*

---

### PASO 6: Registrar Pago con Abono Parcial (HU-10)
**[POST]** `http://18.118.93.143:8082/api/negocios/{id}/pagos`
* **URL:** Nueva pestaña (`+`), método `POST` con la URL terminada en `/pagos` (ej: `/api/negocios/2/pagos`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token** -> Verifica que el token esté presente.
* **Monto Pago:** Pestaña **Body** -> **raw** -> **JSON** -> Pega el abono realizado (ej: $100.000):
```json
{
  "fecha": "2026-11-10",
  "monto": 100000
}
```
* **Respuesta:** Clic en **Send**. El sistema aplica política FIFO (paga la deuda más antigua primero).
* **Resultado:** Verás en la respuesta: `saldoAnterior: 150000.00` | `saldoNuevo: 50000.00` con el id del pago generado.

---

### PASO 7: Consultar Estado de Cuenta del Negocio (HU-10)
**[GET]** `http://18.118.93.143:8082/api/negocios/{id}/estado-cuenta`
* **Método y URL:** Nueva pestaña (`+`), selecciona método `GET` e ingresa la URL con el id de tu negocio (ej: `/api/negocios/2/estado-cuenta`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token** -> Con tu token activo.
* **Importante:** En las peticiones GET **NO** se llena nada en la pestaña Body.
* **Consolidado:** Clic en **Send**. Respuesta `200 OK` con el consolidado financiero completo:
```json
{
  "totalDeudas": 150000.00,
  "totalPagado": 100000.00,
  "saldo": 50000.00
}
```

---

### PASO 8: Anular un Pago Registrado (HU-10)
**[POST]** `http://18.118.93.143:8082/api/pagos/{id}/anulacion`
* **URL:** Nueva pestaña (`+`), método `POST`. Reemplaza `{id}` por el id del pago a anular (ej: `/api/pagos/1/anulacion`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token**.
* **Cuerpo:** En esta petición **NO se llena nada en el Body** (va vacío).
* **Respuesta:** Clic en **Send**. Respuesta `200 OK`. El pago pasa a estado `ANULADO` y el sistema revierte automáticamente la amortización, reponiendo el saldo a las deudas correspondientes.
* **Regla de oro:** Un pago ya anulado no se puede volver a anular (`409 Conflict`).

---

### PASO 9: Dar de Baja un Negocio (HU-8)
**[DELETE]** `http://18.118.93.143:8082/api/negocios/{id}`
* **Método y URL:** Nueva pestaña (`+`), método `DELETE`. Reemplaza `{id}` por el negocio a retirar (ej: `/api/negocios/2`).
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token**.
* **Cuerpo:** Sin Body.
* **Respuesta:** Clic en **Send**. Respuesta `200 OK` con el negocio en estado `INACTIVO` y el código del local liberado para asignación futura.
* **Regla crítica:** Si el negocio aún tiene deuda pendiente, el sistema responde `409 Conflict` prohibiendo la baja. Solo permite baja lógica con saldo en $0.

---

### PASO 10: Listar Todos los Negocios Registrados (HU-11)
**[GET]** `http://18.118.93.143:8082/api/negocios?pagina=0&tamano=10`
* **Listado:** Nueva pestaña (`+`), método `GET`. Con Authorization `Bearer Token`.
* **Respuesta:** Clic en **Send**. Devuelve la lista paginada de todos los locales guardados en RDS MySQL con su saldo pendiente.

---

### PASO 11: Buscar y Filtrar Negocios Avanzado (HU-12)
**[GET]** `http://18.118.93.143:8082/api/negocios?conSaldo=true`
* **Método y URL:** Nueva pestaña (`+`), método `GET`.
* **Seguridad:** Pestaña **Authorization** -> **Bearer Token**.
* **Parámetros de Búsqueda (Pestaña Params):** Puedes usar y combinar libremente:
  * `conSaldo` : `true` *(Muestra únicamente negocios morosos con saldo pendiente)*
  * `nombre` : `Cafeteria` *(Búsqueda por coincidencia de nombre)*
  * `local` : `L-105` *(Búsqueda por número o código del local)*
  * `documento` : `1090123456` *(Búsqueda por cédula del titular)*
  * `incluirInactivos` : `true` *(Incluye locales que fueron dados de baja)*
* **Respuesta:** Clic en **Send**. Respuesta `200 OK` con el listado paginado filtrado.

---

## RESUMEN PARA RESPONDERLE AL PROFESOR EN LA SUSTENTACIÓN

* **1. ¿Cómo se comunican?** Los microservicios no hacen llamadas HTTP síncronas entre sí para no saturar la red. La comunicación es desacoplada (*Stateless*): AuthCore firma el JWT con HS512 (o HS384) y Domain Service valida la firma localmente con la misma clave secreta compartida.
* **2. ¿Cómo conviven en AWS?** En la instancia EC2 coexisten mediante puertos distintos: AuthCore en 8080 y SIGEPAC en 8082, administrados por servicios `systemd` con reinicio automático (`Restart=always`).
* **3. ¿Por qué se usó Swap?** Se configuró un `/swapfile` de 1.5 GB en disco para evitar que el OOM Killer de Linux mate los procesos JVM en la máquina `t2.micro` de solo 1 GB de RAM física.
* **4. ¿Por qué 0 clases cambiaron de H2 a MySQL?** Por arquitectura hexagonal y el principio DIP (Inversión de Dependencias). El núcleo de negocio solo conoce interfaces (puertos); el cambio de motor de base de datos solo requirió modificar el `pom.xml` y `application-prod.yml`.
* **5. ¿Cuáles son las reglas de negocio clave?**
  * Política FIFO estricta en pagos (se amortiza la deuda más antigua primero).
  * No se admiten pagos con saldo a favor (pago mayor a la deuda total devuelve `409 Conflict`).
  * Los pagos son inmutables (no se editan ni se eliminan; se anulan).
  * No se permite dar de baja un negocio que mantenga deudas pendientes (`409 Conflict`).
