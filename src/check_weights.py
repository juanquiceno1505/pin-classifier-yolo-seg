"""Comprobacion a nivel de imagen de unos pesos sobre un split YOLO etiquetado.

Supone una clase por imagen. Para cada imagen compara la clase de la etiqueta con la
deteccion de mayor confianza. No usa el validador de Ultralytics (mAP): solo cuenta
aciertos por imagen, y asi se puede reproducir facilmente.

Ejemplo:
    python src/check_weights.py --weights weights/best.pt --split-dir pines_v1/test
"""
import argparse
import collections
from pathlib import Path

from ultralytics import YOLO

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Aciertos por imagen sobre un split etiquetado.")
    parser.add_argument("--weights", default="weights/best.pt")
    parser.add_argument("--split-dir", required=True, help="Carpeta con images/ y labels/.")
    parser.add_argument("--conf", type=float, default=0.25, help="Umbral de confianza.")
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()

    model = YOLO(args.weights)
    split_dir = Path(args.split_dir)
    images = sorted(p for p in (split_dir / "images").iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)

    total = detected = correct = 0
    per_class = collections.defaultdict(lambda: [0, 0])  # clase -> [aciertos, total]
    confusion = collections.Counter()

    for image in images:
        label_file = split_dir / "labels" / (image.stem + ".txt")
        ids = {line.split()[0] for line in label_file.read_text().splitlines() if line.strip()}
        if len(ids) != 1:
            continue  # solo imagenes con una unica clase
        truth = int(next(iter(ids)))
        result = model.predict(source=str(image), conf=args.conf, imgsz=640, device=args.device, verbose=False)[0]
        total += 1
        per_class[truth][1] += 1
        if result.boxes is None or len(result.boxes) == 0:
            confusion[(truth, None)] += 1
            continue
        detected += 1
        predicted = int(result.boxes.cls[int(result.boxes.conf.argmax())])
        confusion[(truth, predicted)] += 1
        if predicted == truth:
            correct += 1
            per_class[truth][0] += 1

    if total == 0:
        print("No se encontraron imagenes con una unica clase.")
        return

    names = model.names
    print(f"Imagenes: {total} | con deteccion: {detected} | aciertos: {correct} ({correct / total:.1%})")
    print("Aciertos por clase (clase de la etiqueta):")
    for class_id, (ok, n) in sorted(per_class.items()):
        print(f"  {names.get(class_id, class_id)} mm: {ok}/{n}")
    print("Confusiones (etiqueta -> prediccion: cantidad):")
    for (truth, predicted), n in sorted(confusion.items(), key=lambda item: (item[0][0], str(item[0][1]))):
        if predicted == truth:
            continue
        label = "sin deteccion" if predicted is None else f"{names.get(predicted, predicted)} mm"
        print(f"  {names.get(truth, truth)} mm -> {label}: {n}")


if __name__ == "__main__":
    main()
