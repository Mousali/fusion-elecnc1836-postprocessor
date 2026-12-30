"""Supply design metadata missing from the ELECNC1836 post input."""
import json
import os
from pathlib import Path
import re
import time

import adsk.cam
import adsk.core
import adsk.fusion

POSTS = ('Centroid_Mill_CNC_VOX_ELECNC1836.cps', 'CNC_VOX_ELECNC1836_V7_TEST.cps')
CACHE = 'CNCVOX1836Header.json'
_hooks = []
_cache = None


def _target(cam):
    # The Post Process dialogue opens before the user picks a local override.
    # The setup may still point to the production post, with no saved NC program.
    for setup in cam.setups:
        machine = setup.machine
        if not machine:
            continue
        if (machine.model or '').strip().upper() == 'ELECNC1836':
            return True
        if machine.hasPost and machine.postURL and machine.postURL.toString().split('/')[-1] in POSTS:
            return True
    for program in cam.ncPrograms:
        post = program.parameters.itemByName('nc_program_post')
        if post and str(post.value.value).replace('\\', '/').split('/')[-1] in POSTS:
            return True
    return False


def _order(p):
    # Favourites first, other named parameters next, then automatic dimensions
    # in Fusion order so d10 is not grouped between d1 and d2.
    if p.isFavorite:
        return (0, p.name.casefold())
    if re.fullmatch(r'd\d+(?:_\d+)*', p.name):
        return (2, '')
    return (1, p.name.casefold())


def _value(p, units):
    if p.unit == 'Text':
        return p.textValue
    if not p.unit:
        return format(p.value, '.12g')
    # Fusion stores internal lengths in cm and angles in radians.
    value = units.formatValue(p.value, p.unit, 8, True)
    return re.sub(r'^([-+]?\d+)([.,]\d+)', lambda m: m[1] + m[2].rstrip('0').rstrip('.,'), value)


def _refresh():
    global _cache
    app = adsk.core.Application.get()
    doc = app.activeDocument
    if not doc:
        return
    cam = adsk.cam.CAM.cast(doc.products.itemByProductType('CAMProductType'))
    if not cam or not _target(cam):
        return
    design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    if not design:
        return
    path = Path(cam.personalPostFolder) / CACHE
    _cache = path
    path.unlink(missing_ok=True)
    data = doc.dataFile if doc.isSaved else None
    rows = []
    units = design.unitsManager
    for param in sorted(design.allParameters, key=_order):
        try:
            value = _value(param, units)
        except (RuntimeError, ValueError, AttributeError):
            value = 'expression: ' + param.expression
        rows.append([param.name, value])
    snapshot = {
        'document': doc.creationId,
        'id': data.id if data else '',
        'version': data.versionId if data else '',
        'folder': data.parentFolder.name if data and data.parentFolder else 'Unfiled',
        'rows': rows,
        'created': int(time.time())
    }
    # Publish only complete snapshots. The post also verifies the document and version.
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(snapshot, ensure_ascii=True) + '\n', encoding='ascii')
    os.replace(temp, path)


def _update():
    try:
        _refresh()
    except Exception as exc:
        adsk.core.Application.get().log('ELECNC1836 header refresh failed: ' + str(exc))


class _Command(adsk.core.ApplicationCommandEventHandler):
    def notify(self, args):
        if args.commandId in ('IronPostProcess', 'IronNcProgram', 'IronEditNcProgram', 'IronPostNcProgram'):
            _update()


class _Document(adsk.core.DocumentEventHandler):
    def notify(self, args):
        _update()


def run(context):
    if _hooks:
        return
    app = adsk.core.Application.get()
    for event, handler in [(app.userInterface.commandStarting, _Command()),
                           (app.documentActivated, _Document()), (app.documentSaved, _Document())]:
        if event.add(handler):
            _hooks.append((event, handler))
    _update()


def stop(context):
    for event, handler in _hooks:
        event.remove(handler)
    _hooks.clear()
    if _cache:
        _cache.unlink(missing_ok=True)
