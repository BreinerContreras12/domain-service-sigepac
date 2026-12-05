import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

/** Estructura común de las páginas internas: barra superior, menú lateral y contenido. */
export function Layout() {
  const { usuario, cerrarSesion } = useAuth()
  const esAdmin = usuario?.roles.includes('ADMIN') ?? false

  return (
    <div className="app">
      <header className="barra">
        <div className="marca">
          <span className="marca__sigla">SIGEPAC</span>
          <span className="marca__texto">Administración de la plaza cívica</span>
        </div>
        <div className="barra__usuario">
          <span>
            {usuario?.username}
            <span className="etiqueta">{esAdmin ? 'Administrador' : 'Usuario'}</span>
          </span>
          <button className="boton boton--secundario" onClick={cerrarSesion}>
            Cerrar sesión
          </button>
        </div>
      </header>

      <div className="app__cuerpo">
        <nav className="menu">
          <NavLink to="/" end className="menu__enlace">
            Inicio
          </NavLink>
          <NavLink to="/negocios" className="menu__enlace">
            Negocios
          </NavLink>
        </nav>

        <main className="contenido">
          {!esAdmin && (
            <div className="alerta alerta--aviso">
              Su usuario no tiene el rol ADMIN. El servicio de administración podría rechazar sus operaciones.
            </div>
          )}
          <Outlet />
        </main>
      </div>
    </div>
  )
}
