"""Mesurer la précision sur de vraies photos dont on connaît le taux de gras.

Mettre les photos dans evaluation/ (jamais commité) avec evaluation/photos.csv :
photo,sex,age,height_cm,weight_kg,waist_cm,body_fat_pct
paul.jpg,male,24,180,82,86,19

python -m scripts.evaluate     (chaque photo = un appel à l'IA configurée dans .env)
"""
import asyncio
import csv
import mimetypes
from pathlib import Path

from starlette.datastructures import Headers, UploadFile

from app.services.analysis_service import read_photo
from app.services.body_math import BodyStats, combine
from app.utils.image import validate_and_encode_image

FOLDER = Path("evaluation")


async def main() -> None:
    visual_errors, final_errors, in_range = [], [], 0
    with open(FOLDER / "photos.csv") as f:
        rows = list(csv.DictReader(f))
    print(f"{'photo':24}{'réel':>7}{'photo':>7}{'final':>7}{'écart':>7}")
    for row in rows:
        stats = BodyStats(row["sex"], int(row["age"]), float(row["height_cm"]), float(row["weight_kg"]),
                          float(row["waist_cm"]) if row["waist_cm"] else None)
        path = FOLDER / row["photo"]
        with open(path, "rb") as image:
            upload = UploadFile(image, headers=Headers({"content-type": mimetypes.guess_type(path)[0] or ""}))
            encoded = await validate_and_encode_image(upload, 20 * 1024 * 1024)
        try:
            reading = await read_photo(*encoded, stats, "fr")
        except Exception as exc:
            print(f"{row['photo']:24}échec : {getattr(exc, 'detail', exc)}")
            continue
        truth = float(row["body_fat_pct"])
        final = combine(reading.body_fat_pct, reading.photo_confidence, reading.muscular, stats)
        visual_errors.append(abs(reading.body_fat_pct - truth))
        final_errors.append(abs(final.value - truth))
        in_range += final.low <= truth <= final.high
        print(f"{row['photo']:24}{truth:7.1f}{reading.body_fat_pct:7.1f}{final.value:7.1f}{final.value - truth:+7.1f}")
    if final_errors:
        n = len(final_errors)
        print(f"\nErreur moyenne : photo seule {sum(visual_errors) / n:.1f} pts, final {sum(final_errors) / n:.1f} pts")
        print(f"Vrai taux dans la fourchette : {in_range}/{n}")


if __name__ == "__main__":
    asyncio.run(main())
