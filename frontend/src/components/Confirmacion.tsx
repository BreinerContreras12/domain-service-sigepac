import { useEffect } from 'react'
import type { ReactNode } from 'react'

interface Props {
  titulo: string
  children: ReactNode
  textoConfirmar: string
  peligro?: boolean
  procesando?: boolean
  error?: ReactNode
  onConfirmar: () => void
  onCancelar: () => void
}

/** Ventana de confirmación para acciones delicadas (dar de baja, anular un pago…). */
export function Confirmacion({ titulo, children, textoConfirmar, peligro, procesando, error, onConfirmar, onCancelar }: Props) {
  useEffect(() => {
    const alTeclear = (e: KeyboardEvent) => e.key === 'Escape' && !procesando && onCancelar()
    window.addEventListener('keydown', alTeclear)
    return () => window.removeEventListener('keydown', alTeclear)
  }, [procesando, onCancelar])

  return (
    <div className="modal__fondo" onClick={() => !procesando && onCancelar()}>
      <div className="modal" role="dialog" aria-modal="true" aria-labelledby="modal-titulo" onClick={(e) => e.stopPropagation()}>
        <h2 id="modal-titulo" className="modal__titulo">
          {titulo}
        </h2>
        <div className="modal__cuerpo">{children}</div>
        {error && (
          <div className="alerta alerta--error" role="alert">
            {error}
          </div>
        )}
        <div className="modal__acciones">
          <button className="boton boton--secundario" onClick={onCancelar} disabled={procesando}>
            Cancelar
          </button>
          <button
            className={`boton ${peligro ? 'boton--peligro' : 'boton--primario'}`}
            onClick={onConfirmar}
            disabled={procesando}
            autoFocus
          >
            {procesando ? 'Procesando…' : textoConfirmar}
          </button>
        </div>
      </div>
    </div>
  )
}
