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

Los pesos de [`../weights/best.pt`](../weights/best.pt) y las métricas del README principal vienen de una **versión anterior** del dataset (exportada el 24 de mayo de 2026: 1 396 imágenes sin aumentos, con nombres de clase `5.1`, `5.6`…). Esa versión no se incluye por tamaño (178 MB). Este dataset es una versión posterior, etiquetada y con división `train` / `valid` / `test`, y **no se usó** para los resultados reportados.

## Licencia y créditos

Dataset creado por el equipo ProPin Systems (ITM, Medellín, 2026), publicado bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Si lo usas, cita este repositorio.
