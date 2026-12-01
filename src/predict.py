"""Inferencia con los pesos entrenados: imprime la clase (longitud en mm) de cada pin.

RECONSTRUCCION: ver el aviso en README.md. No se ha vuelto a ejecutar de extremo a extremo.
"""
import argparse
from pathlib import Path

from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser(description="Clasifica pines en una imagen o carpeta.")
    parser.add_argument("--source", required=True, help="Imagen o carpeta de imagenes.")
    parser.add_argument("--weights", default="weights/best.pt")
    parser.add_argument("--conf", type=float, default=0.25, help="Umbral de confianza.")
    parser.add_argument("--out", default="runs/predict", help="Carpeta de salida con imagenes anotadas.")
    args = parser.parse_args()

    model = YOLO(args.weights)
    results = model.predict(
        source=args.source,
        conf=args.conf,
        imgsz=640,
        save=True,
        project=args.out,
        name="pred",
        exist_ok=True,
    )

    for result in results:
        name = Path(result.path).name
        if result.boxes is None or len(result.boxes) == 0:
            print(f"{name}: sin deteccion")
            continue
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            print(f"{name}: {result.names[class_id]} mm (confianza {confidence:.2f})")


if __name__ == "__main__":
    main()
