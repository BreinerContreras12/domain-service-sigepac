import { useState } from 'react'
import type { FormEvent } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { ApiError } from '../api/http'

export function LoginPage() {
  const { usuario, iniciarSesion } = useAuth()
  const navegar = useNavigate()
  const ubicacion = useLocation()
  const destino = (ubicacion.state as { desde?: string } | null)?.desde ?? '/'

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [enviando, setEnviando] = useState(false)

  if (usuario) return <Navigate to={destino} replace />

  async function enviar(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      await iniciarSesion(username.trim(), password)
      navegar(destino, { replace: true })
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) setError('Usuario o contraseña incorrectos.')
      else setError(err instanceof Error ? err.message : 'No se pudo iniciar sesión.')
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="login">
      <form className="login__tarjeta" onSubmit={enviar} noValidate>
        <div className="marca login__marca">
          <span className="marca__sigla">SIGEPAC</span>
          <span className="marca__texto">Administración de la plaza cívica</span>
        </div>

        <h1 className="login__titulo">Iniciar sesión</h1>

        {error && (
          <div className="alerta alerta--error" role="alert">
            {error}
          </div>
        )}

        <label className="campo">
          <span className="campo__etiqueta">Usuario</span>
          <input
            className="campo__control"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
            autoFocus
            required
          />
        </label>

        <label className="campo">
          <span className="campo__etiqueta">Contraseña</span>
          <input
            className="campo__control"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
            required
          />
        </label>

        <button className="boton boton--primario boton--bloque" disabled={enviando || !username || !password}>
          {enviando ? 'Ingresando…' : 'Ingresar'}
        </button>
      </form>
    </div>
  )
}
