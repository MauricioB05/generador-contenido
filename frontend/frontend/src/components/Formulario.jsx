const REDES = ['Instagram', 'Facebook', 'TikTok', 'X', 'LinkedIn']
const TONOS = ['Cercano', 'Profesional', 'Divertido', 'Inspirador']

const EJEMPLOS = [
  {
    etiqueta: 'Panadería',
    texto: 'Panadería artesanal en Barranquilla, hoy tenemos pan de queso recién horneado',
  },
  {
    etiqueta: 'Ropa deportiva',
    texto: 'Tienda de ropa deportiva para mujer con envíos a toda Colombia',
  },
  {
    etiqueta: 'Barbería',
    texto: 'Barbería de barrio que abre una nueva sede en el norte de la ciudad',
  },
]

function GrupoOpciones({ etiqueta, opciones, valor, onSeleccion }) {
  return (
    <fieldset className="grupo">
      <legend>{etiqueta}</legend>
      <div className="opciones">
        {opciones.map((opcion) => (
          <button
            key={opcion}
            type="button"
            className={`opcion ${valor === opcion ? 'activa' : ''}`}
            aria-pressed={valor === opcion}
            onClick={() => onSeleccion(opcion)}
          >
            {opcion}
          </button>
        ))}
      </div>
    </fieldset>
  )
}

function Formulario({ solicitud, onCambio, onGenerar, cargando }) {
  const actualizar = (campo, valor) => onCambio({ ...solicitud, [campo]: valor })
  const textoValido = solicitud.descripcion.trim().length >= 5

  const enviar = (evento) => {
    evento.preventDefault()
    if (textoValido && !cargando) onGenerar()
  }

  return (
    <form className="panel formulario" onSubmit={enviar}>
      <div>
        <label htmlFor="descripcion" className="etiqueta">
          Cuéntanos sobre tu negocio
        </label>
        <p className="ayuda">Qué vendes, dónde estás y qué quieres comunicar hoy.</p>
        <textarea
          id="descripcion"
          rows={5}
          maxLength={500}
          value={solicitud.descripcion}
          onChange={(e) => actualizar('descripcion', e.target.value)}
          placeholder="Ej: Heladería en el centro, esta semana lanzamos un sabor de mango biche"
        />
        <div className="textarea-pie">
          <div className="ejemplos">
            <span>Prueba con:</span>
            {EJEMPLOS.map((ejemplo) => (
              <button
                key={ejemplo.etiqueta}
                type="button"
                className="ejemplo"
                onClick={() => actualizar('descripcion', ejemplo.texto)}
              >
                {ejemplo.etiqueta}
              </button>
            ))}
          </div>
          <span className="contador">{solicitud.descripcion.length}/500</span>
        </div>
      </div>

      <GrupoOpciones
        etiqueta="Red social"
        opciones={REDES}
        valor={solicitud.red_social}
        onSeleccion={(valor) => actualizar('red_social', valor)}
      />

      <GrupoOpciones
        etiqueta="Tono"
        opciones={TONOS}
        valor={solicitud.tono}
        onSeleccion={(valor) => actualizar('tono', valor)}
      />

      <button type="submit" className="boton-principal" disabled={!textoValido || cargando}>
        {cargando ? 'Generando…' : 'Generar contenido'}
      </button>
    </form>
  )
}

export default Formulario
