import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import Formulario from '../components/Formulario'

const SOLICITUD_VACIA = { descripcion: '', red_social: 'Instagram', tono: 'Cercano' }
const SOLICITUD_VALIDA = { ...SOLICITUD_VACIA, descripcion: 'Panadería en Barranquilla' }

function renderizar(props = {}) {
  const funciones = { onCambio: vi.fn(), onGenerar: vi.fn() }
  render(
    <Formulario solicitud={SOLICITUD_VACIA} cargando={false} {...funciones} {...props} />
  )
  return funciones
}

describe('Formulario', () => {
  it('deshabilita el botón si la descripción está vacía', () => {
    renderizar()
    expect(screen.getByRole('button', { name: 'Generar contenido' })).toBeDisabled()
  })

  it('habilita el botón y genera cuando la descripción es válida', async () => {
    const usuario = userEvent.setup()
    const { onGenerar } = renderizar({ solicitud: SOLICITUD_VALIDA })

    const boton = screen.getByRole('button', { name: 'Generar contenido' })
    expect(boton).toBeEnabled()
    await usuario.click(boton)
    expect(onGenerar).toHaveBeenCalledTimes(1)
  })

  it('muestra el contador de caracteres', () => {
    renderizar({ solicitud: SOLICITUD_VALIDA })
    expect(screen.getByText(`${SOLICITUD_VALIDA.descripcion.length}/500`)).toBeInTheDocument()
  })

  it('llena la descripción al elegir un ejemplo', async () => {
    const usuario = userEvent.setup()
    const { onCambio } = renderizar()

    await usuario.click(screen.getByRole('button', { name: 'Panadería' }))
    expect(onCambio).toHaveBeenCalledWith(
      expect.objectContaining({ descripcion: expect.stringContaining('Panadería') })
    )
  })

  it('cambia la red social seleccionada', async () => {
    const usuario = userEvent.setup()
    const { onCambio } = renderizar()

    await usuario.click(screen.getByRole('button', { name: 'LinkedIn' }))
    expect(onCambio).toHaveBeenCalledWith(expect.objectContaining({ red_social: 'LinkedIn' }))
  })

  it('marca como activas la red social y el tono elegidos', () => {
    renderizar()
    expect(screen.getByRole('button', { name: 'Instagram' })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('button', { name: 'Cercano' })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('button', { name: 'TikTok' })).toHaveAttribute('aria-pressed', 'false')
  })

  it('muestra el estado de carga y bloquea el botón mientras genera', () => {
    renderizar({ solicitud: SOLICITUD_VALIDA, cargando: true })
    expect(screen.getByRole('button', { name: 'Generando…' })).toBeDisabled()
  })
})