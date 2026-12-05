import { useAuth } from '../auth/AuthContext'

export function InicioPage() {
  const { usuario } = useAuth()
  const vence = usuario ? new Date(usuario.expiraEn).toLocaleTimeString('es-CO', { timeStyle: 'short' }) : ''

  return (
    <section>
      <h1 className="pagina__titulo">Bienvenido, {usuario?.username}</h1>
      <p className="pagina__subtitulo">Su sesión está activa hasta las {vence}</p>

      <div className="tarjeta">
        <h2 className="tarjeta__titulo">Módulos del sistema</h2>
        <ul className="lista-simple">
          <li>Negocios: listado, búsqueda, registro, edición y baja</li>
          <li>Deudas: administración y alquiler por período</li>
          <li>Pagos: registro, comprobante y anulación</li>
          <li>Estado de cuenta por negocio</li>
        </ul>
      </div>
    </section>
  )
}
