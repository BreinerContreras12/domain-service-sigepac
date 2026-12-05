import type { ComprobantePagoResponse, DeudaResponse } from '../../api/cuentaApi'
import type { NegocioResponse } from '../../api/negocioApi'
import { Modal } from '../Modal'
import { formatoFecha, formatoPeriodo, formatoPesos, textoConcepto } from '../../utils/formato'

/** Comprobante que devuelve el backend al registrar un pago: saldo antes, saldo después y a qué deudas se aplicó. */
interface Props {
  comprobante: ComprobantePagoResponse
  negocio: NegocioResponse
  deudas: DeudaResponse[] // para mostrar el período y concepto de cada aplicación
  onCerrar: () => void
}

export function ComprobanteModal({ comprobante, negocio, deudas, onCerrar }: Props) {
  const { pago, saldoAnterior, saldoNuevo } = comprobante
  const porId = new Map(deudas.map((d) => [d.id, d]))
  // Al consultar un pago antiguo desde la tabla no se conocen los saldos de ese momento: esa sección se omite.
  const conSaldos = Number.isFinite(saldoAnterior) && Number.isFinite(saldoNuevo)

  return (
    <Modal
      titulo={conSaldos ? 'Comprobante de pago' : `Detalle del pago N.º ${pago.id}`}
      ancho="amplio"
      onCerrar={onCerrar}
      pie={
        <>
          <button className="boton boton--secundario no-imprimir" onClick={() => window.print()}>
            Imprimir
          </button>
          <button className="boton boton--primario no-imprimir" onClick={onCerrar}>
            Listo
          </button>
        </>
      }
    >
      <div className="comprobante">
        <div className="comprobante__encabezado">
          <div>
            <div className="marca__sigla">SIGEPAC</div>
            <div className="texto-suave">Administración de la plaza cívica</div>
          </div>
          <div className="comprobante__numero">
            <span className="texto-suave">Pago N.º</span>
            <strong>{pago.id}</strong>
          </div>
        </div>

        <dl className="comprobante__datos">
          <dt>Negocio</dt>
          <dd>
            {negocio.nombre} · Local {negocio.local}
          </dd>
          <dt>Propietario</dt>
          <dd>
            {negocio.nombrePropietario} · {negocio.documentoPropietario}
          </dd>
          <dt>Fecha</dt>
          <dd>{formatoFecha(pago.fecha)}</dd>
          <dt>Monto pagado</dt>
          <dd className="fuerte">{formatoPesos(pago.monto)}</dd>
        </dl>

        <h3 className="comprobante__subtitulo">Aplicado a</h3>
        <table className="tabla tabla--compacta">
          <thead>
            <tr>
              <th>Período</th>
              <th>Concepto</th>
              <th className="num">Abono</th>
            </tr>
          </thead>
          <tbody>
            {pago.aplicaciones.map((a) => {
              const d = porId.get(a.deudaId)
              return (
                <tr key={a.deudaId}>
                  <td>{d ? formatoPeriodo(d.anio, d.mes) : `Deuda ${a.deudaId}`}</td>
                  <td>{d ? textoConcepto(d.concepto) : '—'}</td>
                  <td className="num">{formatoPesos(a.monto)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>

        {conSaldos && (
        <div className="comprobante__saldos">
          <div>
            <span className="texto-suave">Saldo anterior</span>
            <strong>{formatoPesos(saldoAnterior)}</strong>
          </div>
          <div>
            <span className="texto-suave">Saldo nuevo</span>
            <strong className={saldoNuevo > 0 ? 'saldo--debe' : 'saldo--aldia'}>{formatoPesos(saldoNuevo)}</strong>
          </div>
        </div>
        )}
      </div>
    </Modal>
  )
}
