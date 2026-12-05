import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import { authApi } from '../api/authApi'
import { almacenToken, registrarAlNoAutorizado } from '../api/http'
import { estaVencido, leerToken } from './jwt'
import type { Usuario } from './jwt'

interface EstadoAuth {
  usuario: Usuario | null
  iniciarSesion: (username: string, password: string) => Promise<void>
  cerrarSesion: () => void
}

const AuthContext = createContext<EstadoAuth | null>(null)

/** Recupera la sesión guardada solo si el token sigue vigente. */
function sesionInicial(): Usuario | null {
  const token = almacenToken.leer()
  if (!token) return null
  const usuario = leerToken(token)
  if (!usuario || estaVencido(usuario)) {
    almacenToken.borrar()
    return null
  }
  return usuario
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(sesionInicial)

  const cerrarSesion = useCallback(() => {
    almacenToken.borrar()
    setUsuario(null)
  }, [])

  const iniciarSesion = useCallback(async (username: string, password: string) => {
    const { token } = await authApi.login({ username, password })
    const datos = leerToken(token)
    if (!datos) throw new Error('El servidor devolvió un token que no se pudo leer.')
    almacenToken.guardar(token)
    setUsuario(datos)
  }, [])

  // Si un servicio responde 401, la sesión se cierra en toda la app.
  useEffect(() => registrarAlNoAutorizado(cerrarSesion), [cerrarSesion])

  // Cierre automático cuando el token vence (AuthCore lo emite por 1 hora).
  useEffect(() => {
    if (!usuario) return
    const restante = usuario.expiraEn - Date.now()
    const temporizador = window.setTimeout(cerrarSesion, Math.max(restante, 0))
    return () => window.clearTimeout(temporizador)
  }, [usuario, cerrarSesion])

  const valor = useMemo(() => ({ usuario, iniciarSesion, cerrarSesion }), [usuario, iniciarSesion, cerrarSesion])
  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>
}

export function useAuth(): EstadoAuth {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth debe usarse dentro de <AuthProvider>')
  return ctx
}
