# Cómo hacer un Short con voz en 3D (un modelo propio para cada video)
Estilo aprobado por Matheus el 23/12/2026 ("me encantó el modelaje, es perfecto, haz los demás así, haciendo cada modelo para cada video").

## FORMATO CORTO (obligatorio desde el 25/12/2026; pedido de Matheus con datos de YouTube Studio)
Por que: 58.9 % desliza; el mejor Short dura 30 s y la gran caida esta entre el segundo 4 y el 7. Referencia completa: `videos/nf28c.py` y `work/scripts/nf28c.json`.
- **30 a 45 s en total** (65-112 palabras, 7-13 frases). Guion con `"format": "corto"`. La voz NO se acelera: si pasa de 45 s, `voice_job` falla y se recortan palabras. Ideal: 30-38 s.
- **Primera frase = pregunta o dato impactante, y la respuesta o el dato clave ANTES del segundo 4** (comprobar con `voz.sh`: en que segundo se dice). Entre el 4 y el 7 tiene que pasar algo nuevo en pantalla.
- **Cuadro 1 fuerte y ya en movimiento**: nada de entradas lentas ni de esperar a la voz. La primera escena arranca con el objeto principal a media accion y con su etiqueta puesta.
- **Final en bucle**: la ultima frase deja la idea abierta y conecta con la primera ("Por eso..." -> primera frase). La ultima escena (`bucle`) es la MISMA toma de la primera en tiempo negativo, con la camara a la misma velocidad: el ultimo cuadro empata con el primero (ver `toma()` en nf28c). Sin "suscribete", sin "comenta", sin escena `fin`; la pregunta va solo en la descripcion (`question.caption_hook` del plan).
- **Nicho**: "que pasa si" y "como funciona" (ciencia, cuerpo, maquinas, dinero curioso). Nada de autoayuda, biografias ni comparativas de inversiones.
- **Voz**: Gemini **Fenrir**, elegida por Matheus el 28/12/2026 para Shorts y largos (`faceless-factory/pipeline/voz.py`, ya es la de `voice_job.yml`). Una toma completa por guion, pausa de 0.38 s entre tomas. No se cambia.
- **De donde salen los temas**: 1) los largos de `work/ready/` ya estan TODOS pasados a corto (28/12/2026); seguir con los `idea`. Como se hacia: id nuevo con `c` al final, guion recortado, se reusan los modelos ya hechos con `con(w, ...)` y se hacen de nuevo solo la primera toma y el bucle; al quedar listo se borra el `work/ready` del largo, que pasa a `rejected`. 2) temas con `status: "idea"` de la cola: escribir el guion con fuentes reales y pasarlos a `pending`. 3) los `nf*` `pending`, reescritos en corto.
- **Pasar un largo a corto, rapido**: `con(w, palabra=segundo)` ya vive en `parts.py`; ejemplos `cr20c.py` y `cr12c.py`. Si la escena quedo muy corta para su movimiento, pasarle un `T` mayor al modelo (`L.e9(S, 4.8, ...)` en cr12c). En la cola el corto lleva `status: "idea"` mientras se hace y `pending` solo cuando ya tiene su `work/ready`.
- `order` en `work/ready`: los cortos llevan 1-20 y salen antes que los largos (21 en adelante).

## Pasos
0. `pip install --break-system-packages -r engine3d/requirements.txt` (bpy 5.3, Python 3.13), ffmpeg. Clonar faceless-render y faceless-factory.
1. **Tema**: el siguiente `pending` de `faceless-factory/work/topics_queue.json` que no esté en `work/ready/`. Leer `work/scripts/<id>.json`.
   Revisar cada frase contra `facts`: si algo es falso, viejo o no se entiende, corregirlo (con fuente nueva en `facts`). Los de dinero (`finance_dataset`) suelen no responder a su título: reescribirlos como `factual_verified` con datos de `pipeline/data/` (ejemplo: seed13). Nada inventado.
2. **Plan**: `work/shots3d/<id>.json` (copiar uno): `mod`, pregunta final, una escena `e0..eN` por frase y al final `bucle` (sin `fin`). Commit y push a `main` de la fábrica.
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
- Franja de subtitulos: arriba, entre 14 y 20 % del alto. Nada debe cruzarla despacio ni pararse ahi (en seed14 los bloques caian por delante; ver `c8` de `seed14c.py`: aparecen creciendo desde cerca).
- Al reusar escenas con cosas que caen (`1.6`-`2.6` de altura), cambiar la caida por una corta que nace creciendo (0.28-0.42): ver `c2` y `c6` de `nf27c.py` y `c5` de `nf25c.py`. Piezas nuevas: `tienda` (nf25c), `chicles` (nf27c).
- Piezas nuevas (29/12): `Cuerpo` (persona de caricatura articulada: `J` articulaciones, `infla(k)`, `ojos(k)`, `flota(t)`, `traje=True`, `largo=True`; de pie, el piso queda 1.15 x escala abajo de su origen), `capsula`, `grieta`, `gauge(izq=True)` (el 0 a la izquierda). En `videos/qp01.py`: `Brazo` (mano que se hincha), `camara` (camara de vacio), boca, pulmones. En `videos/qp02.py`: `suelo` (rebanada redonda del planeta), `bloque`, `Agua` (mar que se va a los polos), `arbol`.
- Tema nuevo desde cero (qp01, qp02): guion de 104-109 palabras = 37-38 s con Fenrir. Antes de pedir la voz, dejar el guion definitivo: cada tema gasta 2-3 grabaciones de la cuota.
- Direccion del giro de la Tierra: visto desde el norte va contra las manecillas; en pantalla el este queda a la derecha (x negativa).
- Piezas nuevas (30/12): en `parts.py` `agarra(B, 'd'/'i', punto)` (la mano de un `Cuerpo` agarra un punto del mundo, dobla hombro y codo solos), `flecha(a, b, r, m)`, `elefante`. En `videos/qp03.py`: `puerta` (tapon de avion), `cabina_avion`, `suelo` (campo que corre; `pista=True` deja libre la pista), `avion_abierto`, `asiento`. En `videos/qp04.py`: `cabina` (elevador), `cubo` (pisos que pasan), `soga` (cable torcido), `flojo` (cable suelto), `polea` (cabina y contrapeso ligados), `torre`, `bombardero`.
- Personas dentro de una caja con techo: a escala 0.64-0.72 caben en `cabina`; con los brazos en alto o flotando se les tapa la cara, mirar siempre ese cuadro.
- Subtitulos: las palabras que aun no se dicen salen en gris. Sobre una pared clara (#dfe4ea) no se leen: detras de la franja de subtitulos usar siempre un fondo medio u oscuro (qp03, 30/12).
- Piezas nuevas (31/12): en `videos/qp05.py`: `Arena` (bloque de arena en corte, el frente deja ver las piernas), `granos` (material de arena), `campo` (granos sueltos), `hunde`/`patea`/`brazos` (persona que se hunde), `lado` (persona que se recuesta, vista de lado), `letrero`, `mata`. En `videos/qp06.py`: `dibujo` + `Hoja` (billete INVENTADO que se dobla y cambia de dibujo con una lampara que lo barre), `Maquina` (validador abierto con rodillos), `rodillo`, `arruga`, `palomita`.
- Dos cajas con caras en el mismo plano salen con manchas NEGRAS: separarlas 2 cm (qp06, 31/12).
- Billetes: siempre inventados y con la palabra MUESTRA; nunca copiar uno real.
- Piezas nuevas (1/1): en `videos/qp07.py`: `Trozo` (pedazo de billete con orilla rota entre dos fracciones; `corta(ua, ub)` mueve la rotura en vivo), `rasgo` (linea de rotura), `cruz` + `pop2`, `banco` (fachada con ventanilla), `sello`, `rollo` (cinta que rueda), `sobre`. En `videos/qp08.py`: `Mar` (mar en corte que deja libre el hueco del casco), `Casco` (barco partido: `abre(uc)` recoge el costado, `pone(x, z, a)`, `perfil`, `medio`), `carga`, `vapor4` (trasatlantico de 4 chimeneas), `Molde` (bola maciza que se vuelve tazon con el mismo volumen y calado calculado), `tanque`, `agua_mat`.
- Agua de frente (cara del corte): rugosa y sin `coat`; si brilla, las luces salen como rectangulos blancos (qp08).
- Cabeza de un `Cuerpo`: `cuello` con x positiva mira hacia ARRIBA, negativa hacia abajo.
- Cosas que caen una por una con conteo (sobres, fajos): el contador de piezas debe pasarse del total (total + lo que tarda en caer la ultima), si no la ultima se queda flotando (qp07, 1/1).
- Piezas nuevas (2/1): en `videos/qp09.py`: `Luz` (material que se prende y apaga con `pon(k)`; `surco=True` oscurece los surcos), `cerebro_zonas` (cerebro con surcos de verdad en 10 zonas que se apagan una por una), `Ojo` + `parpado` (ojo con iris, `abre(k)`, `mira(x, z)`), `Neurona` (`pulso([...])`), `camina` (paso de un `Cuerpo`), `sirena`. En `videos/qp10.py`: `Hoyo` (hoyo negro con anillo y disco de gas que gira), `anillo` (gas brillante con vetas), `borde` (orilla de un hoyo enorme), `astro` + `estira(k, a)` (astronauta que se hace fideo) + `cuelga` (fija la altura del casco para no tapar subtitulos), `cae`.
- `ball(..., n=6)` sin `low=True` ignora `n` y sale con pocas caras: para relieve fino usar `low=True, n=7`.
- Hacer transparente un `Cuerpo` deja ver las uniones de las piezas: para apagarlo, oscurecer el color y no bajar el alfa.
- Discos inclinados (`Hoyo`): `tilt` negativo para que la camara, que mira un poco desde arriba, vea la cara de arriba.
- NO usar `noise.noise_vector` de Blender: da valores distintos en cada proceso y la pieza cambia de forma entre trozos del render (los surcos del cerebro de qp09). Usar `ruido3` de `parts.py` o `noise.noise`. `saltos.py` no siempre lo marca: comparar la misma pieza a lo largo de la escena.
