/**
 * SIGEPAC - carga de datos de demostración.
 *
 * Registra negocios de la plaza, sus deudas mensuales (julio a diciembre de 2026) y pagos con distintos
 * comportamientos: al día, con el mes actual pendiente, con abonos parciales, morosos, un pago anulado y un
 * negocio dado de baja. Todo se hace a través de la API REST, así que el backend aplica sus reglas reales
 * (validaciones, aplicación de pagos a la deuda más antigua primero, baja solo sin saldo).
 *
 * Requisitos: AuthCore (8081) y Domain Service (8082) encendidos.
 * Uso, desde la carpeta domain-service-sigepac:
 *     node scripts/cargar-datos-demo.mjs
 *
 * Se puede ejecutar más de una vez: si un local ya tiene negocio, ese negocio se omite.
 * Variables opcionales: AUTHCORE_URL, DOMAIN_URL, SIGEPAC_USUARIO, SIGEPAC_CLAVE.
 */

const AUTHCORE = process.env.AUTHCORE_URL ?? 'http://localhost:8081'
const DOMAIN = process.env.DOMAIN_URL ?? 'http://localhost:8082'
const USUARIO = process.env.SIGEPAC_USUARIO ?? 'admin'
const CLAVE = process.env.SIGEPAC_CLAVE ?? 'admin123'

const ANIO = 2026
const MESES = [7, 8, 9, 10, 11, 12] // julio a diciembre

/*
 * Perfiles de pago (qué meses pagó cada negocio):
 *  aldia     paga todos los meses, incluido diciembre          -> saldo 0
 *  reciente  pagó hasta noviembre; diciembre pendiente          -> debe 1 mes
 *  parcial   pagó hasta octubre y abonó la mitad de noviembre   -> debe mes y medio
 *  moroso    pagó julio y agosto; nada desde septiembre         -> debe 4 meses
 *  critico   solo pagó julio                                    -> debe 5 meses
 *  nuevo     llegó en octubre y pagó octubre                    -> debe nov y dic
 */
const NEGOCIOS = [
  { local: 'L-101', nombre: 'Panadería y Pastelería El Trigal', doc: '1090456123', prop: 'María Fernanda Villamizar', tel: '3124567890', admin: 120000, alquiler: 450000, perfil: 'aldia' },
  { local: 'L-102', nombre: 'Frutas y Verduras Doña Rosa', doc: '60321458', prop: 'Rosa Elena Jaimes', tel: '3157894561', admin: 120000, alquiler: 380000, perfil: 'reciente' },
  { local: 'L-103', nombre: 'Carnes Finas La Res de Oro', doc: '1094876532', prop: 'Luis Alberto Rojas', tel: '3209874512', admin: 150000, alquiler: 650000, perfil: 'parcial' },
  { local: 'L-104', nombre: 'Papelería y Miscelánea Escolar', doc: '88245671', prop: 'Carlos Andrés Díaz', tel: '3016547893', admin: 120000, alquiler: 0, perfil: 'aldia' },
  { local: 'L-105', nombre: 'Café La Plaza', doc: '1090987654', prop: 'Marta Lucía Suárez', tel: '3112345678', admin: 120000, alquiler: 420000, perfil: 'moroso' },
  { local: 'L-106', nombre: 'Lácteos y Quesos del Valle', doc: '13456789', prop: 'Jorge Enrique Peña', tel: '3187654321', admin: 120000, alquiler: 380000, perfil: 'reciente' },
  { local: 'L-107', nombre: 'Artesanías Pamplona', doc: '1093765432', prop: 'Diana Carolina Castro', tel: '3145678901', admin: 90000, alquiler: 0, perfil: 'aldia' },
  { local: 'L-108', nombre: 'Tienda Naturista Vida Sana', doc: '37894561', prop: 'Gloria Patricia Mendoza', tel: '3176543210', admin: 120000, alquiler: 400000, perfil: 'critico' },
  { local: 'L-109', nombre: 'Comidas Rápidas Mi Sazón', doc: '1090234567', prop: 'Andrés Felipe Ortega', tel: '3023456789', admin: 150000, alquiler: 500000, perfil: 'parcial' },
  { local: 'L-110', nombre: 'Floristería Primavera', doc: '60456789', prop: 'Luz Marina Contreras', tel: '3134567890', admin: 90000, alquiler: 0, perfil: 'reciente' },
  { local: 'L-111', nombre: 'Granos y Abarrotes El Mercader', doc: '88123456', prop: 'Pedro Antonio Ruiz', tel: '3198765432', admin: 120000, alquiler: 450000, perfil: 'aldia' },
  { local: 'L-112', nombre: 'Pescadería El Puerto', doc: '1091345678', prop: 'Jhon Fredy Carrillo', tel: '3051234567', admin: 120000, alquiler: 420000, perfil: 'moroso' },
  { local: 'L-113', nombre: 'Jugos Naturales La Fresa', doc: '1090567890', prop: 'Paola Andrea Gélvez', tel: '3167890123', admin: 90000, alquiler: 300000, perfil: 'nuevo' },
  { local: 'L-114', nombre: 'Zapatería y Remontadora Don Pedro', doc: '13567890', prop: 'José Pedro Sandoval', tel: '3108901234', admin: 90000, alquiler: 0, perfil: 'aldia' },
  { local: 'L-115', nombre: 'Restaurante Típico El Fogón', doc: '1094123987', prop: 'Sandra Milena Parada', tel: '3209012345', admin: 150000, alquiler: 600000, perfil: 'reciente' },
  { local: 'L-116', nombre: 'Droguería Salud Total', doc: '1090678901', prop: 'Ricardo Alonso Peñaranda', tel: '3115678902', admin: 120000, alquiler: 450000, perfil: 'aldia' },
]

/** Negocio que se registra, paga todo y luego se da de baja (para mostrar el historial de inactivos). */
const NEGOCIO_DE_BAJA = { local: 'L-117', nombre: 'Celulares y Accesorios TecnoCel', doc: '1093456712', prop: 'Kevin Santiago Ramírez', tel: '3128765409', admin: 120000, alquiler: 350000, meses: [7, 8, 9] }

/** Un negocio moroso al que se le registró un pago que luego se anuló (cheque devuelto). */
const LOCAL_CON_PAGO_ANULADO = 'L-105'

// ---------------------------------------------------------------------------------------------

let token = ''

async function llamar(metodo, url, cuerpo) {
  const respuesta = await fetch(url, {
    method: metodo,
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
  })
  const texto = await respuesta.text()
  const datos = texto ? JSON.parse(texto) : null
  if (!respuesta.ok) {
    const mensaje = datos?.mensaje ?? datos?.error ?? texto
    const error = new Error(`${metodo} ${url} -> ${respuesta.status}: ${mensaje}`)
    error.status = respuesta.status
    throw error
  }
  return datos
}

const dia = (mes, d) => `${ANIO}-${String(mes).padStart(2, '0')}-${String(d).padStart(2, '0')}`
const pesos = (v) => '$ ' + Math.round(v).toLocaleString('es-CO')

/** Día de pago "natural" para cada negocio y mes (entre el 3 y el 12), sin pasar de hoy. */
function fechaPago(indice, mes) {
  const d = 3 + ((indice * 3 + mes) % 10)
  const hoy = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Bogota' }).format(new Date()) // el backend usa hora de Colombia
  const fecha = dia(mes, d)
  return fecha > hoy ? hoy : fecha
}

async function registrarNegocio(n) {
  const existente = await llamar('GET', `${DOMAIN}/api/negocios?local=${encodeURIComponent(n.local)}&incluirInactivos=true&tamano=1`)
  if (existente.totalElementos > 0) return null
  return llamar('POST', `${DOMAIN}/api/negocios`, {
    nombre: n.nombre,
    local: n.local,
    documentoPropietario: n.doc,
    nombrePropietario: n.prop,
    telefonoPropietario: n.tel,
  })
}

async function registrarDeudas(id, n, meses) {
  for (const mes of meses) {
    await llamar('POST', `${DOMAIN}/api/negocios/${id}/deudas`, { concepto: 'ADMINISTRACION', anio: ANIO, mes, valor: n.admin })
    if (n.alquiler > 0) {
      await llamar('POST', `${DOMAIN}/api/negocios/${id}/deudas`, { concepto: 'ALQUILER', anio: ANIO, mes, valor: n.alquiler })
    }
  }
}

function plan(perfil) {
  // [mes, fracción del total mensual que paga ese mes]
  switch (perfil) {
    case 'aldia': return [[7, 1], [8, 1], [9, 1], [10, 1], [11, 1], [12, 1]]
    case 'reciente': return [[7, 1], [8, 1], [9, 1], [10, 1], [11, 1]]
    case 'parcial': return [[7, 1], [8, 1], [9, 1], [10, 1], [11, 0.5]]
    case 'moroso': return [[7, 1], [8, 1]]
    case 'critico': return [[7, 1]]
    case 'nuevo': return [[10, 1]]
    default: return []
  }
}

async function main() {
  console.log('\n=== SIGEPAC: carga de datos de demostración ===\n')

  try {
    token = (await llamar('POST', `${AUTHCORE}/api/auth/login`, { username: USUARIO, password: CLAVE })).token
  } catch (e) {
    console.error(`No se pudo iniciar sesión en AuthCore (${AUTHCORE}). ¿Está encendido?\n  ${e.message}`)
    process.exit(1)
  }
  console.log(`Sesión iniciada como ${USUARIO}.\n`)

  let creados = 0
  let omitidos = 0

  for (const [i, n] of NEGOCIOS.entries()) {
    const negocio = await registrarNegocio(n)
    if (!negocio) {
      console.log(`  -  ${n.local}  ${n.nombre}: el local ya tiene negocio, se omite`)
      omitidos++
      continue
    }
    const meses = n.perfil === 'nuevo' ? [10, 11, 12] : MESES
    await registrarDeudas(negocio.id, n, meses)

    const mensual = n.admin + n.alquiler
    for (const [mes, fraccion] of plan(n.perfil)) {
      await llamar('POST', `${DOMAIN}/api/negocios/${negocio.id}/pagos`, { fecha: fechaPago(i, mes), monto: mensual * fraccion })
    }

    if (n.local === LOCAL_CON_PAGO_ANULADO) {
      const comprobante = await llamar('POST', `${DOMAIN}/api/negocios/${negocio.id}/pagos`, { fecha: dia(9, 14), monto: mensual })
      await llamar('POST', `${DOMAIN}/api/pagos/${comprobante.pago.id}/anulacion`)
    }

    const cuenta = await llamar('GET', `${DOMAIN}/api/negocios/${negocio.id}/estado-cuenta`)
    const estado = cuenta.saldo > 0 ? `debe ${pesos(cuenta.saldo)}` : 'al día'
    console.log(`  +  ${n.local}  ${n.nombre.padEnd(36)} ${estado}`)
    creados++
  }

  // Negocio dado de baja: se registra, paga todo y se da de baja (queda como historial).
  const b = NEGOCIO_DE_BAJA
  const deBaja = await registrarNegocio(b)
  if (deBaja) {
    await registrarDeudas(deBaja.id, b, b.meses)
    for (const mes of b.meses) {
      await llamar('POST', `${DOMAIN}/api/negocios/${deBaja.id}/pagos`, { fecha: fechaPago(17, mes), monto: b.admin + b.alquiler })
    }
    await llamar('DELETE', `${DOMAIN}/api/negocios/${deBaja.id}`)
    console.log(`  +  ${b.local}  ${b.nombre.padEnd(36)} dado de baja (pagó todo y cerró en septiembre)`)
    creados++
  } else {
    omitidos++
  }

  console.log(`\nListo: ${creados} negocios creados, ${omitidos} omitidos porque ya existían.`)
  console.log('Abra http://localhost:5173 y vaya a "Negocios".\n')
}

main().catch((e) => {
  console.error('\nError durante la carga:', e.message)
  process.exit(1)
})
