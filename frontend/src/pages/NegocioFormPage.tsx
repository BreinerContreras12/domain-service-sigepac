import { useEffect, useState } from 'react'
import type { FormEvent, ReactNode } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ApiError } from '../api/http'
import { negocioApi } from '../api/negocioApi'
import type { NegocioRequest, NegocioResponse } from '../api/negocioApi'
import { normalizarNegocio, validarNegocio } from '../utils/validacionNegocio'
import type { ErroresNegocio } from '../utils/validacionNegocio'

const VACIO: NegocioRequest = {
  nombre: '',
  local: '',
  documentoPropietario: '',
  nombrePropietario: '',
  telefonoPropietario: '',
}

/**
 * HU-8: registrar (ruta /negocios/nuevo) y editar (ruta /negocios/:id/editar) un negocio.
 * El mismo formulario sirve para ambos casos; solo cambia el endpoint (POST o PUT).
 */
export function NegocioFormPage() {
  const { id } = useParams()
  const esEdicion = id !== undefined
  const negocioId = Number(id)
  const navegar = useNavigate()

  const [datos, setDatos] = useState<NegocioRequest>(VACIO)
  const [original, setOriginal] = useState<NegocioResponse | null>(null)
  const [errores, setErrores] = useState<ErroresNegocio>({})
  const [errorServidor, setErrorServidor] = useState<ApiError | null>(null)
  const [cargando, setCargando] = useState(esEdicion)
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    if (!esEdicion) return
    negocioApi
      .obtener(negocioId)
      .then((n) => {
        setOriginal(n)
        setDatos({
          nombre: n.nombre,
          local: n.local,
          documentoPropietario: n.documentoPropietario,
          nombrePropietario: n.nombrePropietario,
          telefonoPropietario: n.telefonoPropietario ?? '',
        })
      })
      .catch((e) => setErrorServidor(e instanceof ApiError ? e : new ApiError(0, String(e))))
      .finally(() => setCargando(false))
  }, [esEdicion, negocioId])

  function cambiar(campo: keyof NegocioRequest, valor: string) {
    setDatos({ ...datos, [campo]: valor })
    if (errores[campo]) setErrores({ ...errores, [campo]: undefined })
  }

  async function guardar(e: FormEvent) {
    e.preventDefault()
    setErrorServidor(null)
    const encontrados = validarNegocio(datos)
    setErrores(encontrados)
    if (Object.keys(encontrados).length > 0) return

    setGuardando(true)
    try {
      const cuerpo = normalizarNegocio(datos)
      const n = esEdicion ? await negocioApi.editar(negocioId, cuerpo) : await negocioApi.crear(cuerpo)
      const mensaje = esEdicion
        ? `Se actualizaron los datos de «${n.nombre}» (local ${n.local}).`
        : `Se registró «${n.nombre}» en el local ${n.local}.`
      navegar('/negocios', { state: { mensaje } })
    } catch (err) {
      setErrorServidor(err instanceof ApiError ? err : new ApiError(0, String(err)))
    } finally {
      setGuardando(false)
    }
  }

  const inactivo = original?.estado === 'INACTIVO'
  const noExiste = esEdicion && !original && errorServidor?.status === 404

  return (
    <section className="formulario-pagina">
      <Link to="/negocios" className="volver">
        ← Volver a negocios
      </Link>
      <h1 className="pagina__titulo">{esEdicion ? 'Editar negocio' : 'Registrar negocio'}</h1>
      <p className="pagina__subtitulo">
        {esEdicion
          ? 'Modifique los datos del negocio o de su propietario.'
          : 'Un local solo puede tener un negocio activo a la vez.'}
      </p>

      {errorServidor && (
        <div className="alerta alerta--error" role="alert">
          {errorServidor.message}
          {errorServidor.detalles.length > 0 && (
            <ul className="alerta__detalles">
              {errorServidor.detalles.map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>
          )}
        </div>
      )}
      {inactivo && (
        <div className="alerta alerta--aviso">
          Este negocio fue dado de baja. Sus datos se conservan como historial y no se pueden editar.
        </div>
      )}

      {cargando ? (
        <div className="tarjeta">Cargando…</div>
      ) : noExiste ? null : (
        <form className="tarjeta" onSubmit={guardar} noValidate>
          <fieldset className="grupo" disabled={inactivo || guardando}>
            <legend className="grupo__titulo">Negocio</legend>
            <div className="rejilla rejilla--2-1">
              <Campo etiqueta="Nombre del negocio" error={errores.nombre} obligatorio>
                <input
                  className="campo__control"
                  value={datos.nombre}
                  maxLength={120}
                  onChange={(e) => cambiar('nombre', e.target.value)}
                  autoFocus
                />
              </Campo>
              <Campo etiqueta="Código del local" error={errores.local} obligatorio ayuda="Ej. L-101">
                <input
                  className="campo__control mayusculas"
                  value={datos.local}
                  maxLength={15}
                  onChange={(e) => cambiar('local', e.target.value)}
                />
              </Campo>
            </div>
          </fieldset>

          <fieldset className="grupo" disabled={inactivo || guardando}>
            <legend className="grupo__titulo">Propietario</legend>
            <div className="rejilla rejilla--3">
              <Campo etiqueta="Documento" error={errores.documentoPropietario} obligatorio ayuda="Sin puntos ni espacios">
                <input
                  className="campo__control mayusculas"
                  value={datos.documentoPropietario}
                  maxLength={20}
                  onChange={(e) => cambiar('documentoPropietario', e.target.value)}
                />
              </Campo>
              <Campo etiqueta="Nombre completo" error={errores.nombrePropietario} obligatorio>
                <input
                  className="campo__control"
                  value={datos.nombrePropietario}
                  maxLength={120}
                  onChange={(e) => cambiar('nombrePropietario', e.target.value)}
                />
              </Campo>
              <Campo etiqueta="Teléfono" error={errores.telefonoPropietario} ayuda="Opcional">
                <input
                  className="campo__control"
                  type="tel"
                  value={datos.telefonoPropietario ?? ''}
                  maxLength={20}
                  onChange={(e) => cambiar('telefonoPropietario', e.target.value)}
                />
              </Campo>
            </div>
          </fieldset>

          <div className="formulario__acciones">
            <Link to="/negocios" className="boton boton--secundario">
              Cancelar
            </Link>
            <button className="boton boton--primario" disabled={guardando || inactivo}>
              {guardando ? 'Guardando…' : esEdicion ? 'Guardar cambios' : 'Registrar negocio'}
            </button>
          </div>
        </form>
      )}
    </section>
  )
}

function Campo(props: { etiqueta: string; error?: string; ayuda?: string; obligatorio?: boolean; children: ReactNode }) {
  return (
    <label className={`campo ${props.error ? 'campo--error' : ''}`}>
      <span className="campo__etiqueta">
        {props.etiqueta}
        {props.obligatorio && <span className="obligatorio"> *</span>}
      </span>
      {props.children}
      {props.error ? (
        <span className="campo__error">{props.error}</span>
      ) : (
        props.ayuda && <span className="campo__ayuda">{props.ayuda}</span>
      )}
    </label>
  )
}
