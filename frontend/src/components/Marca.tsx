/** Logo y nombre del sistema. Se usa en la barra superior, el login y el comprobante de pago. */
export function Marca({ tamano = 'normal' }: { tamano?: 'normal' | 'grande' }) {
  return (
    <div className={`marca ${tamano === 'grande' ? 'marca--grande' : ''}`}>
      <img src="/logo-sigepac.png" alt="Logo de SIGEPAC" className="marca__logo" />
      <div className="marca__textos">
        <span className="marca__sigla">SIGEPAC</span>
        <span className="marca__texto">Administración de la plaza cívica</span>
      </div>
    </div>
  )
}
