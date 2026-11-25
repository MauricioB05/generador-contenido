import { useState } from 'react'
import BotonCopiar from './BotonCopiar'

function EstadoVacio() {
  return (
    <div className="panel vacio">
      <h2>Tu contenido aparecerá aquí</h2>
      <ol className="pasos-vacio">
        <li>
          <strong>Describe tu negocio</strong> en una o dos frases.
        </li>
        <li>
          <strong>Elige la red social y el tono</strong> que quieres usar.
        </li>
        <li>
          <strong>Copia y publica</strong> el texto que más te guste.
        </li>
      </ol>
    </div>
  )
}

function Cargando() {
  return (
    <div className="panel" aria-busy="true">
      <p className="cargando-texto">Escribiendo tu contenido… puede tardar unos segundos.</p>
      <div className="esqueleto titulo" />
      <div className="esqueleto bloque" />
      <div className="esqueleto bloque" />
      <div className="esqueleto bloque" />
    </div>
  )
}

function VistaPrevia({ subtitulo, hashtags, redSocial }) {
  const publicacion = `${subtitulo}\n\n${hashtags.join(' ')}`

  return (
    <div className="vista-previa">
      <div className="vp-cabecera">
        <span className="vp-avatar">TN</span>
        <div>
          <strong>Tu negocio</strong>
          <span className="vp-red">Vista previa · {redSocial}</span>
        </div>
      </div>
      <div className="vp-imagen">Tu foto o video aquí</div>
      <p className="vp-texto">{subtitulo}</p>
      <p className="vp-hashtags">{hashtags.join(' ')}</p>
      <div className="vp-accion">
        <BotonCopiar texto={publicacion} etiqueta="Copiar publicación completa" principal />
      </div>
    </div>
  )
}

function Contenido({ resultado, onRegenerar }) {
  const [seleccionado, setSeleccionado] = useState(0)
  const { subtitulos, ideas, hashtags } = resultado.contenido

  return (
    <>
      <div className="panel">
        <div className="panel-cabecera">
          <h2>Subtítulos</h2>
          <button type="button" className="boton-secundario" onClick={onRegenerar}>
            Generar otra versión
          </button>
        </div>
        <p className="ayuda">Elige uno para verlo en la vista previa.</p>
        <div className="lista-subtitulos">
          {subtitulos.map((subtitulo, i) => (
            <div key={i} className={`subtitulo ${i === seleccionado ? 'seleccionado' : ''}`}>
              <button
                type="button"
                className="subtitulo-cuerpo"
                aria-pressed={i === seleccionado}
                onClick={() => setSeleccionado(i)}
              >
                <span className="numero">{String(i + 1).padStart(2, '0')}</span>
                <span className="subtitulo-texto">{subtitulo}</span>
              </button>
              <div className="subtitulo-pie">
                <span className="contador">{subtitulo.length} caracteres</span>
                <BotonCopiar texto={subtitulo} />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="fila-resultados">
        <div className="panel">
          <h2>Vista previa</h2>
          <VistaPrevia
            subtitulo={subtitulos[seleccionado]}
            hashtags={hashtags}
            redSocial={resultado.red_social}
          />
        </div>

        <div className="columna">
          <div className="panel">
            <div className="panel-cabecera">
              <h2>Hashtags</h2>
              <BotonCopiar texto={hashtags.join(' ')} etiqueta="Copiar todos" />
            </div>
            <div className="hashtags">
              {hashtags.map((hashtag) => (
                <span key={hashtag} className="hashtag">
                  {hashtag}
                </span>
              ))}
            </div>
          </div>

          <div className="panel">
            <h2>Ideas de contenido</h2>
            <ul className="ideas">
              {ideas.map((idea, i) => (
                <li key={i} className="idea">
                  <p>{idea}</p>
                  <BotonCopiar texto={idea} />
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      <p className="nota-ia">
        Contenido generado con inteligencia artificial. Revísalo antes de publicar.
        <span className="nota-tecnica">
          {resultado.modelo} · {resultado.tiempo_segundos} s
        </span>
      </p>
    </>
  )
}

function Resultados({ resultado, cargando, error, onRegenerar }) {
  if (cargando) return <Cargando />

  return (
    <section className="resultados" id="resultados">
      {error && (
        <div className="alerta" role="alert">
          {error}
        </div>
      )}
      {resultado ? (
        // La "key" reinicia el subtítulo seleccionado cada vez que llega un resultado nuevo
        <Contenido key={resultado.id} resultado={resultado} onRegenerar={onRegenerar} />
      ) : (
        <EstadoVacio />
      )}
    </section>
  )
}

export default Resultados
