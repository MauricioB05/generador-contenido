import '@testing-library/jest-dom/vitest'
import { cleanup } from '@testing-library/react'
import { afterEach, vi } from 'vitest'

//  limpiar la pantalla simulada 
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})