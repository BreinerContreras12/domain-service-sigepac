import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { Confirmacion } from '../components/Confirmacion'
import { ApiError } from '../api/http'
import { negocioApi } from '../api/negocioApi'
import type { FiltrosNegocio, PaginaNegociosResponse, ResumenNegocioResponse } from '../api/negocioApi'
import { formatoPesos } from '../utils/formato'

const TAMANOS = [10, 20, 50, 100]

/**
 * HU-11 (listado paginado) y HU-12 (búsqueda con filtros combinables).
 * Los filtros viven en la URL (?nombre=...&pagina=1): se pueden compartir, recargar
 * y usar los botones atrás/adelante del navegador sin perder la búsqueda.
 */
function leerFiltros(params: URLSearchParams): FiltrosNegocio {
  const conSaldo = params.get('conSaldo')
  return {
    nombre: params.get('nombre') ?? '',
    local: params.get('local') ?? '',
    documento: params.get('documento') ?? '',
    conSaldo: conSaldo === 'true' ? true : conSaldo === 'false' ? false : undefined,
    incluirInactivos: params.get('incluirInactivos') === 'true',
    pagina: Number(params.get('pagina') ?? 0) || 0,
    tamano: Number(params.get('tamano') ?? 20) || 20,
  }
}

function escribirFiltros(f: FiltrosNegocio): Record<string, string> {
  const r: Record<string, string> = {}
  if (f.nombre?.trim()) r.nombre = f.nombre.trim()
  if (f.local?.trim()) r.local = f.local.trim().toUpperCase()
  if (f.documento?.trim()) r.documento = f.documento.trim().toUpperCase()
  if (f.conSaldo !== undefined) r.conSaldo = String(f.conSaldo)
  if (f.incluirInactivos) r.incluirInactivos = 'true'
  if (f.pagina) r.pagina = String(f.pagina)
  if (f.tamano && f.tamano !== 20) r.tamano = String(f.tamano)
  return r
}

export function NegociosPage() {
  const [params, setParams] = useSearchParams()
  const filtros = leerFiltros(params)
  const claveBusqueda = params.toString()

  // Lo que el usuario está escribiendo; se aplica al pulsar "Buscar".
  const [borrador, setBorrador] = useState<FiltrosNegocio>(filtros)
  const [datos, setDatos] = useState<PaginaNegociosResponse | null>(null)
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)
  const [recarga, setRecarga] = useState(0)

  // Mensaje de éxito que deja el formulario al volver (registrar / editar).
  const ubicacion = useLocation()
  const navegar = useNavigate()
  const [mensaje, setMensaje] = useState<string | null>((ubicacion.state as { mensaje?: string } | null)?.mensaje ?? null)
  useEffect(() => {
    if (ubicacion.state) navegar(ubicacion.pathname + ubicacion.search, { replace: true, state: null })
  }, [ubicacion, navegar])

  // HU-8: baja lógica con confirmación.
  const [aDarDeBaja, setADarDeBaja] = useState<ResumenNegocioResponse | null>(null)
  const [procesandoBaja, setProcesandoBaja] = useState(false)
  const [errorBaja, setErrorBaja] = useState<ApiError | null>(null)

  useEffect(() => {
    let vigente = true
    const actuales = leerFiltros(new URLSearchParams(claveBusqueda))
    setBorrador(actuales)
    setCargando(true)
    setError(null)
    negocioApi
      .buscar(actuales)
      .then((r) => vigente && setDatos(r))
      .catch((e) => vigente && setError(e instanceof ApiError ? e : new ApiError(0, String(e))))
      .finally(() => vigente && setCargando(false))
    return () => {
      vigente = false
    }
  }, [claveBusqueda, recarga])

  function abrirBaja(r: ResumenNegocioResponse) {
    setErrorBaja(null)
    setADarDeBaja(r)
  }

  async function confirmarBaja() {
    if (!aDarDeBaja) return
    setProcesandoBaja(true)
    setErrorBaja(null)
    try {
      const n = await negocioApi.darDeBaja(aDarDeBaja.negocio.id)
      setADarDeBaja(null)
      setMensaje(`«${n.nombre}» fue dado de baja. El local ${n.local} quedó libre.`)
      setRecarga((x) => x + 1)
    } catch (e) {
      setErrorBaja(e instanceof ApiError ? e : new ApiError(0, String(e)))
    } finally {
      setProcesandoBaja(false)
    }
  }

  function aplicar(nuevos: FiltrosNegocio) {
    setParams(escribirFiltros(nuevos))
  }

  function buscar(e: FormEvent) {
    e.preventDefault()
    aplicar({ ...borrador, pagina: 0 })
  }

  function limpiar() {
    aplicar({ tamano: filtros.tamano })
  }

  const hayFiltros = Boolean(
    filtros.nombre || filtros.local || filtros.documento || filtros.conSaldo !== undefined || filtros.incluirInactivos,
  )
  const desde = datos && datos.totalElementos > 0 ? datos.pagina * datos.tamano + 1 : 0
  const hasta = datos ? datos.pagina * datos.tamano + datos.contenido.length : 0

  return (
    <section>
      <div className="pagina__encabezado">
        <div>
          <h1 className="pagina__titulo">Negocios</h1>
          <p className="pagina__subtitulo">Locales de la plaza, su propietario y el saldo pendiente.</p>
        </div>
        <Link to="/negocios/nuevo" className="boton boton--primario">
          + Registrar negocio
        </Link>
      </div>

      {mensaje && (
        <div className="alerta alerta--exito alerta--cerrable" role="status">
          <span>{mensaje}</span>
          <button className="alerta__cerrar" onClick={() => setMensaje(null)} aria-label="Cerrar">
            ×
          </button>
        </div>
      )}

      <form className="tarjeta filtros" onSubmit={buscar}>
        <label className="campo">
          <span className="campo__etiqueta">Nombre del negocio</span>
          <input
            className="campo__control"
            placeholder="Contiene…"
            value={borrador.nombre ?? ''}
            onChange={(e) => setBorrador({ ...borrador, nombre: e.target.value })}
          />
        </label>
        <label className="campo">
          <span className="campo__etiqueta">Local</span>
          <input
            className="campo__control"
            placeholder="Ej. L-101"
            value={borrador.local ?? ''}
            onChange={(e) => setBorrador({ ...borrador, local: e.target.value })}
          />
        </label>
        <label className="campo">
          <span className="campo__etiqueta">Documento propietario</span>
          <input
            className="campo__control"
            placeholder="Exacto"
            value={borrador.documento ?? ''}
            onChange={(e) => setBorrador({ ...borrador, documento: e.target.value })}
          />
        </label>
        <label className="campo">
          <span className="campo__etiqueta">Saldo</span>
          <select
            className="campo__control"
            value={borrador.conSaldo === undefined ? '' : String(borrador.conSaldo)}
            onChange={(e) =>
              setBorrador({ ...borrador, conSaldo: e.target.value === '' ? undefined : e.target.value === 'true' })
            }
          >
            <option value="">Todos</option>
            <option value="true">Con saldo pendiente</option>
            <option value="false">Al día</option>
          </select>
        </label>

        <div className="filtros__pie">
          <label className="casilla">
            <input
              type="checkbox"
              checked={borrador.incluirInactivos ?? false}
              onChange={(e) => setBorrador({ ...borrador, incluirInactivos: e.target.checked })}
            />
            Incluir negocios dados de baja
          </label>
          <div className="filtros__acciones">
            {hayFiltros && (
              <button type="button" className="boton boton--secundario" onClick={limpiar}>
                Limpiar filtros
              </button>
            )}
            <button className="boton boton--primario">Buscar</button>
          </div>
        </div>
      </form>

      {error && (
        <div className="alerta alerta--error" role="alert">
          {error.message}
          {error.detalles.length > 0 && (
            <ul className="alerta__detalles">
              {error.detalles.map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      <div className="tarjeta tarjeta--tabla">
        <table className="tabla">
          <thead>
            <tr>
              <th>Local</th>
              <th>Negocio</th>
              <th>Propietario</th>
              <th>Documento</th>
              <th>Teléfono</th>
              <th>Estado</th>
              <th className="num">Saldo pendiente</th>
              <th className="acciones">Acciones</th>
            </tr>
          </thead>
          <tbody>
            {cargando && !datos && (
              <tr>
                <td colSpan={8} className="tabla__vacia">
                  Cargando…
                </td>
              </tr>
            )}
            {datos && datos.contenido.length === 0 && (
              <tr>
                <td colSpan={8} className="tabla__vacia">
                  {hayFiltros ? 'Ningún negocio coincide con los filtros.' : 'Aún no hay negocios registrados.'}
                </td>
              </tr>
            )}
            {datos?.contenido.map((resumen) => {
              const { negocio: n, saldoPendiente } = resumen
              return (
              <tr key={n.id} className={n.estado === 'INACTIVO' ? 'fila--inactiva' : undefined}>
                <td className="fuerte">{n.local}</td>
                <td>
                  <Link to={`/negocios/${n.id}`} className="enlace-nombre">
                    {n.nombre}
                  </Link>
                </td>
                <td>{n.nombrePropietario}</td>
                <td>{n.documentoPropietario}</td>
                <td>{n.telefonoPropietario || '—'}</td>
                <td>
                  <span className={`insignia ${n.estado === 'ACTIVO' ? 'insignia--activo' : 'insignia--inactivo'}`}>
                    {n.estado === 'ACTIVO' ? 'Activo' : 'Dado de baja'}
                  </span>
                </td>
                <td className={`num ${saldoPendiente > 0 ? 'saldo--debe' : 'saldo--aldia'}`}>
                  {formatoPesos(saldoPendiente)}
                </td>
                <td className="acciones">
                  <Link to={`/negocios/${n.id}`} className="enlace-accion">
                    Estado de cuenta
                  </Link>
                  {n.estado === 'ACTIVO' && (
                    <>
                      <Link to={`/negocios/${n.id}/editar`} className="enlace-accion">
                        Editar
                      </Link>
                      <button className="enlace-accion enlace-accion--peligro" onClick={() => abrirBaja(resumen)}>
                        Dar de baja
                      </button>
                    </>
                  )}
                </td>
              </tr>
              )
            })}
          </tbody>
        </table>

        {datos && datos.totalElementos > 0 && (
          <div className="paginacion">
            <span className="paginacion__resumen">
              {desde}–{hasta} de {datos.totalElementos} negocios
              {cargando && ' · actualizando…'}
            </span>
            <div className="paginacion__controles">
              <label className="paginacion__tamano">
                Por página
                <select
                  className="campo__control"
                  value={filtros.tamano}
                  onChange={(e) => aplicar({ ...filtros, tamano: Number(e.target.value), pagina: 0 })}
                >
                  {TAMANOS.map((t) => (
                    <option key={t} value={t}>
                      {t}
                    </option>
                  ))}
                </select>
              </label>
              <button
                className="boton boton--secundario"
                disabled={datos.pagina === 0 || cargando}
                onClick={() => aplicar({ ...filtros, pagina: datos.pagina - 1 })}
              >
                Anterior
              </button>
              <span>
                Página {datos.pagina + 1} de {Math.max(datos.totalPaginas, 1)}
              </span>
              <button
                className="boton boton--secundario"
                disabled={datos.pagina + 1 >= datos.totalPaginas || cargando}
                onClick={() => aplicar({ ...filtros, pagina: datos.pagina + 1 })}
              >
                Siguiente
              </button>
            </div>
          </div>
        )}
      </div>

      {aDarDeBaja && (
        <Confirmacion
          titulo="Dar de baja negocio"
          textoConfirmar="Dar de baja"
          peligro
          procesando={procesandoBaja}
          onConfirmar={confirmarBaja}
          onCancelar={() => setADarDeBaja(null)}
          error={
            errorBaja && (
              <>
                {errorBaja.message}
                {errorBaja.detalles.map((d) => (
                  <div key={d}>{d}</div>
                ))}
              </>
            )
          }
        >
          <p>
            ¿Dar de baja <strong>{aDarDeBaja.negocio.nombre}</strong> (local {aDarDeBaja.negocio.local})?
          </p>
          <p className="texto-suave">
            El negocio no se borra: queda como <em>dado de baja</em>, conserva su historial y el local queda libre para
            otro negocio. Solo se permite si no tiene saldo pendiente.
          </p>
          {aDarDeBaja.saldoPendiente > 0 && (
            <div className="alerta alerta--aviso">
              Este negocio debe {formatoPesos(aDarDeBaja.saldoPendiente)}. El sistema rechazará la baja hasta que se pague.
            </div>
          )}
        </Confirmacion>
      )}
    </section>
  )
}
