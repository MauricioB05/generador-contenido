import { useState } from 'react'

function BotonCopiar({ texto, etiqueta = 'Copiar', principal = false }) {
  const [copiado, setCopiado] = useState(false)

  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(texto)
      setCopiado(true)
      setTimeout(() => setCopiado(false), 1600)
    } catch {
      // El navegador no permitió copiar (por ejemplo, sin HTTPS)
    }
  }

  return (
    <button
      type="button"
      className={principal ? 'boton-principal' : 'boton-copiar'}
      onClick={copiar}
    >
      {copiado ? 'Copiado ✓' : etiqueta}
    </button>
  )
}

export default BotonCopiar
