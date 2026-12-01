# Dataset de pines (segmentación, 7 clases)

Archivo: [`pines_v1_yolo_seg.zip`](pines_v1_yolo_seg.zip) (23 MB). Exportación de Roboflow en formato YOLO con máscaras de segmentación (polígonos), lista para entrenar con Ultralytics.

## Contenido

| Dato | Valor |
|---|---|
| Exportación | 31 de mayo de 2026 |
| Imágenes | 843 (640 × 640 px) |
| Clases | 7: `5-1`, `5-6`, `6-1`, `6-6`, `7-1`, `7-6`, `8-1` (longitud del pin: 5.1, 5.6 … 8.1 mm) |
| Anotaciones | 849 instancias (polígonos): 120 / 120 / 120 / 123 / 120 / 120 / 126 por clase |

**División:** `train` 738 imágenes, `valid` 70 y `test` 35. Corresponden a 351 capturas originales (246 / 70 / 35); las de `train` se multiplicaron por 3 con aumentos.

**Preprocesamiento:** orientación automática y reescalado a 640 × 640 (relleno con recorte central).
**Aumentos (solo `train`):** volteo vertical con 50 % de probabilidad, rotación aleatoria de −7° a +7°, brillo de −13 % a +13 % y desenfoque gaussiano de 0 a 1.1 px.

## Uso

```bash
unzip pines_v1_yolo_seg.zip -d pines_v1
# pines_v1/data.yaml ya trae rutas relativas
```

Para entrenar, ver [`../src/train.py`](../src/train.py).

## Relación con el modelo publicado

Los pesos de [`../weights/best.pt`](../weights/best.pt) se entrenaron en Colab **antes** de esta versión del dataset (24 de mayo de 2026), y este dataset no se usó para entrenarlos. Evaluados sobre estas imágenes con [`../src/check_weights.py`](../src/check_weights.py), los pesos aciertan 3 de 35 imágenes de `test` y 3 de 70 de `valid`, cerca del azar (1 de 7 ≈ 14 %). Los detalles están en la sección "Verificación posterior" del [README principal](../README.md). El siguiente paso previsto es reentrenar con este dataset y evaluar en `test`.

## Licencia y créditos

Dataset creado por el equipo ProPin Systems (ITM, Medellín, 2026), publicado bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Si lo usas, cita este repositorio.
