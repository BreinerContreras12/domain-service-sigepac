import type { NegocioRequest } from '../api/negocioApi'

/**
 * Mismas reglas que los objetos de valor del dominio (CodigoLocal, Documento, Propietario, Negocio).
 * Validar aquí solo mejora la experiencia: el usuario ve el error antes de enviar.
 * La regla que manda sigue siendo la del backend; si algo se escapa, su mensaje se muestra igual.
 */
export type ErroresNegocio = Partial<Record<keyof NegocioRequest, string>>

const LOCAL = /^[A-Z0-9][A-Z0-9-]{0,14}$/
const DOCUMENTO = /^[A-Z0-9]{5,20}$/
const TELEFONO = /^[0-9+()\-\s]{7,20}$/

export function validarNegocio(d: NegocioRequest): ErroresNegocio {
  const e: ErroresNegocio = {}
  const nombre = d.nombre.trim()
  if (!nombre) e.nombre = 'El nombre del negocio es obligatorio'
  else if (nombre.length > 120) e.nombre = 'Máximo 120 caracteres'

  const local = d.local.trim().toUpperCase()
  if (!local) e.local = 'El código del local es obligatorio'
  else if (!LOCAL.test(local)) e.local = 'Use letras, números y guion (máximo 15). Ej. L-101'

  const documento = d.documentoPropietario.trim().toUpperCase()
  if (!documento) e.documentoPropietario = 'El documento es obligatorio'
  else if (!DOCUMENTO.test(documento)) e.documentoPropietario = 'De 5 a 20 letras o números, sin espacios ni puntos'

  const propietario = d.nombrePropietario.trim()
  if (!propietario) e.nombrePropietario = 'El nombre del propietario es obligatorio'
  else if (propietario.length > 120) e.nombrePropietario = 'Máximo 120 caracteres'

  const telefono = d.telefonoPropietario?.trim() ?? ''
  if (telefono && !TELEFONO.test(telefono)) e.telefonoPropietario = 'Entre 7 y 20 dígitos (se permiten + ( ) - y espacios)'
  return e
}

/** Normaliza antes de enviar: igual que hace el dominio al construir los objetos de valor. */
export function normalizarNegocio(d: NegocioRequest): NegocioRequest {
  const telefono = d.telefonoPropietario?.trim()
  return {
    nombre: d.nombre.trim(),
    local: d.local.trim().toUpperCase(),
    documentoPropietario: d.documentoPropietario.trim().toUpperCase(),
    nombrePropietario: d.nombrePropietario.trim(),
    telefonoPropietario: telefono ? telefono : null,
  }
}
