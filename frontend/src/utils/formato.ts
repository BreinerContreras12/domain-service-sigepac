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
