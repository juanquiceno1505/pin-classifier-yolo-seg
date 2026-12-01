"""Entrenamiento de YOLO26s-seg para clasificar pines por longitud (7 clases).

RECONSTRUCCION: el script original (Google Colab) se perdio. Este archivo repite la
configuracion registrada en configs/training_args_original.yaml y no se ha vuelto a
ejecutar de extremo a extremo.
"""
import argparse

from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser(description="Entrena YOLO26s-seg sobre el dataset de pines.")
    parser.add_argument("--data", required=True, help="Ruta al data.yaml (exportacion YOLO de Roboflow).")
    parser.add_argument("--model", default="yolo26s-seg.pt", help="Pesos iniciales.")
    parser.add_argument("--epochs", type=int, default=300)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default="0", help="GPU ('0') o 'cpu'.")
    args = parser.parse_args()

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        patience=100,
        seed=0,
        workers=8,
        device=args.device,
    )


if __name__ == "__main__":
    main()
