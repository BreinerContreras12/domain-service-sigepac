import { useState } from 'react'
import type { FormEvent } from 'react'
import { ApiError } from '../../api/http'
import { cuentaApi } from '../../api/cuentaApi'
import type { ConceptoDeuda, DeudaResponse } from '../../api/cuentaApi'
import { ErrorApi, Modal } from '../Modal'
import { formatoPesos, formatoPeriodo, hoyEnBogota, nombreMes } from '../../utils/formato'

/**
 * HU-9: registrar una deuda (alta) o corregir su valor (edición).
 * Una deuda se identifica por negocio + concepto + período: no se puede repetir (409).
 * Al corregir, el nuevo valor no puede quedar por debajo de lo ya pagado (409).
 */
interface Props {
  negocioId: number
  deuda?: DeudaResponse // si viene, es una corrección de valor
  onGuardada: (mensaje: string) => void
  onCerrar: () => void
}

export function DeudaModal({ negocioId, deuda, onGuardada, onCerrar }: Props) {
  const esCorreccion = deuda !== undefined
  const [anioActual, mesActual] = hoyEnBogota().split('-').map(Number)

  const [concepto, setConcepto] = useState<ConceptoDeuda>('ADMINISTRACION')
  const [anio, setAnio] = useState(String(anioActual))
  const [mes, setMes] = useState(String(mesActual))
  const [valor, setValor] = useState(deuda ? String(deuda.valor) : '')
  const [errorCampo, setErrorCampo] = useState<string | null>(null)
  const [error, setError] = useState<ApiError | null>(null)
  const [guardando, setGuardando] = useState(false)

  async function guardar(e: FormEvent) {
    e.preventDefault()
    setError(null)
    const v = Number(valor)
    const a = Number(anio)
    if (!esCorreccion && (!Number.isInteger(a) || a < 2000 || a > 2100)) return setErrorCampo('El año debe estar entre 2000 y 2100')
    if (!valor || !Number.isFinite(v) || v <= 0) return setErrorCampo('El valor debe ser mayor que cero')
    if (deuda && v < deuda.pagado) return setErrorCampo(`No puede ser menor que lo ya pagado (${formatoPesos(deuda.pagado)})`)
    setErrorCampo(null)

    setGuardando(true)
    try {
      if (deuda) {
        const d = await cuentaApi.corregirDeuda(deuda.id, v)
        onGuardada(`Se corrigió la deuda de ${formatoPeriodo(d.anio, d.mes)}: ahora es ${formatoPesos(d.valor)}.`)
      } else {
        const d = await cuentaApi.registrarDeuda(negocioId, { concepto, anio: a, mes: Number(mes), valor: v })
        onGuardada(`Se registró la deuda de ${formatoPeriodo(d.anio, d.mes)} por ${formatoPesos(d.valor)}.`)
      }
    } catch (err) {
      setError(err instanceof ApiError ? err : new ApiError(0, String(err)))
    } finally {
      setGuardando(false)
    }
  }

  return (
    <Modal
      titulo={esCorreccion ? 'Corregir valor de la deuda' : 'Registrar deuda'}
      bloqueado={guardando}
      onCerrar={onCerrar}
      pie={
        <>
          <button className="boton boton--secundario" onClick={onCerrar} disabled={guardando}>
            Cancelar
          </button>
          <button className="boton boton--primario" type="submit" form="form-deuda" disabled={guardando}>
            {guardando ? 'Guardando…' : esCorreccion ? 'Guardar corrección' : 'Registrar deuda'}
          </button>
        </>
      }
    >
      <form id="form-deuda" onSubmit={guardar} noValidate>
        <ErrorApi error={error} />
        {deuda ? (
          <div className="resumen-deuda">
            <div>
              <span className="texto-suave">Período</span>
              <strong>{formatoPeriodo(deuda.anio, deuda.mes)}</strong>
            </div>
            <div>
              <span className="texto-suave">Concepto</span>
              <strong>{deuda.concepto === 'ADMINISTRACION' ? 'Administración' : 'Alquiler'}</strong>
            </div>
            <div>
              <span className="texto-suave">Ya pagado</span>
              <strong>{formatoPesos(deuda.pagado)}</strong>
            </div>
          </div>
        ) : (
          <div className="rejilla rejilla--3">
            <label className="campo">
              <span className="campo__etiqueta">Concepto</span>
              <select className="campo__control" value={concepto} onChange={(e) => setConcepto(e.target.value as ConceptoDeuda)}>
                <option value="ADMINISTRACION">Administración</option>
                <option value="ALQUILER">Alquiler</option>
              </select>
            </label>
            <label className="campo">
              <span className="campo__etiqueta">Mes</span>
              <select className="campo__control capitalizar" value={mes} onChange={(e) => setMes(e.target.value)}>
                {Array.from({ length: 12 }, (_, i) => (
                  <option key={i + 1} value={i + 1}>
                    {nombreMes(i + 1)}
                  </option>
                ))}
              </select>
            </label>
            <label className="campo">
              <span className="campo__etiqueta">Año</span>
              <input className="campo__control" type="number" min={2000} max={2100} value={anio} onChange={(e) => setAnio(e.target.value)} />
            </label>
          </div>
        )}

        <label className={`campo ${errorCampo ? 'campo--error' : ''}`}>
          <span className="campo__etiqueta">{esCorreccion ? 'Nuevo valor' : 'Valor'} (COP)</span>
          <input
            className="campo__control"
            type="number"
            min={0}
            step="0.01"
            inputMode="decimal"
            placeholder="Ej. 100000"
            value={valor}
            onChange={(e) => setValor(e.target.value)}
            autoFocus
          />
          {errorCampo ? (
            <span className="campo__error">{errorCampo}</span>
          ) : (
            valor && Number(valor) > 0 && <span className="campo__ayuda">{formatoPesos(Number(valor))}</span>
          )}
        </label>
      </form>
    </Modal>
  )
}
