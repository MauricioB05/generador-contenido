import { useEffect, useState } from 'react'

function App() {
  const [mensaje, setMensaje] = useState('Conectando con el backend...')

  useEffect(() => {
    fetch('http://127.0.0.1:8000/')
      .then((respuesta) => respuesta.json())
      .then((datos) => setMensaje(datos.mensaje))
      .catch(() => setMensaje('❌ No se pudo conectar con el backend'))
  }, [])

  return (
    <div style={{ padding: '2rem', fontFamily: 'sans-serif' }}>
      <h1>Generador de Contenido con IA</h1>
      <p>{mensaje}</p>
    </div>
  )
}

export default App