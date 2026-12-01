# faceless-render

Motor 3D público (Blender + Cycles) de Facelessfactory. Convierte un `job.json` + `voice.wav` en un Short vertical
con escenas low-poly, subtítulos karaoke, tarjetas de datos y cierre "Dale like y comenta".

- `engine/kit.py`: primitivas, materiales, cámara, personajes con ojos, cejas, pelo y boca, y sus animaciones.
- `engine/props.py`: más de 60 objetos procedurales. Un `assets/models/<nombre>.glb` los reemplaza automáticamente.
- `engine/templates.py`: 17 plantillas de escena (ver `catalog.json`).
- `engine/render_job.py`: renderiza la escena *i* de un job, o un rango de cuadros.
- `engine/compose.py`: junta clips, overlays, karaoke y voz, y produce el mp4 final.
- `.github/workflows/render.yml`: render en paralelo → compose → rama `final-*` → publica vía la fábrica privada.
  Si algo falla, pide el video clásico.
- `.github/workflows/add_asset.yml`: agrega un modelo 3D libre (URL) a la biblioteca.
- `.github/workflows/preview.yml`: hoja de contacto con una vista de cada plantilla.

Cómo agregar plantillas u objetos: [docs/TEMPLATES.md](docs/TEMPLATES.md).
