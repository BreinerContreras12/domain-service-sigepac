import { peticion } from './http'

/** Contratos del Domain Service (mismos nombres que los DTO de Java en adapters/in/rest/dto). */
export type EstadoNegocio = 'ACTIVO' | 'INACTIVO'

export interface NegocioResponse {
  id: number
  nombre: string
  local: string
  estado: EstadoNegocio
  documentoPropietario: string
  nombrePropietario: string
  telefonoPropietario: string | null
}

/** Cuerpo de POST /api/negocios y PUT /api/negocios/{id} (NegocioRequest en Java). */
export interface NegocioRequest {
  nombre: string
  local: string
  documentoPropietario: string
  nombrePropietario: string
  telefonoPropietario: string | null
}

export interface ResumenNegocioResponse {
  negocio: NegocioResponse
  saldoPendiente: number
}

export interface PaginaNegociosResponse {
  contenido: ResumenNegocioResponse[]
  pagina: number
  tamano: number
  totalElementos: number
  totalPaginas: number
}

/** HU-11 / HU-12: todos los filtros son opcionales y se pueden combinar. */
export interface FiltrosNegocio {
  nombre?: string // contiene (no distingue mayúsculas)
  local?: string // código exacto, p. ej. L-101
  documento?: string // documento exacto del propietario
  conSaldo?: boolean // true: deben dinero · false: al día · undefined: todos
  incluirInactivos?: boolean
  pagina?: number // empieza en 0
  tamano?: number // máximo 100
}

/** Arma la query string omitiendo lo vacío: el backend rechaza un filtro vacío (400). */
function queryString(f: FiltrosNegocio): string {
  const p = new URLSearchParams()
  if (f.nombre?.trim()) p.set('nombre', f.nombre.trim())
  if (f.local?.trim()) p.set('local', f.local.trim().toUpperCase())
  if (f.documento?.trim()) p.set('documento', f.documento.trim().toUpperCase())
  if (f.conSaldo !== undefined) p.set('conSaldo', String(f.conSaldo))
  if (f.incluirInactivos) p.set('incluirInactivos', 'true')
  p.set('pagina', String(f.pagina ?? 0))
  p.set('tamano', String(f.tamano ?? 20))
  return p.toString()
}

export const negocioApi = {
  /** HU-11 / HU-12 */
  buscar: (filtros: FiltrosNegocio) =>
    peticion<PaginaNegociosResponse>('GET', `/api/negocios?${queryString(filtros)}`),

  /** HU-8: consultar, registrar, editar y dar de baja (baja lógica: queda INACTIVO). */
  obtener: (id: number) => peticion<NegocioResponse>('GET', `/api/negocios/${id}`),
  crear: (datos: NegocioRequest) => peticion<NegocioResponse>('POST', '/api/negocios', datos),
  editar: (id: number, datos: NegocioRequest) => peticion<NegocioResponse>('PUT', `/api/negocios/${id}`, datos),
  darDeBaja: (id: number) => peticion<NegocioResponse>('DELETE', `/api/negocios/${id}`),
}
