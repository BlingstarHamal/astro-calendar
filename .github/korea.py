"""Prepare a compact land map and time-dependent elements for local eclipse calculations."""
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np
import shapely
from shapely.geometry import shape


def districts(path):
    # SGIS via vuski/admdongkor, WGS84. Keep common edges when reducing the paths.
    groups = defaultdict(list)
    for feature in json.loads(path.read_bytes())['features']:
        props = feature['properties']
        groups[props['sidonm'], props['sggnm']].append(shape(feature['geometry']))
    boundaries = [shapely.union_all(parts, grid_size=.00001) for parts in groups.values()]
    reduced = shapely.coverage_simplify(boundaries, .004)
    result = []
    for (province, district), land, full in zip(groups, reduced, boundaries):
        # The annular belt crosses Dokdo. Keep its two main islands at higher precision.
        if district == '울릉군':
            land = full.simplify(.00015)
        # Integer screen coordinates, 0.001° latitude per unit with 0.8 longitude scale.
        parts = sorted(shapely.get_parts(land), key=lambda part: -part.area)
        pt = parts[0].representative_point()
        rings = []
        for part in parts:
            if part.area < .000004 and rings and part.bounds[0] < 131.8:
                continue
            for edge in [part.exterior, *part.interiors]:
                xy = [(round((x-124)*800), round((39-y)*1000)) for x, y in edge.coords[:-1]]
                if part.bounds[0] > 131.8:
                    xy = [(round((x-124)*800, 2), round((39-y)*1000, 2)) for x,y in edge.coords[:-1]]
                if len(set(xy)) >= 3:
                    rings.append('M' + ' '.join(f'{x},{y}' for x, y in xy) + 'Z')
        result.append([province, district, round(pt.x, 5), round(pt.y, 5), ''.join(rings)])
    return result


def latest_map(folder, fetch):
    base = 'https://api.github.com/repos/vuski/admdongkor/contents/'
    fetch(base, folder/'versions.json')
    version = max(row['name'][3:] for row in json.loads((folder/'versions.json').read_bytes())
                  if re.fullmatch('ver20[0-9]{6}', row['name']))
    url = f'https://raw.githubusercontent.com/vuski/admdongkor/HEAD/ver{version}/HangJeongDong_ver{version}.geojson'
    fetch(url, folder/'kr.geojson', limit=65_000_000)
    return {'version': version, 'regions': districts(folder/'kr.geojson')}


def moon_elements(ts, eph, td, delta, durations):
    # Smooth geocentric hour angle, declination and parallax over both adjoining nights.
    center = ts.tt(td.year, td.month, td.day, td.hour, td.minute, td.second)
    hours = np.arange(-24, 24.1, .5)
    times = center + hours / 24
    ra, dec, dist = eph['earth'].at(times).observe(eph['moon']).apparent().radec(epoch='date')
    angle = np.radians(15*times.gast + .00417807*(times.delta_t-delta)) - ra.radians
    curves = [np.unwrap(angle), dec.radians, 6378.137/dist.km]
    coefficients = np.polynomial.polynomial.polyfit(hours/24, np.array(curves).T, 5).T
    local = td + timedelta(seconds=9*3600-delta)
    return {'peak': local.hour*3600 + local.minute*60 + local.second, 'minutes': durations,
            'curves': coefficients.round(11).tolist()}


def sun_elements(date, origin, delta, f1, f2, a):
    # The Besselian polynomial epoch is TT. Measure seconds from the catalog's KST midnight.
    zero = origin + timedelta(seconds=9*3600-delta)
    seconds = (zero - datetime.fromisoformat(date)).total_seconds()
    # NASA prints 00:00 with the previous TT date for peaks just before midnight.
    if seconds < -43200:
        seconds += 86400
    return {'zero': seconds, 'cones': [f1, f2], 'curves': a.T.round(12).tolist()}
