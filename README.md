# Clasificación de pines milimétricos por visión artificial (YOLO26s-seg)

> **English summary.** Computer-vision part of a university mechatronics design project (team *ProPin Systems*): a machine that sorts and counts the small brass pins used in lock cylinders by length (7 classes, 5.1–8.1 mm). The repository contains an early YOLO26s-seg training run (PyTorch / Ultralytics), a later labeled segmentation dataset (843 images, 7 classes), the mechanical design documentation (CAD, camera-mounting geometry, calculations) and a script that checks weights image by image. **Important:** the published weights reach mAP50 ≈ 0.99 on their own internal validation split, but they do **not** generalize to the later labeled datasets (47 % image-level accuracy on the 1,396-image export, ≈ 4–9 % on the v1 valid/test splits). See [Verificación posterior](#verificación-posterior-importante). A physical prototype was built; the original control code was lost, so it is **not** included.

## Contexto

Proyecto del curso de Diseño de Ingeniería (ITM, Medellín, 2026), desarrollado por el equipo **ProPin Systems**. El problema: en la fabricación de cilindros de cerraduras, la clasificación y el conteo de los pines se hace sobre todo a mano. Se diseñó un dispositivo automático para clasificarlos por longitud.

- **Objeto a clasificar:** pines de latón/acero inoxidable, diámetro 3 mm ± 0.05, con punta cónica.
- **Clases del modelo:** 7 longitudes — `5.1`, `5.6`, `6.1`, `6.6`, `7.1`, `7.6` y `8.1` mm.
- **Meta de diseño:** 50 pines por minuto.
- **Reto técnico:** las clases difieren solo 0.5 mm y la cámara (Pixy2) es de baja resolución.

**Mi aporte (Juan Pablo Muñoz):** dataset propio y entrenamiento/evaluación del modelo de visión, participación en el diseño CAD y en las memorias de cálculo del mecanismo, y montaje del prototipo físico.

## Resultados del entrenamiento (validación interna)

Modelo: **YOLO26s-seg** (segmentación de instancias, Ultralytics sobre PyTorch), entrenado en Google Colab con GPU.

| Parámetro | Valor |
|---|---|
| Pesos iniciales | `yolo26s-seg.pt` |
| Épocas / tamaño de imagen / batch | 300 / 640 px / 16 |
| Semilla | 0 |
| Tiempo de entrenamiento | ~3.3 h (11 956 s) |
| Imágenes de entrenamiento | ≈ 979 (≈ 140 instancias por clase, ver `results/labels.jpg`) |

Métricas de la validación **interna** de esa corrida (ver `results/results.csv`):

| Momento | Precisión | Recall | mAP50 | mAP50-95 (caja) | mAP50-95 (máscara) |
|---|---|---|---|---|---|
| Última época (300) | 0.997 | 0.976 | 0.993 | 0.963 | 0.936 |
| Mejor época por mAP50-95 de máscara (216) | 0.986 | 0.991 | 0.995 | 0.950 | 0.948 |

Dentro de esa validación la matriz de confusión no muestra confusiones entre las 7 clases (diagonal en 1.00); el único error visible son falsos positivos sobre el fondo, que el modelo asigna a `7.6` y `8.1`.

![Matriz de confusión normalizada](results/confusion_matrix_normalized.png)

![Predicciones en validación](results/val_batch0_pred.jpg)

Más curvas (`results.png`, PR, F1) en [`results/`](results/). **Estas métricas describen solo esa validación interna; ver la siguiente sección.**

## Verificación posterior (importante)

Al probar los scripts de este repositorio comprobé los pesos `weights/best.pt` contra los datasets etiquetados que se conservan, con [`src/check_weights.py`](src/check_weights.py) (una clase por imagen, mejor detección por imagen, umbral de confianza 0.25, CPU):

| Conjunto | Imágenes | Aciertos por imagen |
|---|---|---|
| Exportación de Roboflow del 24 de mayo (todas las imágenes) | 1 396 | 655 (47 %) |
| Dataset v1, split `valid` | 70 | 3 (4 %) |
| Dataset v1, split `test` | 35 | 3 (9 %) |

En la exportación del 24 de mayo, por clase: `5.1` 200/200, `5.6` 194/198, `8.1` 195/200, pero `6.1` 0/198, `6.6` 0/200, `7.1` 33/200 y `7.6` 33/200; las clases intermedias se confunden con `5.1` y `5.6`. En el dataset v1 el acierto queda cerca del azar (1 de 7 ≈ 14 %).

**Lo que sé y lo que no:**

- Las métricas de ≈ 0.99 son reales, pero solo de la validación interna de esa corrida; **no** describen el rendimiento sobre los datos posteriores.
- No conozco la causa con certeza. Pistas: el entrenamiento (24 de mayo, 14:18) es anterior a las exportaciones etiquetadas (24 de mayo en la tarde y 31 de mayo), así que probablemente los pesos son de una iteración anterior a la corrección del dataset; además el dataset v1 viene de capturas posteriores (30 de mayo) con otro fondo y recorte.
- Por eso **estos pesos no deben tomarse como el modelo final del proyecto.** El siguiente paso es reentrenar con el dataset v1 y evaluar en su split `test`.

## Datos

- **Dataset publicado:** [`dataset/pines_v1_yolo_seg.zip`](dataset/pines_v1_yolo_seg.zip), 843 imágenes etiquetadas con máscaras de segmentación en 7 clases, con división `train` / `valid` / `test` (detalles en [`dataset/README.md`](dataset/README.md)). Licencia CC BY 4.0.
- **Exportación del 24 de mayo (1 396 imágenes, sin aumentos):** hecha el mismo día del entrenamiento, pero después de él. No se incluye por tamaño (166 MB como ZIP) y su división en entrenamiento/validación no se conserva. Sus etiquetas no coinciden con lo que aprendieron los pesos publicados (ver arriba).
- **Muestras:** 2 imágenes por clase en [`samples/`](samples/), del split `test` del dataset v1. Son recortes de capturas del programa PixyMon y algunas incluyen las marcas que dibuja ese programa.

## Diseño del sistema

El flujo siguiente es el **diseño documentado** en la entrega final; se montó un prototipo físico, pero el código de control no se conserva. Las cajas discontinuas son parte del diseño, no verificadas aquí.

```mermaid
flowchart LR
    A["Imágenes de pines<br/>7 clases, 5.1 a 8.1 mm"] --> B["Roboflow<br/>anotación y exportación YOLO"]
    B --> C["Entrenamiento (Colab)<br/>YOLO26s-seg, Ultralytics / PyTorch"]
    C --> D["best.pt"]
    D --> E["Inferencia: segmentación + clase"]
    E --> F["Clase predicha (longitud en mm)"]

    T["Tolva vibratoria + riel"] -.-> BT["Banda transportadora TPU<br/>motor N20"]
    BT -.-> CAM["Cámara Pixy2, 60 FPS"]
    CAM -.-> E
    F -.-> AR["Arduino"]
    AR -.-> ACT["Servomotor / solenoide<br/>desvía el pin al contenedor"]

    classDef design stroke-dasharray: 5 5,stroke:#b45309;
    class T,BT,CAM,AR,ACT design;
```

Elementos de diseño (con sus memorias de cálculo en [`docs/calculos/`](docs/calculos/)): dispensador con compuerta accionada por servomotor MG90S, tolva vibratoria, banda de TPU con motor N20, captación con resortes e imán y cámara Pixy2 a 60 FPS con campo de visión vertical de 20 mm (≈ 48.8 píxeles/mm según el cálculo).

| | |
|---|---|
| ![Banda transportadora](docs/images/cad_banda_transportadora.png) | ![Tolva y caja](docs/images/cad_tolva_y_caja.png) |
| ![Tolva vibratoria](docs/images/cad_tolva_vibratoria.png) | ![Plato vibratorio](docs/images/cad_plato_vibratorio.png) |

Diagramas funcionales: [`caja negra`](docs/images/diagrama_caja_negra.jpeg) y [`flujo funcional`](docs/images/diagrama_flujo_funcional.jpeg). Figura de la presentación final con una medición del largo en píxeles sobre una captura de la Pixy2: [`medicion_largo_pixy2_ejemplo.png`](docs/images/medicion_largo_pixy2_ejemplo.png).

El modelo CAD de la selectora está en [`cad/SELECCIONADORA.stp`](cad/SELECCIONADORA.stp) (formato STEP) y la caja de la cámara en [`cad/Caja_PixyCam_V2_Inventor.zip`](cad/Caja_PixyCam_V2_Inventor.zip) (archivos nativos de Autodesk Inventor).

### Montaje de la cámara

Según la memoria de cálculo ([`docs/calculos/`](docs/calculos/)), la Pixy2 se monta **en vista cenital, a 90° del plano del pin**, para evitar error de paralaje en la longitud. Con un campo de visión de 20 mm (algo mayor que el pin más largo, 8.1 mm) y un ángulo de visión de la lente de ≈ 40°, la altura resulta **h = FOV / (2·tan 20°) ≈ 27.5 mm**. Con 976 píxeles verticales, eso da ≈ 48.8 px/mm, es decir ≈ 24 píxeles de diferencia entre dos clases separadas 0.5 mm.

![Esquema del montaje de la cámara](docs/images/pixy2_montaje_esquema.svg)

> La cámara quedó a esa distancia, muy cerca del pin, por la baja resolución de la Pixy2. Esa limitación es el reto central del proyecto: distinguir pines que difieren solo 0.5 mm con una cámara de resolución modesta.

## Estructura del repositorio

```
├── src/                 train.py, predict.py, check_weights.py
├── notebooks/           entrenar_v1_colab.ipynb (reentrenar y evaluar en Colab)
├── configs/             args originales del entrenamiento y data.yaml de ejemplo
├── results/             métricas, curvas, matrices de confusión, predicciones (corrida de Colab)
├── weights/best.pt      pesos de la corrida de Colab (ver "Verificación posterior")
├── dataset/             dataset etiquetado v1 (ZIP) y su README
├── samples/             2 imágenes por clase (split test del dataset v1)
├── docs/                diagramas, esquema de la cámara, imágenes CAD y memorias de cálculo (PDF)
└── cad/                 SELECCIONADORA.stp y caja de la cámara (Inventor)
```

## Cómo reproducir

Son scripts de Python: no se compilan, se ejecutan con `python`. Se necesita una versión de `ultralytics` que incluya YOLO26 y, para entrenar con ritmo razonable, una GPU. Para reentrenar con una GPU de Colab hay un cuaderno preparado ([abrir en Colab](https://colab.research.google.com/github/juanquiceno1505/pin-classifier-yolo-seg/blob/main/notebooks/entrenar_v1_colab.ipynb)); todavía no se ha ejecutado.

```bash
pip install -r requirements.txt

# Descomprime el dataset
unzip dataset/pines_v1_yolo_seg.zip -d pines_v1

# Inferencia con los pesos publicados
python src/predict.py --source samples/ --weights weights/best.pt

# Aciertos por imagen sobre un split etiquetado
python src/check_weights.py --weights weights/best.pt --split-dir pines_v1/test

# Entrenamiento (ver configs/training_args_original.yaml para la configuración original)
python src/train.py --data pines_v1/data.yaml
```

**Qué se probó:** `predict.py`, `check_weights.py` y `train.py` se ejecutaron con `ultralytics` 8.4.224 (Python 3.12, Windows, CPU). `train.py` completó 1 época sobre el dataset v1 en unos 12 minutos; no se repitió el entrenamiento completo de 300 épocas. `train.py` y `predict.py` son una **reconstrucción** hecha a partir de la configuración original: el script original de Colab se perdió.

## Limitaciones

- **Los pesos publicados no generalizan** a los datasets etiquetados posteriores (ver "Verificación posterior"). No hay en este repositorio un modelo evaluado de forma independiente.
- **División del entrenamiento original:** no se conserva la división en entrenamiento/validación de la corrida de Colab, así que no se puede reconstruir el tamaño exacto del conjunto de validación.
- **Sin código de control:** el código del prototipo (procesamiento en Python y control con Arduino) no se conserva.
- **Sin medición en milímetros en este repo:** el modelo clasifica por clase de longitud; no estima la longitud en mm.

## Equipo y créditos

Proyecto de equipo **ProPin Systems**: Juan Pablo Muñoz Quiceno, Cristian Andrés Duque Sotelo, David Gómez Giraldo y Nicolás Esteban Ceballos Benavides. Instituto Tecnológico Metropolitano (ITM), Medellín.

## Licencia

- **Código** (`src/`): MIT (ver [`LICENSE`](LICENSE)).
- **Dataset** (`dataset/`): CC BY 4.0.
- **Imágenes, documentos y archivos CAD:** pertenecen al equipo y se publican solo para consulta como parte de un portafolio.
