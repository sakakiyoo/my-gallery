from pathlib import Path
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
SOURCE_DIR = BASE_DIR / 'images' / 'images_4K'
OUTPUT_DIR = BASE_DIR / 'images'
THUMB_DIR = BASE_DIR / 'thumbs'
TARGET_SIZE = (1920, 1080)
THUMB_SIZE = (480, 480)
EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp'}


def save_webp(img, path, quality):
    temp = path.with_suffix('.webp.tmp')
    try:
        img.save(temp, 'WEBP', quality=quality, method=4)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main():
    if not SOURCE_DIR.is_dir():
        print(f'ERROR: 元画像フォルダがありません: {SOURCE_DIR}')
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    sources = sorted(p for p in SOURCE_DIR.iterdir()
                     if p.is_file() and p.suffix.lower() in EXTENSIONS)
    created = skipped = errors = 0
    for source in sources:
        output = OUTPUT_DIR / f'{source.stem}.webp'
        thumb = THUMB_DIR / f'{source.stem}.webp'
        if output.exists() and thumb.exists():
            skipped += 1
            continue
        try:
            with Image.open(source) as original:
                img = ImageOps.exif_transpose(original)
                img = img.convert('RGBA' if 'A' in img.getbands() or 'transparency' in img.info else 'RGB')
                img.thumbnail(TARGET_SIZE, Image.Resampling.LANCZOS)
                if not output.exists():
                    save_webp(img, output, 85)
                    print(f'Created: images/{output.name} ({img.width}×{img.height})')
                if not thumb.exists():
                    img.thumbnail(THUMB_SIZE, Image.Resampling.LANCZOS)
                    save_webp(img, thumb, 65)
                    print(f'Created: thumbs/{thumb.name} ({img.width}×{img.height})')
            created += 1
        except Exception as e:
            errors += 1
            print(f'ERROR: {source.name}: {e}')
    print(f'新規作成・補完: {created}作品 / 既存スキップ: {skipped}作品 / エラー: {errors}作品')
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
