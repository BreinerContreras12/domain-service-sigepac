import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ApiError } from '../api/http'
import { cuentaApi } from '../api/cuentaApi'
import type { ComprobantePagoResponse, DeudaResponse, EstadoCuentaResponse, PagoResponse } from '../api/cuentaApi'
import { Confirmacion } from '../components/Confirmacion'
import { ErrorApi } from '../components/Modal'
import { ComprobanteModal } from '../components/cuenta/ComprobanteModal'
import { DeudaModal } from '../components/cuenta/DeudaModal'
import { PagoModal } from '../components/cuenta/PagoModal'
import { formatoFecha, formatoPeriodo, formatoPesos, textoConcepto } from '../utils/formato'

type Ventana =
  | { tipo: 'nueva-deuda' }
  | { tipo: 'corregir-deuda'; deuda: DeudaResponse }
  | { tipo: 'pago' }
  | { tipo: 'comprobante'; comprobante: ComprobantePagoResponse }
  | { tipo: 'anular'; pago: PagoResponse }
  | null

/**
 * Estado de cuenta de un negocio (ruta /negocios/:id).
 * Reúne HU-9 (deudas) y HU-10 (pagos, comprobante y anulación). Después de cada operación
 * se vuelve a pedir el estado de cuenta al backend: los saldos siempre los calcula el dominio.
 */
export function EstadoCuentaPage() {
  const negocioId = Number(useParams().id)
  const [cuenta, setCuenta] = useState<EstadoCuentaResponse | null>(null)
  const [error, setError] = useState<ApiError | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)
  const [ventana, setVentana] = useState<Ventana>(null)
  const [anulando, setAnulando] = useState(false)
  const [errorAnular, setErrorAnular] = useState<ApiError | null>(null)

  const cargar = useCallback(async () => {
    try {
      setCuenta(await cuentaApi.estadoCuenta(negocioId))
      setError(null)
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError(0, String(e)))
    }
  }, [negocioId])

  useEffect(() => {
    void cargar()
  }, [cargar])

  function exito(texto: string) {
    setVentana(null)
    setMensaje(texto)
    void cargar()
  }

  async function confirmarAnulacion(pago: PagoResponse) {
    setAnulando(true)
    setErrorAnular(null)
    try {
      await cuentaApi.anularPago(pago.id)
      exito(`Se anuló el pago N.º ${pago.id} por ${formatoPesos(pago.monto)}. Los saldos de sus deudas fueron restituidos.`)
    } catch (e) {
      setErrorAnular(e instanceof ApiError ? e : new ApiError(0, String(e)))
    } finally {
      setAnulando(false)
    }
  }

  if (!cuenta) {
    return (
      <section>
        <Link to="/negocios" className="volver">
          ← Volver a negocios
        </Link>
        {error ? <ErrorApi error={error} /> : <div className="tarjeta">Cargando estado de cuenta…</div>}
      </section>
    )
  }

  const { negocio: n, deudas, pagos } = cuenta
  const activo = n.estado === 'ACTIVO'
  const deudaPorId = new Map(deudas.map((d) => [d.id, d]))

  return (
    <section>
      <Link to="/negocios" className="volver">
        ← Volver a negocios
      </Link>

      <div className="pagina__encabezado">
        <div>
          <h1 className="pagina__titulo">
            {n.nombre}{' '}
            <span className={`insignia ${activo ? 'insignia--activo' : 'insignia--inactivo'}`}>
              {activo ? 'Activo' : 'Dado de baja'}
            </span>
          </h1>
          <p className="pagina__subtitulo">
            Local <strong>{n.local}</strong> · {n.nombrePropietario} ({n.documentoPropietario})
            {n.telefonoPropietario && ` · Tel. ${n.telefonoPropietario}`}
          </p>
        </div>
        {activo && (
          <div className="acciones-pagina">
            <Link to={`/negocios/${n.id}/editar`} className="boton boton--secundario">
              Editar datos
            </Link>
            <button className="boton boton--secundario" onClick={() => setVentana({ tipo: 'nueva-deuda' })}>
              + Registrar deuda
            </button>
            <button
              className="boton boton--primario"
              onClick={() => setVentana({ tipo: 'pago' })}
              disabled={cuenta.saldo <= 0}
              title={cuenta.saldo <= 0 ? 'El negocio no tiene saldo pendiente' : undefined}
            >
              Registrar pago
            </button>
          </div>
        )}
      </div>

      {mensaje && (
        <div className="alerta alerta--exito alerta--cerrable" role="status">
          <span>{mensaje}</span>
          <button className="alerta__cerrar" onClick={() => setMensaje(null)} aria-label="Cerrar">
            ×
          </button>
        </div>
      )}
      <ErrorApi error={error} />
      {!activo && (
        <div className="alerta alerta--aviso">
          Este negocio fue dado de baja: su historial se conserva, pero no admite nuevas deudas ni pagos.
        </div>
      )}

      <div className="indicadores">
        <div className="indicador">
          <span className="indicador__etiqueta">Total cobrado</span>
          <span className="indicador__valor">{formatoPesos(cuenta.totalDeudas)}</span>
        </div>
        <div className="indicador">
          <span className="indicador__etiqueta">Total pagado</span>
          <span className="indicador__valor">{formatoPesos(cuenta.totalPagado)}</span>
        </div>
        <div className={`indicador ${cuenta.saldo > 0 ? 'indicador--debe' : 'indicador--aldia'}`}>
          <span className="indicador__etiqueta">Saldo pendiente</span>
          <span className="indicador__valor">{formatoPesos(cuenta.saldo)}</span>
        </div>
      </div>

      <div className="tarjeta tarjeta--tabla seccion">
        <h2 className="seccion__titulo">Deudas</h2>
        <table className="tabla">
          <thead>
            <tr>
              <th>Período</th>
              <th>Concepto</th>
              <th className="num">Valor</th>
              <th className="num">Pagado</th>
              <th className="num">Saldo</th>
              <th>Estado</th>
              <th className="acciones">Acciones</th>
            </tr>
          </thead>
          <tbody>
            {deudas.length === 0 && (
              <tr>
                <td colSpan={7} className="tabla__vacia">
                  No hay deudas registradas para este negocio.
                </td>
              </tr>
            )}
            {deudas.map((d) => (
              <tr key={d.id}>
                <td className="fuerte">{formatoPeriodo(d.anio, d.mes)}</td>
                <td>{textoConcepto(d.concepto)}</td>
                <td className="num">{formatoPesos(d.valor)}</td>
                <td className="num">{formatoPesos(d.pagado)}</td>
                <td className={`num ${d.saldo > 0 ? 'saldo--debe' : 'saldo--aldia'}`}>{formatoPesos(d.saldo)}</td>
                <td>
                  <EstadoDeuda deuda={d} />
                </td>
                <td className="acciones">
                  {activo && (
                    <button className="enlace-accion" onClick={() => setVentana({ tipo: 'corregir-deuda', deuda: d })}>
                      Corregir valor
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="tarjeta tarjeta--tabla seccion">
        <h2 className="seccion__titulo">Pagos</h2>
        <table className="tabla">
          <thead>
            <tr>
              <th>N.º</th>
              <th>Fecha</th>
              <th className="num">Monto</th>
              <th>Aplicado a</th>
              <th>Estado</th>
              <th className="acciones">Acciones</th>
            </tr>
          </thead>
          <tbody>
            {pagos.length === 0 && (
              <tr>
                <td colSpan={6} className="tabla__vacia">
                  No hay pagos registrados.
                </td>
              </tr>
            )}
            {pagos.map((p) => (
              <tr key={p.id} className={p.estado === 'ANULADO' ? 'fila--anulada' : undefined}>
                <td className="fuerte">{p.id}</td>
                <td>{formatoFecha(p.fecha)}</td>
                <td className="num monto">{formatoPesos(p.monto)}</td>
                <td className="aplicaciones">
                  {p.aplicaciones.map((a) => {
                    const d = deudaPorId.get(a.deudaId)
                    return (
                      <div key={a.deudaId}>
                        {d ? `${formatoPeriodo(d.anio, d.mes)} · ${textoConcepto(d.concepto)}` : `Deuda ${a.deudaId}`}:{' '}
                        {formatoPesos(a.monto)}
                      </div>
                    )
                  })}
                </td>
                <td>
                  <span className={`insignia ${p.estado === 'VIGENTE' ? 'insignia--activo' : 'insignia--anulado'}`}>
                    {p.estado === 'VIGENTE' ? 'Vigente' : 'Anulado'}
                  </span>
                </td>
                <td className="acciones">
                  {p.estado === 'VIGENTE' && (
                    <>
                      <button
                        className="enlace-accion"
                        onClick={() =>
                          setVentana({
                            tipo: 'comprobante',
                            comprobante: { pago: p, saldoAnterior: NaN, saldoNuevo: NaN },
                          })
                        }
                      >
                        Ver
                      </button>
                      {activo && (
                        <button
                          className="enlace-accion enlace-accion--peligro"
                          onClick={() => {
                            setErrorAnular(null)
                            setVentana({ tipo: 'anular', pago: p })
                          }}
                        >
                          Anular
                        </button>
                      )}
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {ventana?.tipo === 'nueva-deuda' && (
        <DeudaModal negocioId={n.id} onGuardada={exito} onCerrar={() => setVentana(null)} />
      )}
      {ventana?.tipo === 'corregir-deuda' && (
        <DeudaModal negocioId={n.id} deuda={ventana.deuda} onGuardada={exito} onCerrar={() => setVentana(null)} />
      )}
      {ventana?.tipo === 'pago' && (
        <PagoModal
          negocioId={n.id}
          saldo={cuenta.saldo}
          onRegistrado={(comprobante) => {
            setVentana({ tipo: 'comprobante', comprobante })
            setMensaje(`Se registró el pago N.º ${comprobante.pago.id} por ${formatoPesos(comprobante.pago.monto)}.`)
            void cargar()
          }}
          onCerrar={() => setVentana(null)}
        />
      )}
      {ventana?.tipo === 'comprobante' && (
        <ComprobanteModal comprobante={ventana.comprobante} negocio={n} deudas={deudas} onCerrar={() => setVentana(null)} />
      )}
      {ventana?.tipo === 'anular' && (
        <Confirmacion
          titulo={`Anular pago N.º ${ventana.pago.id}`}
          textoConfirmar="Anular pago"
          peligro
          procesando={anulando}
          error={errorAnular?.message}
          onConfirmar={() => confirmarAnulacion(ventana.pago)}
          onCancelar={() => setVentana(null)}
        >
          <p>
            ¿Anular el pago de <strong>{formatoPesos(ventana.pago.monto)}</strong> del {formatoFecha(ventana.pago.fecha)}?
          </p>
          <p className="texto-suave">
            Los pagos no se borran ni se editan: se anulan. El valor abonado vuelve a quedar pendiente en cada deuda y el
            pago queda en el historial como anulado. Esta acción no se puede deshacer.
          </p>
        </Confirmacion>
      )}
    </section>
  )
}

function EstadoDeuda({ deuda }: { deuda: DeudaResponse }) {
  if (deuda.estado === 'PAGADA') return <span className="insignia insignia--activo">Pagada</span>
  if (deuda.pagado > 0) return <span className="insignia insignia--parcial">Abono parcial</span>
  return <span className="insignia insignia--pendiente">Pendiente</span>
}
