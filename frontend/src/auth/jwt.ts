/**
 * Lee (sin verificar) los datos del JWT que emite AuthCore: sub, uid, roles, exp.
 * La verificación real de la firma la hace el Domain Service en cada petición;
 * aquí solo se usa para mostrar el usuario y saber cuándo vence la sesión.
 */
export interface Usuario {
  username: string
  uid: number | null
  roles: string[]
  expiraEn: number // milisegundos desde 1970
}

export function leerToken(token: string): Usuario | null {
  try {
    const partes = token.split('.')
    if (partes.length !== 3) return null
    const base64 = partes[1].replace(/-/g, '+').replace(/_/g, '/')
    const json = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + c.charCodeAt(0).toString(16).padStart(2, '0'))
        .join(''),
    )
    const datos = JSON.parse(json) as { sub?: string; uid?: number; roles?: string[]; exp?: number }
    if (!datos.sub || !datos.exp) return null
    return {
      username: datos.sub,
      uid: typeof datos.uid === 'number' ? datos.uid : null,
      roles: Array.isArray(datos.roles) ? datos.roles : [],
      expiraEn: datos.exp * 1000,
    }
  } catch {
    return null
  }
}

export function estaVencido(usuario: Usuario): boolean {
  return Date.now() >= usuario.expiraEn
}
