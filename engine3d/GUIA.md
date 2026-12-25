# Cómo hacer un Short con voz en 3D (un modelo propio para cada video)
Estilo aprobado por Matheus el 23/12/2026 ("me encantó el modelaje, es perfecto, haz los demás así, haciendo cada modelo para cada video").

## Pasos
0. `pip install --break-system-packages -r engine3d/requirements.txt` (bpy 5.3, Python 3.13), ffmpeg. Clonar faceless-render y faceless-factory.
1. **Tema**: el siguiente `pending` de `faceless-factory/work/topics_queue.json` que no esté en `work/ready/`. Leer `work/scripts/<id>.json`.
   Revisar cada frase contra `facts`: si algo es falso, viejo o no se entiende, corregirlo (con fuente nueva en `facts`). Los de dinero (`finance_dataset`) suelen no responder a su título: reescribirlos como `factual_verified` con datos de `pipeline/data/` (ejemplo: seed13). Nada inventado.
2. **Plan**: `work/shots3d/<id>.json` (copiar uno): `mod`, pregunta final, una escena `e0..eN` por frase y `fin`. Commit y push a `main` de la fábrica.
3. **Voz**: dispatch de `voice_job.yml` con `ids` → ramas `vj-<id>-<run>`. Luego `bash engine3d/tools/voz.sh <run> <id>` (da cada palabra con su segundo).
4. **Modelar** `engine3d/videos/<id>.py`: funciones `e0..eN` y `fin`, firma `(S, T, P, w)`; `w("palabra")` = segundo en que se dice. Mirar `nf25.py`, `cr16.py` y `seed13.py` como referencia. Reusar piezas de `parts.py`/`world.py` y agregar ahí las nuevas; cada escena con su propio objeto y su propia acción.
5. **Mirar**: `bash engine3d/tools/still.sh <id> "0:20 0:80 1:60 ..." /tmp/c.jpg` y abrir la imagen. Mínimo 1 cuadro por escena, 2 si hay movimiento. Corregir hasta que todo se vea bien ANTES de lanzar.
6. **Render**: `bash engine3d/tools/lanza.sh <id>` (30-60 min en GitHub, gratis; no publica). Da rama `job-<id>-<hora>` y número de corrida. Al terminar, el video queda en la rama `final-job-<id>-<hora>-r<corrida>-<n>` o parecida (`git ls-remote`).
7. **Revisar el video**: `bash engine3d/tools/revisa.sh <rama final> <id>`: 0 saltos fuera de los cortes de escena, volumen normal, y mirar `/tmp/out/<id>.jpg`.
8. **Dejar listo**: `faceless-factory/work/ready/<id>.json` = `{"video_branch": "final-...", "voice_branch": "vj-<id>-<run>", "order": n}` (n = siguiente). Sale solo en su turno (16:07 y 00:07 UTC) en las 3 redes. Nunca registrar un video que no se miró.

## Reglas
- Cámara: UN movimiento por escena, giro lateral lento (10-26°). Nada de acercar y reiniciar: marea.
- La cámara mira desde +Y: **+x sale a la IZQUIERDA** de la pantalla. Ancho visible ≈ 0.38 × distancia; alto ≈ 0.72 × distancia.
- Etiquetas: pocas y cortas (1-2 por escena). Se quedan entre 24 % y 88 % del alto; si caen sobre el objeto, bajar el objeto (subir `look`) o poner la etiqueta abajo con `dy=0.13` a 0.18.
- Física y escala de verdad: engranes que engranan, ruedas que giran lo que avanzan, conteos exactos, alturas y áreas a escala. Los números en pantalla deben coincidir con lo que se dice.
- Todo es función de `t` (`S.on(fn)`), sin animación guardada. Los objetos que aparecen usan `pop`/`grow` o `hide_render`.
- `S.floor_ob.location.z` pone el piso; nada debe flotar ni atravesarlo sin querer.
- No mezclar monitos. No dibujar marcas, logotipos ni personas reales. No usar `engine/props.py`.
- La voz no se cambia. No gastar cuota de imágenes.

## Corregir solo una parte (sin rehacer todo el render)
- **Solo falló el armado**, o hay que cambiar subtítulos: dispatch de `recompose.yml` con `run_id` (render) y `job_branch`. Tarda 1 minuto y usa los trozos ya hechos (duran 2 días).
- **Una o dos escenas mal**: `bash engine3d/tools/lanza.sh <id> "1,5"` renderiza solo esas escenas; su armado falla a propósito. Luego `recompose.yml` con `run_id` = render original, `job_branch` = rama original y `patch_run` = la corrida nueva.
- `saltos.py` marca cambios aislados. Las piezas que aparecen de golpe salen ahí: mirar esos cuadros. Un objeto grande que cambia de lugar en un solo cuadro es un tirón y se corrige.
- Una pieza que se vuelve **negra** a medio video (rey de nf27, 24/12): se atribuye a caras sin área de `lathe` con radio 0; ya se evita en `forge.py`. Si vuelve a pasar, `saltos.py` la marca: mirar esos cuadros y rehacer solo esa escena.
- Mar en corte: clase `Sea` en `parts.py` (superficie y fondo como funciones de numpy); ejemplo en `videos/cr20.py`.
- Piezas nuevas (24/12): `moon`, `persona`, `Pila` + `rayado` (hojas apiladas que no se estiran al crecer), `hid`, `Llanta` (perfil plano o redondo con apoyo exacto al inclinar), `coche`, `piloto` (para la clase `Moto`). Cosas que se duplican: ver `videos/nf28.py`; moto en curva y conos que ruedan sin resbalar: `videos/cr12.py`.
- Números: no escribir decimales sueltos en la narración ("una décima de milímetro", no "0.1 milímetros").
- Bloque con rayas que GIRA: `rayado(hojas=N)` (rayas pegadas a la pieza). Con las rayas por altura del mundo, al girar parpadean franjas anchas (nf28, 24/12).
