import { peticion } from './http'
import type { NegocioResponse } from './negocioApi'

/** Contratos del Domain Service para deudas (HU-9), pagos y estado de cuenta (HU-10). */
export type ConceptoDeuda = 'ADMINISTRACION' | 'ALQUILER'
export type EstadoDeuda = 'PENDIENTE' | 'PAGADA'
export type EstadoPago = 'VIGENTE' | 'ANULADO'

export interface DeudaResponse {
  id: number
  negocioId: number
  concepto: ConceptoDeuda
  anio: number
  mes: number
  valor: number
  pagado: number
  saldo: number
  estado: EstadoDeuda
}

export interface AplicacionResponse {
  deudaId: number
  monto: number
}

export interface PagoResponse {
  id: number
  negocioId: number
  fecha: string // YYYY-MM-DD
  monto: number
  estado: EstadoPago
  aplicaciones: AplicacionResponse[]
}

export interface ComprobantePagoResponse {
  pago: PagoResponse
  saldoAnterior: number
  saldoNuevo: number
}

export interface EstadoCuentaResponse {
  negocio: NegocioResponse
  deudas: DeudaResponse[] // ordenadas por período (más antiguo primero)
  pagos: PagoResponse[] // ordenados por fecha, incluye los anulados
  totalDeudas: number
  totalPagado: number // solo pagos vigentes
  saldo: number
}

export interface DeudaRequest {
  concepto: ConceptoDeuda
  anio: number
  mes: number
  valor: number
}

export interface PagoRequest {
  fecha: string
  monto: number
}

export const cuentaApi = {
  estadoCuenta: (negocioId: number) =>
    peticion<EstadoCuentaResponse>('GET', `/api/negocios/${negocioId}/estado-cuenta`),

  /** HU-9 */
  registrarDeuda: (negocioId: number, datos: DeudaRequest) =>
    peticion<DeudaResponse>('POST', `/api/negocios/${negocioId}/deudas`, datos),
  corregirDeuda: (deudaId: number, valor: number) =>
    peticion<DeudaResponse>('PUT', `/api/deudas/${deudaId}`, { valor }),

  /** HU-10: el backend aplica el pago a las deudas más antiguas primero (FIFO) y devuelve el comprobante. */
  registrarPago: (negocioId: number, datos: PagoRequest) =>
    peticion<ComprobantePagoResponse>('POST', `/api/negocios/${negocioId}/pagos`, datos),
  anularPago: (pagoId: number) => peticion<PagoResponse>('POST', `/api/pagos/${pagoId}/anulacion`),
}
