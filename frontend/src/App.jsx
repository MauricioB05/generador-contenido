import { useState } from 'react'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const REDES = ['Instagram', 'Facebook', 'TikTok', 'X', 'LinkedIn']
const TONOS = ['Cercano', 'Profesional', 'Divertido', 'Inspirador']

function BotonCopiar({ texto }) {
  const [copiado, setCopiado] = useState(false)

  const copiar = async () => {
    await navigator.clipboard.writeText(texto)
    setCopiado(true)
    setTimeout(() => setCopiado(false), 1500)
  }

  return (
    <button type="button" className="boton-copiar" onClick={copiar}>
      {copiado ? '✓ Copiado' : 'Copiar'}
    </button>
  )
}

function App() {
  const [descripcion, setDescripcion] = useState('')
  const [redSocial, setRedSocial] = useState('Instagram')
  const [tono, setTono] = useState('Cercano')
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState('')
  const [resultado, setResultado] = useState(null)

  const generar = async (evento) => {
    evento.preventDefault()
    setCargando(true)
    setError('')
    setResultado(null)

    try {
      const respuesta = await fetch(`${API_URL}/generar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ descripcion, red_social: redSocial, tono }),
      })
      const datos = await respuesta.json()

      if (!respuesta.ok) {
        throw new Error(
          typeof datos.detail === 'string' ? datos.detail : 'Revisa los datos ingresados.'
        )
      }
      setResultado(datos)
    } catch (err) {
      setError(
        err.message === 'Failed to fetch'
          ? 'No se pudo conectar con el servidor. ¿Está encendido el backend?'
          : err.message
      )
    } finally {
      setCargando(false)
    }
  }

  const textoValido = descripcion.trim().length >= 5

  return (
    <main className="contenedor">
      <header>
        <h1>Generador de Contenido con IA</h1>
        <p className="subtitulo">
          Describe tu negocio y obtén subtítulos, ideas y hashtags listos para publicar.
        </p>
      </header>

      <form className="tarjeta formulario" onSubmit={generar}>
        <label htmlFor="descripcion">¿De qué es tu negocio o publicación?</label>
        <textarea
          id="descripcion"
          rows={4}
          maxLength={500}
          value={descripcion}
          onChange={(e) => setDescripcion(e.target.value)}
          placeholder="Ej: Panadería artesanal en Barranquilla, hoy tenemos pan de queso recién horneado"
        />
        <span className="contador">{descripcion.length}/500</span>

        <div className="fila">
          <div className="campo">
            <label htmlFor="red">Red social</label>
            <select id="red" value={redSocial} onChange={(e) => setRedSocial(e.target.value)}>
              {REDES.map((red) => (
                <option key={red}>{red}</option>
              ))}
            </select>
          </div>
          <div className="campo">
            <label htmlFor="tono">Tono</label>
            <select id="tono" value={tono} onChange={(e) => setTono(e.target.value)}>
              {TONOS.map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
          </div>
        </div>

        <button type="submit" className="boton-principal" disabled={!textoValido || cargando}>
          {cargando ? 'Generando…' : '✨ Generar contenido'}
        </button>
      </form>

      {error && <div className="alerta">{error}</div>}

      {resultado && (
        <section>
          <div className="tarjeta">
            <h2>📝 Subtítulos</h2>
            {resultado.contenido.subtitulos.map((subtitulo, i) => (
              <div key={i} className="item">
                <p>{subtitulo}</p>
                <div className="item-pie">
                  <span className="contador">{subtitulo.length} caracteres</span>
                  <BotonCopiar texto={subtitulo} />
                </div>
              </div>
            ))}
          </div>

          <div className="tarjeta">
            <h2>💡 Ideas de contenido</h2>
            {resultado.contenido.ideas.map((idea, i) => (
              <div key={i} className="item">
                <p>{idea}</p>
                <div className="item-pie">
                  <span />
                  <BotonCopiar texto={idea} />
                </div>
              </div>
            ))}
          </div>

          <div className="tarjeta">
            <div className="titulo-con-boton">
              <h2># Hashtags</h2>
              <BotonCopiar texto={resultado.contenido.hashtags.join(' ')} />
            </div>
            <div className="hashtags">
              {resultado.contenido.hashtags.map((hashtag, i) => (
                <span key={i} className="hashtag">{hashtag}</span>
              ))}
            </div>
          </div>

          <p className="metadatos">
            Generado con {resultado.modelo} en {resultado.tiempo_segundos} s · Este contenido fue
            generado por IA, revísalo antes de publicar.
          </p>
        </section>
      )}
    </main>
  )
}

export default App