"""Conversión de PNG de diagnóstico ya transformados a sRGB."""


from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import ctypes
import json
import math
import os
from PIL import Image, ImageChops, ImageStat, features, __version__


def verify(path, pixels):
    with Image.open(path) as im:
        im.load()
        if im.format != 'PNG' or list(im.size) != pixels or im.convert('L').getextrema()[1] - im.convert('L').getextrema()[0] < 45:
            raise ValueError(f'PNG incorrecto {path}')


def sha(content):
    return sha256(content).hexdigest()


def review(source, row):
    verify(source, row['pixels'])
    if sha(source.read_bytes()) != row['sha256']:
        raise ValueError('Cambió el original '+source.name)
    with Image.open(source) as original:
        target = original.convert('RGB')
    target.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    target.info.clear()
    for quality in (92, 90, 88):
        stream = BytesIO()
        target.save(stream, format='WEBP', quality=quality, method=6)
        content = stream.getvalue()
        if len(content) <= 500*1024:
            break
    with Image.open(BytesIO(content)) as preview:
        preview.load()
        if preview.format != 'WEBP' or preview.size != target.size:
            raise ValueError('Formato o tamaño incorrecto')
        def rms(ref):
            return math.sqrt(sum(x*x for x in ImageStat.Stat(ImageChops.difference(ref, preview)).rms)/3)
        error = rms(target)
        if error > 6 or error >= rms(target.transpose(Image.Transpose.FLIP_TOP_BOTTOM)):
            raise ValueError('Orientación o diferencia de color fuera de tolerancia')
        if len(content) > 800*1024:
            raise ValueError('Revisar peso de '+source.name)
    return content, dict(sourceFile=row['file'], sourceSha256=row['sha256'],
                         previewSha256=sha(content), sourceWidth=row['pixels'][0], sourceHeight=row['pixels'][1],
                         previewWidth=target.width, previewHeight=target.height, sourceBytes=row['bytes'],
                         previewBytes=len(content), compressionRatio=round(row['bytes']/len(content), 4),
                         quality=quality, rmsRgb=round(error, 4),
                         **{k: row[k] for k in ('cameraId', 'scene', 'family', 'opticalAnchorUV')})


def gallery(manifest, images):
    captions = {'01-desktop': 'Escena 01 · tres cuartos delantero en escritorio',
                '01-mobile': 'Escena 01 · composición vertical del frontal',
                'left': 'Perfil izquierdo · caída del techo y proporciones',
                'front': 'Frontal · firma escalonada y tomas inferiores',
                'rear-quarter': 'Tres cuartos trasero · hombro y pilar C',
                'rear': 'Posterior · pilotos y anchura de vías',
                'top': 'Planta · estrechamiento de la cabina',
                '07-mobile': 'Escena 07 · retorno al automóvil en móvil'}
    lines = ['# REPU · Automóvil B en arcilla', '',
             f"**0.5.6-D.1 · {manifest['sourceVersion']} · {manifest['wheelbaseVariant']} · Pendiente de aprobación artística.**",
             '', 'Maqueta de cinco puertas a escala real. Revisar el paso del capó al parabrisas, '
             'la tensión de los hombros, los arcos y la lectura del escalón óptico sin emisión. '
             'Los grises separan volúmenes provisionales. Se mantienen pendientes el acabado de las uniones, '
             'los cristales de producción y la elección de batalla.', '',
             f"Blender {manifest['blenderVersion']} · Cycles · {manifest['renderDevice']} · {manifest['renderBackend']}. "
             'Diagnósticos de estudio fuera de la aplicación. Abrir cada imagen para ampliar.', '',
             '[Concepto](../references/automobile-B-concept.png) · [Vistas](../references/automobile-B-views.png) · '
             '[Diseño](../documentation/AUTOMOBILE-B-DESIGN.md) · [Proceso y evaluación](../scripts/README.md) · '
             '[Manifiesto](clay/manifest.json)', '']
    for name, label in captions.items():
        url = 'clay/'+images[name]['file']
        lines.extend(['## '+label, '', f'[![Automóvil B de arcilla. {label}]({url})]({url})', ''])
    lines.extend(['## Tamaños de revisión', '', '| Vista | PNG original | WebP | KiB WebP |', '|---|---:|---:|---:|'])
    for name, label in captions.items():
        i = images[name]
        lines.append(f"| {label} | {i['sourceWidth']} × {i['sourceHeight']} | "
                     f"{i['previewWidth']} × {i['previewHeight']} | {i['previewBytes']/1024:.1f} |")
    return ('\n'.join(lines)+'\n').encode()


def publish(asset, base, info, git, *, inspect_only=False):
    if not features.check('webp'):
        raise RuntimeError('Falta soporte WebP local')
    probe = BytesIO()
    Image.new('RGB', (3, 2), 'white').save(probe, 'WEBP')
    Image.open(probe).load()
    meta = {k: info[k] for k in ('schemaVersion', 'asset', 'phase', 'sourceVersion', 'generationDate',
                                 'sourceCommit', 'generatorHash', 'blenderVersion', 'wheelbaseVariant', 'renderEngine')}
    images, files = {}, {}
    for name in sorted(info['images']):
        row = info['images'][name]
        path = base/row['file']
        if path.resolve() != path or not path.is_relative_to(base) or '..' in path.parts:
            raise ValueError('Ruta de origen no válida')
        content, item = review(path, row)
        item['file'] = f'automobile-b-{name}.webp'
        files['clay/'+item['file']] = content
        images[name] = item
    total = sum(map(len, files.values()))
    if total > 6*1024**2:
        raise ValueError('Revisar peso del conjunto')
    meta.update(renderDevice=', '.join(sorted({i['device'] for i in info['images'].values()})),
                renderBackend=', '.join(sorted({i['backend'] for i in info['images'].values()})),
                previewFormat='WebP', encoder=f"Pillow {__version__}, libwebp {features.version('webp')}",
                totalPreviewBytes=total, imageCount=len(images), images=list(images.values()))
    files['clay/manifest.json'] = (json.dumps(meta, indent=2, ensure_ascii=False)+'\n').encode()
    files['README.md'] = gallery(meta, images)
    result = {k: dict(bytes=len(v), sha256=sha(v)) for k, v in files.items()}
    if inspect_only:
        return result
    if info.get('derivatives', result) != result:
        raise ValueError('Los derivados difieren de la entrega. Verificar versiones del codificador.')
    dest = asset/'previews'
    if dest.is_symlink() or any(p.is_symlink() for p in dest.rglob('*')):
        raise ValueError('Enlace inesperado en previews')
    if all((dest/k).is_file() and (dest/k).read_bytes() == v for k, v in files.items()):
        return result

    def check_clean():
        if git('status', '--porcelain', '--ignored', '--untracked-files=all', '--', 'previews'):
            raise ValueError('Hay cambios locales en previews. Se conservan.')
        if dest.exists() and {str(p.relative_to(dest)) for p in dest.rglob('*') if p.is_file()} != files.keys():
            raise ValueError('Inventario previo inesperado')

    check_clean()
    # Intercambio atómico de la carpeta completa en Fedora, incluso con galería previa.
    with TemporaryDirectory(dir=asset, prefix='.review-') as tmp:
        stage = Path(tmp)/'previews'
        (stage/'clay').mkdir(parents=True)
        for name, content in files.items():
            output = stage/name
            output.write_bytes(content)
            if sha(output.read_bytes()) != result[name]['sha256']:
                raise OSError(name)
        check_clean()
        if dest.exists():
            exchange = ctypes.CDLL(None, use_errno=True).renameat2
            if exchange(-100, os.fsencode(stage), -100, os.fsencode(dest), 2):
                raise OSError(ctypes.get_errno(), 'No se pudo intercambiar la galería')
        else:
            stage.rename(dest)
    return result

