/**
 * Cliente HTTP único de la aplicación.
 * - Agrega el token JWT (Authorization: Bearer ...) a cada petición.
 * - Convierte cualquier respuesta de error en un ApiError con un mensaje legible.
 * - Si el servidor responde 401 (token vencido o inválido), avisa para cerrar la sesión.
 *
 * Las pantallas nunca llaman a fetch directamente: usan las funciones de src/api/*.
 */

export class ApiError extends Error {
  readonly status: number
  readonly detalles: string[]

  constructor(status: number, mensaje: string, detalles: string[] = []) {
    super(mensaje)
    this.status = status
    this.detalles = detalles
  }
}

const CLAVE_TOKEN = 'sigepac.token'

export const almacenToken = {
  leer: (): string | null => sessionStorage.getItem(CLAVE_TOKEN),
  guardar: (token: string) => sessionStorage.setItem(CLAVE_TOKEN, token),
  borrar: () => sessionStorage.removeItem(CLAVE_TOKEN),
}

/** Lo registra AuthContext para cerrar la sesión cuando el servidor rechaza el token. */
let alNoAutorizado: () => void = () => {}
export function registrarAlNoAutorizado(fn: () => void) {
  alNoAutorizado = fn
}

type Metodo = 'GET' | 'POST' | 'PUT' | 'DELETE'

export async function peticion<T>(metodo: Metodo, ruta: string, cuerpo?: unknown): Promise<T> {
  const encabezados: Record<string, string> = { Accept: 'application/json' }
  if (cuerpo !== undefined) encabezados['Content-Type'] = 'application/json'
  const token = almacenToken.leer()
  if (token) encabezados.Authorization = `Bearer ${token}`

  let respuesta: Response
  try {
    respuesta = await fetch(ruta, {
      method: metodo,
      headers: encabezados,
      body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
    })
  } catch {
    throw new ApiError(0, 'No se pudo conectar con el servidor. Verifique que los servicios estén encendidos.')
  }

  const texto = await respuesta.text()
  const datos = texto ? intentarJson(texto) : null

  if (!respuesta.ok) {
    if (respuesta.status === 401 && token) alNoAutorizado()
    throw new ApiError(
      respuesta.status,
      formatearMontos(mensajeDeError(respuesta.status, datos)),
      detallesDeError(datos).map(formatearMontos),
    )
  }
  return datos as T
}

/**
 * El backend escribe los montos en sus mensajes como BigDecimal ("2160000.00").
 * Aquí se muestran en pesos colombianos ("$ 2.160.000") para que el usuario los lea fácilmente.
 * También se escriben en minúscula los conceptos (ALQUILER -> alquiler).
 */
const pesos = new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 2 })
export function formatearMontos(texto: string): string {
  return texto
    .replace(/(?<![\d.-])(\d+)\.(\d{2})(?![\d.])/g, (_, entero: string, decimales: string) =>
      pesos.format(Number(`${entero}.${decimales}`)),
    )
    .replace(/\bADMINISTRACION\b/g, 'administración')
    .replace(/\bALQUILER\b/g, 'alquiler')
}

function intentarJson(texto: string): unknown {
  try {
    return JSON.parse(texto)
  } catch {
    return null
  }
}

/**
 * Los dos backends responden errores con formas distintas:
 *  - Domain Service: { status, error, mensaje, detalles[] }
 *  - AuthCore:       { error }
 */
function mensajeDeError(status: number, datos: unknown): string {
  if (datos && typeof datos === 'object') {
    const d = datos as Record<string, unknown>
    if (typeof d.mensaje === 'string') return d.mensaje
    if (typeof d.error === 'string') return d.error
  }
  if (status === 401) return 'Su sesión no es válida o expiró. Inicie sesión de nuevo.'
  if (status === 403) return 'No tiene permiso para esta operación.'
  if (status >= 500) return 'Error interno del servidor.'
  return `Error ${status}`
}

function detallesDeError(datos: unknown): string[] {
  if (datos && typeof datos === 'object') {
    const detalles = (datos as Record<string, unknown>).detalles
    if (Array.isArray(detalles)) return detalles.filter((x): x is string => typeof x === 'string')
  }
  return []
}
