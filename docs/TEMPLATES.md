# Plantillas y objetos

## Agregar un objeto (sin código)
Actions → **add-asset** → Run workflow:
- `url`: enlace a un modelo libre (glb, gltf, fbx, obj o zip). Fuentes CC0 recomendadas: Quaternius (quaternius.com),
  Kenney (kenney.nl), Poly Pizza con filtro CC0.
- `name`: nombre corto, por ejemplo `avion_comercial`.
- `file`: si es un zip, parte del nombre del archivo que quieres usar.
- `alias`: otros nombres separados por coma, por ejemplo `avion,aeronave`.

El workflow convierte el modelo a `assets/models/<name>.glb`, actualiza `assets/index.json` y `catalog.json`,
guarda una vista previa en `assets/previews/` y hace commit. Desde ese momento `prop("<name>")` usa el modelo.
Si el GLB tiene el mismo nombre que un objeto procedural, lo reemplaza.

Después hay que copiar `catalog.json` a la fábrica: `faceless-factory/pipeline/data/render_catalog.json`.
Lo hace agy o Claude.

## Agregar una plantilla (código)
En `engine/templates.py`:

```python
@template("mi_plantilla", "Qué muestra", {"param": "valores posibles"})
def t_mi_plantilla(T, P):          # T = cuadros, P = params del shot
    night(30)                      # o day(), room_set("office")...
    o = prop("rocket", (0, 0, 0), 1.0)
    key(o, 0, location=(0, 0, 0)); key(o, T, location=(0, 0, 3))
    orbit_cam(T, (0, 0, 1), 6, 5, 2, 1.8, -10, 10)
```

Reglas:
- Formato vertical 9:16: deja los objetos dentro de un ancho de ±1.8 a la distancia de cámara de 6–8.
- Usa los colores de `PAL` y `GOLD`, `CYAN`, `RED`.
- Nada de cifras inventadas dentro de la escena. Los números vienen solo de `params` (que salen del guion).
- Prueba local: `python engine/render_job.py tests/all_templates.json <i> out 4 --only 30`.
- Luego corre `python tools/catalog.py catalog.json` y copia el catálogo a la fábrica.

## Formato del job (lo arma la fábrica)
```json
{"id": "nf05", "fps": 24, "samples": 10, "words": [{"text": "Sin", "start": 0.25, "end": 0.4}],
 "scenes": [{"template": "versus", "params": {"left": "glass", "right": "diamond"},
             "overlay": [{"type": "pill", "text": "LA PARADOJA", "color": "gold", "at": 0.3}],
             "start": 0.0, "duration": 4.2, "frames": 102}]}
```
Overlays: `pill {text,color}`, `card {label,big,small,color}`, `stamp {text}`, `label {text,x,y,color}`.
`at` = segundo dentro de la escena en que aparece.
