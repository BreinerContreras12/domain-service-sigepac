import { useState } from 'react'
import type { FormEvent } from 'react'
import { ApiError } from '../../api/http'
import { cuentaApi } from '../../api/cuentaApi'
import type { ComprobantePagoResponse } from '../../api/cuentaApi'
import { ErrorApi, Modal } from '../Modal'
import { formatoPesos, hoyEnBogota } from '../../utils/formato'

/**
 * HU-10: registrar un pago. El frontend solo envía fecha y monto; el reparto entre deudas
 * (primero la más antigua) lo decide el dominio en AplicacionPagoService y llega en el comprobante.
 */
interface Props {
  negocioId: number
  saldo: number
  onRegistrado: (comprobante: ComprobantePagoResponse) => void
  onCerrar: () => void
}

export function PagoModal({ negocioId, saldo, onRegistrado, onCerrar }: Props) {
  const hoy = hoyEnBogota()
  const [fecha, setFecha] = useState(hoy)
  const [monto, setMonto] = useState('')
  const [errorCampo, setErrorCampo] = useState<string | null>(null)
  const [error, setError] = useState<ApiError | null>(null)
  const [guardando, setGuardando] = useState(false)

  async function guardar(e: FormEvent) {
    e.preventDefault()
    setError(null)
    const m = Number(monto)
    if (!fecha) return setErrorCampo('La fecha es obligatoria')
    if (fecha > hoy) return setErrorCampo('La fecha del pago no puede ser futura')
    if (!monto || !Number.isFinite(m) || m <= 0) return setErrorCampo('El monto debe ser mayor que cero')
    if (m > saldo) return setErrorCampo(`El monto supera el saldo pendiente (${formatoPesos(saldo)})`)
    setErrorCampo(null)

    setGuardando(true)
    try {
      onRegistrado(await cuentaApi.registrarPago(negocioId, { fecha, monto: m }))
    } catch (err) {
      setError(err instanceof ApiError ? err : new ApiError(0, String(err)))
    } finally {
      setGuardando(false)
    }
  }

  return (
    <Modal
      titulo="Registrar pago"
      bloqueado={guardando}
      onCerrar={onCerrar}
      pie={
        <>
          <button className="boton boton--secundario" onClick={onCerrar} disabled={guardando}>
            Cancelar
          </button>
          <button className="boton boton--primario" type="submit" form="form-pago" disabled={guardando}>
            {guardando ? 'Registrando…' : 'Registrar pago'}
          </button>
        </>
      }
    >
      <form id="form-pago" onSubmit={guardar} noValidate>
        <ErrorApi error={error} />
        <div className="saldo-destacado">
          <span>Saldo pendiente</span>
          <strong>{formatoPesos(saldo)}</strong>
        </div>

        <div className="rejilla rejilla--2">
          <label className="campo">
            <span className="campo__etiqueta">Fecha del pago</span>
            <input className="campo__control" type="date" max={hoy} value={fecha} onChange={(e) => setFecha(e.target.value)} />
          </label>
          <label className="campo">
            <span className="campo__etiqueta">Monto (COP)</span>
            <div className="control-con-boton">
              <input
                className="campo__control"
                type="number"
                min={0}
                step="0.01"
                inputMode="decimal"
                placeholder="Ej. 130000"
                value={monto}
                onChange={(e) => setMonto(e.target.value)}
                autoFocus
              />
              <button type="button" className="boton boton--secundario" onClick={() => setMonto(String(saldo))}>
                Todo
              </button>
            </div>
          </label>
        </div>
        {errorCampo && <div className="campo__error bloque">{errorCampo}</div>}
        <p className="texto-suave nota">
          El pago se aplica automáticamente a las deudas más antiguas primero. Puede cubrir varias y dejar una parcial.
        </p>
      </form>
    </Modal>
  )
}
