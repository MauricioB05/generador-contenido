import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import App from '../App'

const SUBTITULOS = [
  'Pan de queso recién horneado. ¡Ven por el tuyo!',
  'Todo hecho a mano desde temprano. ¡Escríbenos!',
  'Antojo de la tarde resuelto. ¡Etiqueta a alguien!',
]

const RESPUESTA_EXITOSA = {
  modelo: 'modelo-prueba',
  tiempo_segundos: 3.2,
  contenido: {
    subtitulos: SUBTITULOS,
    ideas: ['Reel: proceso del pan', 'Carrusel: combinaciones', 'Historia: encuesta'],
    hashtags: ['#PanDeQueso', '#Barranquilla', '#HechoAMano'],
  },
}

function simularBackend(respuesta) {
  const fetchSimulado = vi.fn().mockResolvedValue(respuesta)
  vi.stubGlobal('fetch', fetchSimulado)
  return fetchSimulado
}

async function generarContenido(usuario) {
  await usuario.type(screen.getByLabelText('Cuéntanos sobre tu negocio'), 'Panadería en Barranquilla')
  await usuario.click(screen.getByRole('button', { name: 'Generar contenido' }))
}

describe('App (flujo completo)', () => {
  it('muestra el estado inicial vacío', () => {
    render(<App />)
    expect(screen.getByText('Tu contenido aparecerá aquí')).toBeInTheDocument()
  })

  it('envía la solicitud y muestra subtítulos, hashtags e ideas', async () => {
    const usuario = userEvent.setup()
    const fetchSimulado = simularBackend({ ok: true, json: async () => RESPUESTA_EXITOSA })
    render(<App />)

    await generarContenido(usuario)

    // La solicitud se envía al endpoint correcto con los datos del formulario
    const [url, opciones] = fetchSimulado.mock.calls[0]
    expect(url).toContain('/generar')
    expect(JSON.parse(opciones.body)).toEqual({
      descripcion: 'Panadería en Barranquilla',
      red_social: 'Instagram',
      tono: 'Cercano',
    })

    // Se muestran los resultados
    expect(await screen.findByText('Subtítulos')).toBeInTheDocument()
    expect(screen.getByText(SUBTITULOS[1])).toBeInTheDocument()
    expect(screen.getByText('#PanDeQueso')).toBeInTheDocument()
    expect(screen.getByText('Reel: proceso del pan')).toBeInTheDocument()
    expect(screen.getByText(/generado con inteligencia artificial/i)).toBeInTheDocument()
  })

  it('actualiza la vista previa al elegir otro subtítulo', async () => {
    const usuario = userEvent.setup()
    simularBackend({ ok: true, json: async () => RESPUESTA_EXITOSA })
    const { container } = render(<App />)

    await generarContenido(usuario)
    await screen.findByText('Subtítulos')

    // Al inicio, la vista previa muestra el primer subtítulo
    expect(container.querySelector('.vp-texto')).toHaveTextContent(SUBTITULOS[0])

    await usuario.click(screen.getByText(SUBTITULOS[2]))
    expect(container.querySelector('.vp-texto')).toHaveTextContent(SUBTITULOS[2])
  })

  it('muestra el mensaje del servidor cuando la IA no está disponible', async () => {
    const usuario = userEvent.setup()
    simularBackend({
      ok: false,
      json: async () => ({ detail: 'El servicio de IA está ocupado en este momento.' }),
    })
    render(<App />)

    await generarContenido(usuario)
    expect(await screen.findByRole('alert')).toHaveTextContent('El servicio de IA está ocupado')
  })

  it('avisa cuando no hay conexión con el backend', async () => {
    const usuario = userEvent.setup()
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    render(<App />)

    await generarContenido(usuario)
    expect(await screen.findByRole('alert')).toHaveTextContent('No se pudo conectar con el servidor')
  })
})