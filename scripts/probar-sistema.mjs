/**
 * SIGEPAC - pruebas automáticas de punta a punta contra los servicios reales.
 *
 * Verifica autenticación, negocios (HU-8, 11, 12), deudas (HU-9), pagos y estado de cuenta (HU-10)
 * y, al final, que los saldos cuadren en TODOS los negocios guardados (incluidos los de demostración).
 *
 * Crea un negocio de prueba propio (local PRB-xxxx) y al terminar lo deja pagado y dado de baja, así que no
 * aparece en el listado normal (solo marcando "Incluir negocios dados de baja"). No modifica los demás.
 *
 * Requisitos: AuthCore (8081) y Domain Service (8082) encendidos.
 * Uso, desde la carpeta domain-service-sigepac:
 *     node scripts/probar-sistema.mjs
 */

const AUTHCORE = process.env.AUTHCORE_URL ?? 'http://localhost:8081'
const DOMAIN = process.env.DOMAIN_URL ?? 'http://localhost:8082'
const USUARIO = process.env.SIGEPAC_USUARIO ?? 'admin'
const CLAVE = process.env.SIGEPAC_CLAVE ?? 'admin123'

// ---------------------------------------------------------------- utilidades

let token = ''
const resultados = []
const errores500 = []

async function http(metodo, url, cuerpo, { conToken = true, tokenFijo } = {}) {
  const encabezados = { Accept: 'application/json' }
  if (cuerpo !== undefined) encabezados['Content-Type'] = 'application/json'
  const t = tokenFijo ?? (conToken ? token : '')
  if (t) encabezados.Authorization = `Bearer ${t}`
  const r = await fetch(url, { method: metodo, headers: encabezados, body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo) })
  const texto = await r.text()
  let datos = null
  try {
    datos = texto ? JSON.parse(texto) : null
  } catch {
    datos = texto
  }
  if (r.status >= 500) errores500.push(`${metodo} ${url} -> ${r.status} ${texto.slice(0, 200)}`)
  return { status: r.status, datos }
}

const api = (m, ruta, cuerpo, op) => http(m, `${DOMAIN}${ruta}`, cuerpo, op)

class Fallo extends Error {}
function esperar(condicion, mensaje) {
  if (!condicion) throw new Fallo(mensaje)
}
function esperarStatus(r, ...validos) {
  const msg = r.datos && typeof r.datos === 'object' ? r.datos.mensaje ?? r.datos.error ?? '' : String(r.datos ?? '')
  esperar(validos.includes(r.status), `se esperaba HTTP ${validos.join(' o ')} y llegó ${r.status}${msg ? ` ("${msg}")` : ''}`)
}
const igual = (a, b) => Math.abs(Number(a) - Number(b)) < 0.005
const pesos = (v) => '$ ' + Number(v).toLocaleString('es-CO')

async function prueba(grupo, nombre, fn) {
  try {
    const detalle = await fn()
    resultados.push({ grupo, nombre, ok: true, detalle })
  } catch (e) {
    resultados.push({ grupo, nombre, ok: false, detalle: e instanceof Fallo ? e.message : `excepción: ${e.message}` })
  }
}

function hoyBogota(desplazamientoDias = 0) {
  const d = new Date(Date.now() + desplazamientoDias * 86400000)
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Bogota' }).format(d)
}

// ---------------------------------------------------------------- pruebas

async function main() {
  console.log('\n=== SIGEPAC: pruebas automáticas ===')
  console.log(`AuthCore: ${AUTHCORE}   Domain Service: ${DOMAIN}\n`)

  const sufijo = Date.now().toString(36).toUpperCase().slice(-5)
  const LOCAL = `PRB-${sufijo}`
  const DOC = `9${Date.now().toString().slice(-9)}`
  let negocio = null
  const deudas = {}
  let pagoParcial = null
  let saldoAntesDeAnular = 0

  // ---------------- Autenticación
  await prueba('Autenticación', 'Login con credenciales correctas devuelve un token', async () => {
    const r = await http('POST', `${AUTHCORE}/api/auth/login`, { username: USUARIO, password: CLAVE }, { conToken: false })
    esperarStatus(r, 200)
    esperar(typeof r.datos?.token === 'string' && r.datos.token.split('.').length === 3, 'la respuesta no trae un JWT')
    token = r.datos.token
    return 'token JWT recibido'
  })
  if (!token) return terminar('No se pudo iniciar sesión: sin token no se puede probar lo demás.')

  await prueba('Autenticación', 'Login con contraseña incorrecta es rechazado (401)', async () => {
    const r = await http('POST', `${AUTHCORE}/api/auth/login`, { username: USUARIO, password: 'clave-equivocada' }, { conToken: false })
    esperarStatus(r, 401)
  })
  await prueba('Autenticación', 'Domain Service sin token responde 401', async () => {
    esperarStatus(await api('GET', '/api/negocios', undefined, { conToken: false }), 401)
  })
  await prueba('Autenticación', 'Domain Service con token falsificado responde 401', async () => {
    const [h, p] = token.split('.')
    esperarStatus(await api('GET', '/api/negocios', undefined, { tokenFijo: `${h}.${p}.firmaFalsa` }), 401)
  })
  await prueba('Autenticación', 'El token de AuthCore es aceptado por el Domain Service (misma clave JWT)', async () => {
    esperarStatus(await api('GET', '/api/negocios?tamano=1'), 200)
  })

  // ---------------- Negocios (HU-8)
  await prueba('Negocios', 'Registrar negocio válido (local en minúsculas se normaliza)', async () => {
    const r = await api('POST', '/api/negocios', {
      nombre: 'Negocio de Prueba Automática',
      local: LOCAL.toLowerCase(),
      documentoPropietario: DOC,
      nombrePropietario: 'Propietario de Prueba',
      telefonoPropietario: '3001112233',
    })
    esperarStatus(r, 201)
    esperar(r.datos.local === LOCAL, `el local debía quedar como ${LOCAL} y quedó ${r.datos.local}`)
    esperar(r.datos.estado === 'ACTIVO', `estado ${r.datos.estado}`)
    negocio = r.datos
    return `id ${negocio.id}, local ${LOCAL}`
  })
  if (!negocio) return terminar('No se pudo registrar el negocio de prueba: se detienen las pruebas que dependen de él.')

  await prueba('Negocios', 'Registrar otro negocio en el mismo local es rechazado (409)', async () => {
    const r = await api('POST', '/api/negocios', { nombre: 'Otro', local: LOCAL, documentoPropietario: '123456789', nombrePropietario: 'Otra Persona', telefonoPropietario: null })
    esperarStatus(r, 409)
  })
  await prueba('Negocios', 'Código de local inválido es rechazado (400)', async () => {
    esperarStatus(await api('POST', '/api/negocios', { nombre: 'X', local: 'L 1', documentoPropietario: '123456789', nombrePropietario: 'X', telefonoPropietario: null }), 400)
  })
  await prueba('Negocios', 'Documento inválido es rechazado (400)', async () => {
    esperarStatus(await api('POST', '/api/negocios', { nombre: 'X', local: `${LOCAL}X`.slice(0, 15), documentoPropietario: '12', nombrePropietario: 'X', telefonoPropietario: null }), 400)
  })
  await prueba('Negocios', 'Nombre vacío es rechazado (400)', async () => {
    esperarStatus(await api('POST', '/api/negocios', { nombre: '  ', local: `${LOCAL}Y`.slice(0, 15), documentoPropietario: '123456789', nombrePropietario: 'X', telefonoPropietario: null }), 400)
  })
  await prueba('Negocios', 'Consultar negocio por id', async () => {
    const r = await api('GET', `/api/negocios/${negocio.id}`)
    esperarStatus(r, 200)
    esperar(r.datos.nombre === negocio.nombre && r.datos.documentoPropietario === DOC, 'los datos no coinciden con lo registrado')
  })
  await prueba('Negocios', 'Consultar negocio inexistente responde 404', async () => {
    esperarStatus(await api('GET', '/api/negocios/99999999'), 404)
  })
  await prueba('Negocios', 'Editar datos del negocio', async () => {
    const r = await api('PUT', `/api/negocios/${negocio.id}`, { nombre: 'Negocio de Prueba Editado', local: LOCAL, documentoPropietario: DOC, nombrePropietario: 'Propietario Editado', telefonoPropietario: '3009998877' })
    esperarStatus(r, 200)
    esperar(r.datos.nombre === 'Negocio de Prueba Editado' && r.datos.telefonoPropietario === '3009998877', 'los cambios no se guardaron')
    negocio = r.datos
  })

  // ---------------- Listado y búsqueda (HU-11, HU-12)
  await prueba('Búsqueda', 'Buscar por parte del nombre (sin distinguir mayúsculas)', async () => {
    const r = await api('GET', '/api/negocios?nombre=prueba%20EDITADO')
    esperarStatus(r, 200)
    esperar(r.datos.contenido.some((x) => x.negocio.id === negocio.id), 'el negocio no aparece en la búsqueda por nombre')
  })
  await prueba('Búsqueda', 'Buscar por local exacto', async () => {
    const r = await api('GET', `/api/negocios?local=${LOCAL}`)
    esperarStatus(r, 200)
    esperar(r.datos.totalElementos === 1 && r.datos.contenido[0].negocio.id === negocio.id, `se esperaba 1 resultado y llegaron ${r.datos.totalElementos}`)
  })
  await prueba('Búsqueda', 'Buscar por documento exacto', async () => {
    const r = await api('GET', `/api/negocios?documento=${DOC}`)
    esperarStatus(r, 200)
    esperar(r.datos.contenido.some((x) => x.negocio.id === negocio.id), 'no aparece por documento')
  })
  await prueba('Búsqueda', 'Paginación respeta el tamaño y el total de páginas', async () => {
    const r = await api('GET', '/api/negocios?tamano=5&pagina=0')
    esperarStatus(r, 200)
    const d = r.datos
    esperar(d.contenido.length <= 5, `llegaron ${d.contenido.length} con tamano=5`)
    esperar(d.totalPaginas === Math.ceil(d.totalElementos / 5), `totalPaginas ${d.totalPaginas} no cuadra con ${d.totalElementos} elementos`)
    return `${d.totalElementos} negocios activos, ${d.totalPaginas} páginas de 5`
  })
  await prueba('Búsqueda', 'Filtro vacío es rechazado (400)', async () => {
    esperarStatus(await api('GET', '/api/negocios?nombre='), 400)
  })

  // ---------------- Deudas (HU-9)
  const crearDeuda = async (clave, concepto, mes, valor) => {
    const r = await api('POST', `/api/negocios/${negocio.id}/deudas`, { concepto, anio: 2026, mes, valor })
    esperarStatus(r, 201)
    esperar(igual(r.datos.saldo, valor) && r.datos.estado === 'PENDIENTE', `saldo ${r.datos.saldo} / estado ${r.datos.estado}`)
    deudas[clave] = r.datos
  }
  await prueba('Deudas', 'Registrar deuda de administración (octubre)', () => crearDeuda('admOct', 'ADMINISTRACION', 10, 100000))
  await prueba('Deudas', 'Registrar deuda de alquiler (octubre)', () => crearDeuda('alqOct', 'ALQUILER', 10, 300000))
  await prueba('Deudas', 'Registrar deuda de administración (noviembre)', () => crearDeuda('admNov', 'ADMINISTRACION', 11, 100000))
  await prueba('Deudas', 'Deuda repetida (mismo concepto y período) es rechazada (409)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/deudas`, { concepto: 'ADMINISTRACION', anio: 2026, mes: 10, valor: 50000 }), 409)
  })
  await prueba('Deudas', 'Deuda con valor cero es rechazada (400)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/deudas`, { concepto: 'ALQUILER', anio: 2026, mes: 12, valor: 0 }), 400)
  })
  await prueba('Deudas', 'Deuda con mes 13 es rechazada (400)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/deudas`, { concepto: 'ALQUILER', anio: 2026, mes: 13, valor: 1000 }), 400)
  })
  await prueba('Deudas', 'Deuda a un negocio inexistente responde 404', async () => {
    esperarStatus(await api('POST', '/api/negocios/99999999/deudas', { concepto: 'ALQUILER', anio: 2026, mes: 12, valor: 1000 }), 404)
  })
  await prueba('Estado de cuenta', 'Totales iniciales: cobrado 500.000, pagado 0, saldo 500.000', async () => {
    const r = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    esperarStatus(r, 200)
    esperar(igual(r.datos.totalDeudas, 500000) && igual(r.datos.totalPagado, 0) && igual(r.datos.saldo, 500000),
      `llegó cobrado ${r.datos.totalDeudas}, pagado ${r.datos.totalPagado}, saldo ${r.datos.saldo}`)
  })
  await prueba('Búsqueda', 'Filtro "con saldo" incluye al negocio con deuda', async () => {
    const r = await api('GET', `/api/negocios?local=${LOCAL}&conSaldo=true`)
    esperarStatus(r, 200)
    esperar(r.datos.totalElementos === 1 && igual(r.datos.contenido[0].saldoPendiente, 500000), 'no aparece con saldo 500.000')
  })

  // ---------------- Pagos (HU-10)
  await prueba('Pagos', 'Pago mayor que el saldo es rechazado (409)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/pagos`, { fecha: hoyBogota(), monto: 999999999 }), 409)
  })
  await prueba('Pagos', 'Pago con fecha futura es rechazado (400)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/pagos`, { fecha: hoyBogota(1), monto: 1000 }), 400)
  })
  await prueba('Pagos', 'Pago con monto cero es rechazado (400)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/pagos`, { fecha: hoyBogota(), monto: 0 }), 400)
  })
  await prueba('Pagos', 'Pago parcial se aplica primero a las deudas más antiguas (octubre antes que noviembre)', async () => {
    const r = await api('POST', `/api/negocios/${negocio.id}/pagos`, { fecha: hoyBogota(), monto: 350000 })
    esperarStatus(r, 201)
    const { pago, saldoAnterior, saldoNuevo } = r.datos
    esperar(igual(saldoAnterior, 500000) && igual(saldoNuevo, 150000), `comprobante: anterior ${saldoAnterior}, nuevo ${saldoNuevo}`)
    const suma = pago.aplicaciones.reduce((s, a) => s + Number(a.monto), 0)
    esperar(igual(suma, 350000), `las aplicaciones suman ${suma} y el pago es 350.000`)
    esperar(!pago.aplicaciones.some((a) => a.deudaId === deudas.admNov?.id), 'se abonó a noviembre antes de terminar octubre')
    pagoParcial = pago
    return `aplicado a ${pago.aplicaciones.length} deudas de octubre`
  })
  await prueba('Estado de cuenta', 'Después del pago: pagado 350.000, saldo 150.000 y estados de deuda correctos', async () => {
    const r = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    esperarStatus(r, 200)
    esperar(igual(r.datos.totalPagado, 350000) && igual(r.datos.saldo, 150000), `pagado ${r.datos.totalPagado}, saldo ${r.datos.saldo}`)
    const nov = r.datos.deudas.find((d) => d.id === deudas.admNov?.id)
    esperar(nov && igual(nov.pagado, 0) && nov.estado === 'PENDIENTE', 'noviembre no debería tener abonos')
    const pagadas = r.datos.deudas.filter((d) => d.estado === 'PAGADA').length
    esperar(pagadas === 1, `se esperaba 1 deuda de octubre PAGADA y hay ${pagadas}`)
  })
  await prueba('Deudas', 'Corregir valor por debajo de lo ya pagado es rechazado (409)', async () => {
    const r0 = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    const conAbono = r0.datos.deudas.filter((d) => d.pagado > 0).sort((a, b) => b.pagado - a.pagado)[0]
    esperar(conAbono, 'no hay deudas con abono para probar')
    esperarStatus(await api('PUT', `/api/deudas/${conAbono.id}`, { valor: Number(conAbono.pagado) - 1 }), 409)
  })
  await prueba('Deudas', 'Corregir valor hacia arriba actualiza el saldo', async () => {
    const r = await api('PUT', `/api/deudas/${deudas.admNov.id}`, { valor: 120000 })
    esperarStatus(r, 200)
    esperar(igual(r.datos.valor, 120000) && igual(r.datos.saldo, 120000), `valor ${r.datos.valor}, saldo ${r.datos.saldo}`)
    const c = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    esperar(igual(c.datos.saldo, 170000), `el saldo total debía quedar en 170.000 y quedó ${c.datos.saldo}`)
  })
  await prueba('Negocios', 'Dar de baja un negocio con saldo es rechazado (409)', async () => {
    esperarStatus(await api('DELETE', `/api/negocios/${negocio.id}`), 409)
  })
  await prueba('Pagos', 'Anular pago restituye el saldo de las deudas', async () => {
    esperar(pagoParcial, 'no hay pago para anular (falló una prueba anterior)')
    saldoAntesDeAnular = Number((await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)).datos.saldo)
    const r = await api('POST', `/api/pagos/${pagoParcial.id}/anulacion`)
    esperarStatus(r, 200)
    esperar(r.datos.estado === 'ANULADO', `estado ${r.datos.estado}`)
    const c = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    esperar(igual(c.datos.saldo, saldoAntesDeAnular + 350000), `saldo ${c.datos.saldo}, se esperaba ${saldoAntesDeAnular + 350000}`)
    esperar(igual(c.datos.totalPagado, 0), `totalPagado ${c.datos.totalPagado} debería ser 0 (no cuenta pagos anulados)`)
    esperar(c.datos.pagos.some((p) => p.id === pagoParcial.id && p.estado === 'ANULADO'), 'el pago anulado debe seguir en el historial')
  })
  await prueba('Pagos', 'Anular dos veces el mismo pago es rechazado (409)', async () => {
    esperarStatus(await api('POST', `/api/pagos/${pagoParcial?.id ?? 0}/anulacion`), 409)
  })
  await prueba('Pagos', 'Anular un pago inexistente responde 404', async () => {
    esperarStatus(await api('POST', '/api/pagos/99999999/anulacion'), 404)
  })
  await prueba('Pagos', 'Pagar el saldo completo deja la cuenta en cero', async () => {
    const saldo = Number((await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)).datos.saldo)
    const r = await api('POST', `/api/negocios/${negocio.id}/pagos`, { fecha: hoyBogota(), monto: saldo })
    esperarStatus(r, 201)
    esperar(igual(r.datos.saldoNuevo, 0), `saldo nuevo ${r.datos.saldoNuevo}`)
    const c = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    esperar(c.datos.deudas.every((d) => d.estado === 'PAGADA'), 'quedaron deudas sin pagar')
  })

  // ---------------- Baja lógica
  await prueba('Negocios', 'Dar de baja un negocio sin saldo (queda INACTIVO)', async () => {
    const r = await api('DELETE', `/api/negocios/${negocio.id}`)
    esperarStatus(r, 200)
    esperar(r.datos.estado === 'INACTIVO', `estado ${r.datos.estado}`)
  })
  await prueba('Negocios', 'Un negocio inactivo no admite deudas, pagos ni edición (409)', async () => {
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/deudas`, { concepto: 'ALQUILER', anio: 2026, mes: 12, valor: 1000 }), 409)
    esperarStatus(await api('POST', `/api/negocios/${negocio.id}/pagos`, { fecha: hoyBogota(), monto: 1000 }), 409)
    esperarStatus(await api('PUT', `/api/negocios/${negocio.id}`, { nombre: 'X', local: LOCAL, documentoPropietario: DOC, nombrePropietario: 'X', telefonoPropietario: null }), 409)
  })
  await prueba('Búsqueda', 'El listado normal oculta los inactivos y "incluirInactivos" los muestra', async () => {
    const normal = await api('GET', `/api/negocios?local=${LOCAL}`)
    const todos = await api('GET', `/api/negocios?local=${LOCAL}&incluirInactivos=true`)
    esperar(normal.datos.totalElementos === 0, 'el inactivo aparece en el listado normal')
    esperar(todos.datos.totalElementos >= 1, 'el inactivo no aparece con incluirInactivos')
  })
  await prueba('Negocios', 'El historial del negocio dado de baja se conserva', async () => {
    const c = await api('GET', `/api/negocios/${negocio.id}/estado-cuenta`)
    esperarStatus(c, 200)
    esperar(c.datos.deudas.length === 3 && c.datos.pagos.length === 2, `deudas ${c.datos.deudas.length}, pagos ${c.datos.pagos.length}`)
  })
  await prueba('Negocios', 'El local queda libre: se puede registrar un negocio nuevo en él', async () => {
    const r = await api('POST', '/api/negocios', { nombre: 'Nuevo inquilino de prueba', local: LOCAL, documentoPropietario: `8${DOC.slice(1)}`, nombrePropietario: 'Nuevo Propietario', telefonoPropietario: null })
    esperarStatus(r, 201)
    esperarStatus(await api('DELETE', `/api/negocios/${r.datos.id}`), 200) // se da de baja para no dejar basura activa
  })

  // ---------------- Consistencia de TODOS los datos guardados
  await prueba('Consistencia', 'En todos los negocios: saldo del listado = estado de cuenta = suma de deudas', async () => {
    const todos = []
    for (let pagina = 0; ; pagina++) {
      const r = await api('GET', `/api/negocios?incluirInactivos=true&tamano=100&pagina=${pagina}`)
      esperarStatus(r, 200)
      todos.push(...r.datos.contenido)
      if (pagina + 1 >= r.datos.totalPaginas) break
    }
    const problemas = []
    for (const { negocio: n, saldoPendiente } of todos) {
      const c = (await api('GET', `/api/negocios/${n.id}/estado-cuenta`)).datos
      const sumaValor = c.deudas.reduce((s, d) => s + Number(d.valor), 0)
      const sumaSaldo = c.deudas.reduce((s, d) => s + Number(d.saldo), 0)
      const pagado = c.pagos.filter((p) => p.estado === 'VIGENTE').reduce((s, p) => s + Number(p.monto), 0)
      const etiqueta = `${n.local} ${n.nombre}`
      if (!igual(saldoPendiente, c.saldo)) problemas.push(`${etiqueta}: listado ${pesos(saldoPendiente)} ≠ estado de cuenta ${pesos(c.saldo)}`)
      if (!igual(c.saldo, sumaSaldo)) problemas.push(`${etiqueta}: saldo ${pesos(c.saldo)} ≠ suma de saldos de deudas ${pesos(sumaSaldo)}`)
      if (!igual(c.totalDeudas, sumaValor)) problemas.push(`${etiqueta}: total cobrado ${pesos(c.totalDeudas)} ≠ suma de deudas ${pesos(sumaValor)}`)
      if (!igual(c.totalPagado, pagado)) problemas.push(`${etiqueta}: total pagado ${pesos(c.totalPagado)} ≠ suma de pagos vigentes ${pesos(pagado)}`)
      if (!igual(c.totalDeudas - c.totalPagado, c.saldo)) problemas.push(`${etiqueta}: cobrado - pagado ≠ saldo`)
      for (const d of c.deudas) {
        if (!igual(Number(d.valor) - Number(d.pagado), d.saldo)) problemas.push(`${etiqueta}: deuda ${d.id} valor - pagado ≠ saldo`)
        if ((Number(d.saldo) > 0) !== (d.estado === 'PENDIENTE')) problemas.push(`${etiqueta}: deuda ${d.id} estado ${d.estado} con saldo ${d.saldo}`)
      }
      for (const p of c.pagos) {
        const suma = p.aplicaciones.reduce((s, a) => s + Number(a.monto), 0)
        if (!igual(suma, p.monto)) problemas.push(`${etiqueta}: pago ${p.id} de ${pesos(p.monto)} aplicado por ${pesos(suma)}`)
      }
      if (n.estado === 'INACTIVO' && c.saldo > 0) problemas.push(`${etiqueta}: inactivo con saldo ${pesos(c.saldo)}`)
    }
    esperar(problemas.length === 0, problemas.slice(0, 8).join('\n        '))
    return `${todos.length} negocios revisados`
  })

  terminar()
}

function terminar(motivo) {
  let grupoActual = ''
  for (const r of resultados) {
    if (r.grupo !== grupoActual) {
      grupoActual = r.grupo
      console.log(`\n${grupoActual}`)
    }
    console.log(`  ${r.ok ? 'OK   ' : 'FALLA'} ${r.nombre}${r.detalle ? ` -> ${r.detalle}` : ''}`)
  }
  if (motivo) console.log(`\n${motivo}`)
  if (errores500.length) {
    console.log('\nErrores 500 del servidor (revisar el log del Domain Service):')
    errores500.forEach((e) => console.log('  ' + e))
  }
  const fallas = resultados.filter((r) => !r.ok).length
  console.log(`\nResultado: ${resultados.length - fallas} de ${resultados.length} pruebas correctas${fallas ? `, ${fallas} con fallas` : ''}.\n`)
  process.exitCode = fallas || motivo ? 1 : 0
}

main().catch((e) => {
  console.error('\nError inesperado:', e.message)
  if (e.cause?.code === 'ECONNREFUSED') console.error('¿Están encendidos AuthCore (8081) y el Domain Service (8082)?')
  terminar()
})
