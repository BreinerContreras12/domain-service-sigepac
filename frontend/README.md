# SIGEPAC · Frontend

Interfaz web para la administración de la plaza cívica. Hecha con **React + Vite + TypeScript**.
Consume dos servicios: **AuthCore** (login) y **Domain Service** (negocios, deudas, pagos).

## Cómo se conecta con los backends

```
Navegador ──► http://localhost:5173  (Vite)
                 │
                 ├─ /api/auth/**  ──►  AuthCore         :8081   (emite el JWT)
                 └─ /api/**       ──►  Domain Service   :8082   (valida el JWT y responde)
```

- El navegador solo habla con **un origen** (`localhost:5173`). Vite reenvía cada petición al servicio que le
  corresponde (proxy en `vite.config.ts`). Por eso **no hay problemas de CORS** y **no se modificó el código de los backends**.
- El frontend vive en `frontend/`, fuera de `src/` de Java. Maven no lo compila y las pruebas de ArchUnit no lo ven,
  así que la arquitectura hexagonal del backend queda intacta. Para el backend, el frontend es solo un cliente
  más del adaptador REST (igual que `requests.http`).

## Flujo de inicio de sesión

1. El usuario escribe usuario y contraseña → `POST /api/auth/login` (AuthCore).
2. AuthCore responde `{ token }`: un JWT firmado con `sub` (usuario), `uid`, `roles` y `exp` (vence en 1 hora).
3. El frontend guarda el token en `sessionStorage` (se borra al cerrar la pestaña).
4. Cada petición al Domain Service lleva `Authorization: Bearer <token>`. El Domain Service valida la firma
   con la **misma clave** que usó AuthCore; el frontend nunca conoce esa clave.
5. Si el token vence o el servidor responde 401, la sesión se cierra sola y se vuelve al login.

## Estructura

```
src/
  api/          Comunicación con los servicios (un solo lugar donde se hace fetch)
    cuentaApi.ts  Contratos de deudas, pagos y estado de cuenta
    http.ts       Cliente HTTP: agrega el token y traduce los errores a mensajes legibles
    authApi.ts    Contrato de AuthCore (login)
    negocioApi.ts Contratos de negocios en el Domain Service (mismos campos que los DTO de Java)
  auth/         Sesión del usuario
    AuthContext.tsx  Estado global de la sesión: iniciar, cerrar, vencimiento automático
    jwt.ts           Lee los datos del token (usuario, roles, vencimiento)
    RutaProtegida.tsx  Impide entrar a páginas internas sin sesión
  components/   Piezas reutilizables (Layout, Modal, Confirmacion)
    cuenta/       Ventanas del estado de cuenta: DeudaModal, PagoModal, ComprobanteModal
  pages/        Una pantalla por archivo (Login, Inicio, Negocios, …)
  utils/        Formatos (pesos colombianos) y validaciones de formularios
  styles.css    Estilos globales y paleta de colores
```

La idea es la misma separación de responsabilidades del backend: las **páginas** no saben cómo se hace una
petición HTTP; solo llaman funciones de `api/`. Si cambia una URL o el formato de un error, se toca un solo archivo.

## Pantallas

| Pantalla | Ruta | HU | Endpoint |
|---|---|---|---|
| Login | `/login` | — | `POST /api/auth/login` (AuthCore) |
| Negocios: listado y búsqueda | `/negocios` | HU-11, HU-12 | `GET /api/negocios?nombre&local&documento&conSaldo&incluirInactivos&pagina&tamano` |
| Registrar negocio | `/negocios/nuevo` | HU-8 | `POST /api/negocios` |
| Editar negocio | `/negocios/:id/editar` | HU-8 | `GET` y `PUT /api/negocios/{id}` |
| Dar de baja (ventana de confirmación en el listado) | `/negocios` | HU-8 | `DELETE /api/negocios/{id}` |
| Estado de cuenta | `/negocios/:id` | HU-10 | `GET /api/negocios/{id}/estado-cuenta` |
| Registrar / corregir deuda (ventana) | `/negocios/:id` | HU-9 | `POST /api/negocios/{id}/deudas` · `PUT /api/deudas/{id}` |
| Registrar pago + comprobante (ventana) | `/negocios/:id` | HU-10 | `POST /api/negocios/{id}/pagos` |
| Anular pago (ventana de confirmación) | `/negocios/:id` | HU-10 | `POST /api/pagos/{id}/anulacion` |

En **Negocios**, los filtros se guardan en la URL (por ejemplo `/negocios?nombre=pan&conSaldo=true`), así que la
búsqueda sobrevive a una recarga y funciona con los botones atrás/adelante. Los filtros vacíos no se envían, porque
el backend responde 400 ante un filtro vacío. Local y documento se envían en mayúsculas y buscan coincidencia exacta;
el nombre busca por "contiene".

**Validaciones del formulario de negocio** (`utils/validacionNegocio.ts`): repiten las reglas de los objetos de valor
del dominio (`CodigoLocal`, `Documento`, `Propietario`, `Negocio`) para avisar antes de enviar. La regla que manda sigue
siendo la del backend: si responde 409 (local ocupado, negocio con saldo, negocio inactivo), se muestra su mensaje.

**Baja lógica:** el negocio no se borra; queda `INACTIVO`, conserva su historial y libera el local. Si tiene saldo
pendiente, el backend responde 409 con el saldo y la ventana lo muestra.

**Estado de cuenta:** el frontend **no calcula saldos ni reparte pagos**. Envía solo fecha y monto; el dominio
(`AplicacionPagoService`) aplica el pago a las deudas más antiguas primero y devuelve un comprobante con el saldo anterior,
el nuevo y cada abono. Después de cada operación la página vuelve a pedir el estado de cuenta, así lo que se ve siempre
coincide con lo que calculó el backend. Los pagos no se editan ni se borran: se anulan y quedan tachados en el historial.

## Cómo ejecutarlo

### Opción rápida (Windows): un solo comando

Requisitos: MySQL encendido en el puerto 3306, Java 17+, Node.js 18+, y el repositorio de AuthCore clonado en
`Escritorio\authcore`. Desde la carpeta `domain-service-sigepac`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\iniciar-sigepac.ps1
```

El script abre una ventana para cada servicio (AuthCore, Domain Service y frontend), usa la misma clave JWT en los
dos backends, espera a que respondan y abre el navegador en http://localhost:5173 (usuario `admin`, clave `admin123`).
Si su MySQL tiene otro usuario o clave: `... iniciar-sigepac.ps1 -MySqlUsuario root -MySqlClave MiClave`.

**Los datos se conservan.** Por defecto el Domain Service usa H2 en memoria y todo se borra al apagarlo. El script
le indica que use MySQL local (base `sigepac_db`, creada sola la primera vez) mediante variables de entorno, sin
cambiar el código del backend. Para apagar todo, cierre las tres ventanas (o `Ctrl + C` en cada una).

### Opción manual

```powershell
# 1) AuthCore (puerto 8081)
cd $HOME\Desktop\authcore
$env:JWT_SECRET = "sigepac-clave-compartida-desarrollo-local-grupo4-2026-xyz"
$env:SPRING_DATASOURCE_URL = "jdbc:mysql://localhost:3306/authcore_db?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true&createDatabaseIfNotExist=true"
$env:SPRING_DATASOURCE_USERNAME = "root"
$env:SPRING_DATASOURCE_PASSWORD = "admin"
.\gradlew.bat bootRun

# 2) Domain Service (puerto 8082), en otra ventana
cd $HOME\Desktop\domain-service-sigepac
$env:JWT_SECRET_BASE64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("sigepac-clave-compartida-desarrollo-local-grupo4-2026-xyz"))
$env:SPRING_DATASOURCE_URL = "jdbc:mysql://localhost:3306/sigepac_db?useSSL=false&serverTimezone=America/Bogota&allowPublicKeyRetrieval=true&createDatabaseIfNotExist=true"
$env:SPRING_DATASOURCE_USERNAME = "root"
$env:SPRING_DATASOURCE_PASSWORD = "admin"
.\mvnw.cmd spring-boot:run

# 3) Frontend (puerto 5173), en otra ventana
cd $HOME\Desktop\domain-service-sigepac\frontend
npm install
npm run dev
```

Si los servicios corren en otra máquina (por ejemplo, EC2):

```powershell
$env:AUTHCORE_URL = "http://<ip>:8081"; $env:DOMAIN_URL = "http://<ip>:8082"; npm run dev
```

> **Importante:** AuthCore y Domain Service deben arrancar con la misma clave JWT. Si no, el login funciona
> pero el Domain Service responde 401 a todo, porque no reconoce la firma del token.
