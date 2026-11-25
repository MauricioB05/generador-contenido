import { useEffect, useState } from 'react'
import Formulario from './components/Formulario'
import Resultados from './components/Resultados'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

function App() {
  const [solicitud, setSolicitud] = useState({
    descripcion: '',
    red_social: 'Instagram',
    tono: 'Cercano',
  })
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState('')
  const [resultado, setResultado] = useState(null)

  // En celular, al llegar un resultado nuevo, bajar automáticamente hasta él
  useEffect(() => {
    if (resultado && window.innerWidth <= 860) {
      document.getElementById('resultados')?.scrollIntoView({ behavior: 'smooth' })
    }
  }, [resultado])

  const generar = async () => {
    setCargando(true)
    setError('')

    try {
      const respuesta = await fetch(`${API_URL}/generar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(solicitud),
      })
      const datos = await respuesta.json()

      if (!respuesta.ok) {
        throw new Error(
          typeof datos.detail === 'string' ? datos.detail : 'Revisa los datos ingresados.'
        )
      }
      // Se guarda la red social usada para que la vista previa no cambie si el usuario
      // modifica el formulario después de generar
      setResultado({ ...datos, id: Date.now(), red_social: solicitud.red_social })
    } catch (err) {
      setError(
        err.message === 'Failed to fetch'
          ? 'No se pudo conectar con el servidor. Verifica que el backend esté encendido.'
          : err.message
      )
    } finally {
      setCargando(false)
    }
  }

  return (
    <div className="app">
      <header className="barra">
        <div className="marca">
          <span className="marca-logo">Vitrina</span>
          <span className="marca-etiqueta">Prototipo académico</span>
        </div>
        <p className="barra-lema">Contenido para tus redes sociales, listo en minutos.</p>
      </header>

      <main className="disposicion">
        <Formulario
          solicitud={solicitud}
          onCambio={setSolicitud}
          onGenerar={generar}
          cargando={cargando}
        />
        <Resultados
          resultado={resultado}
          cargando={cargando}
          error={error}
          onRegenerar={generar}
        />
      </main>
    </div>
  )
}

export default App
