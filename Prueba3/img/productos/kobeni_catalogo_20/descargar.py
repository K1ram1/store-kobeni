from pathlib import Path
from io import BytesIO
import json
import urllib.request
from PIL import Image, ImageOps
from concurrent.futures import ThreadPoolExecutor

BASE = Path(__file__).resolve().parent
DEST = BASE / 'img' / 'productos'
DEST.mkdir(parents=True, exist_ok=True)
PRODUCTOS = json.loads((BASE / 'productos.json').read_text(encoding='utf-8'))
SIZE = (500, 500)

def descargar(p):
    destino = DEST / p['archivo']
    if destino.exists():
        try:
            with Image.open(destino) as img:
                if img.format == 'WEBP' and img.size == SIZE:
                    img.verify()
                    return True, f"YA EXISTE: {destino.name}"
        except Exception:
            pass
    try:
        req = urllib.request.Request(p['imagen'], headers={'User-Agent': 'Mozilla/5.0', 'Referer': p['fuente'], 'Accept': 'image/webp,image/png,image/jpeg,image/*;q=0.8,*/*;q=0.5'})
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read(20_000_001)
        if len(raw) > 20_000_000:
            raise ValueError('Imagen demasiado grande')
        with Image.open(BytesIO(raw)) as im:
            im = ImageOps.exif_transpose(im).convert('RGBA')
            im = ImageOps.contain(im, SIZE, Image.Resampling.LANCZOS)
            fondo = Image.new('RGB', SIZE, 'white')
            fondo.paste(im, ((SIZE[0]-im.width)//2, (SIZE[1]-im.height)//2), im)
            fondo.save(destino, 'WEBP', quality=85, method=6)
        return True, f"OK: {destino.name} ({destino.stat().st_size/1024:.1f} KB)"
    except Exception as exc:
        return False, f"ERROR: {destino.name}: {exc} | Fuente: {p['fuente']}"

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        resultados = list(pool.map(descargar, PRODUCTOS))
    for ok, msg in resultados:
        print(msg)
    exitos = sum(ok for ok, msg in resultados)
    print(f'\n{exitos}/{len(PRODUCTOS)} imágenes listas en {DEST}')
    if exitos < len(PRODUCTOS):
        print('Si una tienda bloquea la descarga, abre su enlace en galeria.html y guarda la imagen manualmente. No se crean imágenes ficticias.')
