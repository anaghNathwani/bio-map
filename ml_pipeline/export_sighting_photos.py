"""Decode the photos embedded in Firestore `sightings` documents and save them as ordinary .jpg files.

A sighting's `photoURL` is not a web URL: it is `data:image/jpeg;base64,...` (the app embeds the compressed JPEG in the
document because Firebase Storage needs a billing account). This script reads those fields with the Admin SDK and writes
<out>/<sightingId>.jpg, plus index.csv (id, species, date, pixel size, bytes).

    python export_sighting_photos.py --service-account ../firebase-service-account.json --out ~/Desktop/biomap_photos
    python export_sighting_photos.py ... --limit 5          # try a few first
"""
import argparse, base64, csv, os, struct

import firestore_client


def jpeg_size(b):
    """(width, height) from the JPEG's start-of-frame marker, without needing Pillow."""
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            i += 1; continue
        m = b[i + 1]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9]); return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--service-account"); ap.add_argument("--out", required=True); ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    firestore_client.init_app(a.service_account)
    db = firestore_client.get_firestore() if hasattr(firestore_client, "get_firestore") else firestore_client.firestore.client()
    out = os.path.expanduser(a.out); os.makedirs(out, exist_ok=True)
    rows = []
    for doc in db.collection("sightings").stream():
        d = doc.to_dict(); uri = d.get("photoURL") or ""
        if not uri.startswith("data:image"):
            continue
        raw = base64.b64decode(uri.split(",", 1)[1])
        with open(os.path.join(out, f"{doc.id}.jpg"), "wb") as f:
            f.write(raw)
        w, h = jpeg_size(raw)
        rows.append([doc.id, d.get("aiSpeciesSuggestion") or d.get("aiSpecies") or "", d.get("createdAt") or d.get("timestamp") or "",
                     w, h, len(raw)])
        if a.limit and len(rows) >= a.limit:
            break
    with open(os.path.join(out, "index.csv"), "w", newline="") as f:
        csv.writer(f).writerow(["id", "species", "date", "width", "height", "bytes"]); csv.writer(f).writerows(rows)
    print(f"wrote {len(rows)} photos to {out}")


if __name__ == "__main__":
    main()
