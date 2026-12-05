import { useEffect } from 'react'
import type { ReactNode } from 'react'

interface Props {
  titulo: string
  children: ReactNode
  pie?: ReactNode
  ancho?: 'normal' | 'amplio'
  bloqueado?: boolean // mientras se guarda no se puede cerrar
  onCerrar: () => void
}

/** Ventana modal genérica: fondo oscuro, cierre con Escape o clic fuera. */
export function Modal({ titulo, children, pie, ancho = 'normal', bloqueado, onCerrar }: Props) {
  useEffect(() => {
    const alTeclear = (e: KeyboardEvent) => e.key === 'Escape' && !bloqueado && onCerrar()
    window.addEventListener('keydown', alTeclear)
    return () => window.removeEventListener('keydown', alTeclear)
  }, [bloqueado, onCerrar])

  return (
    <div className="modal__fondo" onClick={() => !bloqueado && onCerrar()}>
      <div
        className={`modal ${ancho === 'amplio' ? 'modal--amplio' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-titulo"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 id="modal-titulo" className="modal__titulo">
          {titulo}
        </h2>
        <div className="modal__cuerpo">{children}</div>
        {pie && <div className="modal__acciones">{pie}</div>}
      </div>
    </div>
  )
}

/** Muestra el mensaje de un error del backend y sus detalles (si los trae). */
export function ErrorApi({ error }: { error: { message: string; detalles?: string[] } | null }) {
  if (!error) return null
  return (
    <div className="alerta alerta--error" role="alert">
      {error.message}
      {error.detalles && error.detalles.length > 0 && (
        <ul className="alerta__detalles">
          {error.detalles.map((d) => (
            <li key={d}>{d}</li>
          ))}
        </ul>
      )}
    </div>
  )
}
