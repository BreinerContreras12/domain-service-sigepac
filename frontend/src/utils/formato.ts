/** Formatos de presentación en español de Colombia. */

const pesos = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
})

export function formatoPesos(valor: number | null | undefined): string {
  return pesos.format(Number(valor ?? 0))
}

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

export function nombreMes(mes: number): string {
  return MESES[mes - 1] ?? String(mes)
}

/** "Septiembre 2026" */
export function formatoPeriodo(anio: number, mes: number): string {
  const m = nombreMes(mes)
  return `${m.charAt(0).toUpperCase()}${m.slice(1)} ${anio}`
}

/** "2026-10-20" -> "20 oct. 2026" (sin desfase de zona horaria: la fecha viene sin hora). */
export function formatoFecha(iso: string): string {
  const [a, m, d] = iso.split('-').map(Number)
  return new Date(a, m - 1, d).toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' })
}

/** Fecha de hoy en Colombia (el backend usa America/Bogota y rechaza fechas futuras). */
export function hoyEnBogota(): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Bogota' }).format(new Date())
}

export function textoConcepto(c: string): string {
  return c === 'ADMINISTRACION' ? 'Administración' : c === 'ALQUILER' ? 'Alquiler' : c
}
