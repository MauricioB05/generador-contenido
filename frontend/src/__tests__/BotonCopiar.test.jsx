import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import BotonCopiar from '../components/BotonCopiar'

describe('BotonCopiar', () => {
  it('muestra la etiqueta por defecto', () => {
    render(<BotonCopiar texto="Hola" />)
    expect(screen.getByRole('button', { name: 'Copiar' })).toBeInTheDocument()
  })

  it('copia el texto al portapapeles y confirma al usuario', async () => {
    const usuario = userEvent.setup()
    const writeText = vi.fn().mockResolvedValue()
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true })

    render(<BotonCopiar texto="Pan de queso recién horneado" />)
    await usuario.click(screen.getByRole('button', { name: 'Copiar' }))

    expect(writeText).toHaveBeenCalledWith('Pan de queso recién horneado')
    expect(await screen.findByRole('button', { name: /copiado/i })).toBeInTheDocument()
  })
})