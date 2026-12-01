# Clasificación de pines milimétricos por visión artificial (YOLO26s-seg)

> **English summary.** Computer-vision part of a university mechatronics design project (team *ProPin Systems*): a machine that sorts and counts the small brass pins used in lock cylinders by length (7 classes, 5.1–8.1 mm). This repository contains the trained YOLO26s-seg instance-segmentation model (PyTorch / Ultralytics), its training results, sample images, and the mechanical design documentation (CAD, calculations). A physical prototype was built; the original control code was lost, so it is **not** included.

## Contexto

Proyecto del curso de Diseño de Ingeniería (ITM, Medellín, 2026), desarrollado por el equipo **ProPin Systems**. El problema: en la fabricación de cilindros de cerraduras, la clasificación y el conteo de los pines se hace sobre todo a mano. Se diseñó un dispositivo automático para clasificarlos por longitud.

- **Objeto a clasificar:** pines de latón/acero inoxidable, diámetro 3 mm ± 0.05, con punta cónica.
- **Clases del modelo:** 7 longitudes — `5.1`, `5.6`, `6.1`, `6.6`, `7.1`, `7.6` y `8.1` mm.
- **Meta de diseño:** 50 pines por minuto.

**Mi aporte (Juan Pablo Muñoz):** dataset propio y entrenamiento/evaluación del modelo de visión, participación en el diseño CAD y en las memorias de cálculo del mecanismo, y montaje del prototipo físico.

## Resultados del modelo

Modelo: **YOLO26s-seg** (segmentación de instancias, Ultralytics sobre PyTorch), entrenado en Google Colab con GPU.

| Parámetro | Valor |
|---|---|
| Pesos iniciales | `yolo26s-seg.pt` |
| Épocas / tamaño de imagen / batch | 300 / 640 px / 16 |
| Semilla | 0 |
| Tiempo de entrenamiento | ~3.3 h (11 956 s) |

Métricas en el conjunto de validación (ver `results/results.csv`):

| Momento | Precisión | Recall | mAP50 | mAP50-95 (caja) | mAP50-95 (máscara) |
|---|---|---|---|---|---|
| Última época (300) | 0.997 | 0.976 | 0.993 | 0.963 | 0.936 |
| Mejor época por mAP50-95 de máscara (216) | 0.986 | 0.991 | 0.995 | 0.950 | 0.948 |

La matriz de confusión normalizada no muestra confusiones entre las 7 clases (diagonal en 1.00). El único error visible son falsos positivos sobre el fondo, que el modelo asigna a `7.6` y `8.1`.

![Matriz de confusión normalizada](results/confusion_matrix_normalized.png)

![Predicciones en validación](results/val_batch0_pred.jpg)

Más curvas (`results.png`, PR, F1) en [`results/`](results/).

## Datos

- **Entrenamiento:** exportación de Roboflow (24 de mayo de 2026) con **1 396 imágenes**, formato YOLO, sin preprocesamiento ni aumentos en la exportación. La ruta y los nombres de clase del registro de entrenamiento corresponden a esa versión.
- **Capturas posteriores corregidas:** el proyecto tiene además un conjunto de 701 capturas (351 + 350) tomadas después del entrenamiento reportado. No se usó en los resultados de arriba.
- **En este repositorio:** solo 2 imágenes de muestra por clase en [`samples/`](samples/). El dataset completo no se publica (proyecto privado en Roboflow).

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

El modelo CAD de la selectora está en [`cad/SELECCIONADORA.stp`](cad/SELECCIONADORA.stp) (formato STEP).

## Estructura del repositorio

```
├── src/                 train.py, predict.py (reconstruidos, ver más abajo)
├── configs/             args originales del entrenamiento y data.yaml de ejemplo
├── results/             métricas, curvas, matrices de confusión, predicciones
├── weights/best.pt      pesos entrenados (YOLO26s-seg)
├── samples/             2 imágenes por clase
├── docs/                diagramas, imágenes CAD y memorias de cálculo (PDF)
└── cad/                 SELECCIONADORA.stp
```

## Cómo reproducir

Se necesita una versión de `ultralytics` que incluya YOLO26 y, para entrenar, una GPU.

```bash
pip install -r requirements.txt

# Inferencia con los pesos entrenados
python src/predict.py --source samples/ --weights weights/best.pt

# Entrenamiento (requiere tu propio dataset en formato YOLO; ver configs/data.example.yaml)
python src/train.py --data ruta/a/data.yaml
```

> **Aviso:** `src/train.py` y `src/predict.py` son una **reconstrucción** hecha a partir de la configuración original (`configs/training_args_original.yaml`). El script original se perdió y estos archivos no se han vuelto a ejecutar de extremo a extremo; úsalos como referencia de la configuración, no como pipeline verificado.

## Limitaciones

- **Posible sobreestimación:** las capturas se tomaron en intervalos cortos, con el mismo montaje e iluminación, y el entrenamiento se hizo con `augment: false` (ver `configs/training_args_original.yaml`). Las imágenes de entrenamiento y validación pueden ser casi idénticas, así que las métricas de ≈ 0.99 probablemente son optimistas frente a condiciones nuevas.
- **División del dataset:** la exportación de Roboflow que se conserva solo contiene la carpeta de entrenamiento (1 396 imágenes), por lo que no se puede reconstruir el tamaño exacto del conjunto de validación.
- **Sin código de control:** el código del prototipo (procesamiento en Python y control con Arduino) no se conserva.
- **Sin medición en milímetros en este repo:** el modelo clasifica por clase de longitud; no estima la longitud en mm.

## Equipo y créditos

Proyecto de equipo **ProPin Systems**: Juan Pablo Muñoz Quiceno, Cristian Andrés Duque Sotelo, David Gómez Giraldo y Nicolás Esteban Ceballos Benavides. Instituto Tecnológico Metropolitano (ITM), Medellín.

## Licencia

El código de `src/` se distribuye bajo licencia MIT (ver [`LICENSE`](LICENSE)). Las imágenes, documentos y archivos CAD pertenecen al equipo y se publican solo para consulta como parte de un portafolio.
