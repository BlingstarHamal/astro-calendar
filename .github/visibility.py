"""Estimate eclipse phases visible on land. Run only in the read-only calculation job."""
import base64
import gzip
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import shapefile
import shapely
from shapely.geometry import shape
from skyfield.api import Loader

import korea

NASA = 'https://eclipse.gsfc.nasa.gov/'
LAND = 'https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_map_units.zip'
RATIO = 0.99664719  # WGS84 polar / equatorial radius
CODES = {'KNX': 'KR', 'KNZ': 'KP', 'SOL': 'SO', 'CYN': 'CY', 'NJM': 'SJ',
         **dict.fromkeys('JQI DQI FQI HQI WQI MQI BQI LQI KQI'.split(), 'UM')}


def fetch(url, path, limit=20_000_000):
    subprocess.run(['curl', '--proto', '=https', '-fsSL', '--retry', '2', '--max-time', '30',
                    '--max-filesize', str(limit), url, '-o', str(path)], check=True)


def catalog(folder):
    events = {}
    for kind in ['solar', 'lunar']:
        html = (folder / (kind + '.html')).read_text()
        for line in re.sub('<[^>]*>', '', html).splitlines():
            if not re.match(r'^\s*\d{5}\s+20\d\d ', line):
                continue
            fields = line.split()
            td = datetime.strptime(' '.join(fields[1:5]), '%Y %b %d %H:%M:%S')
            delta = int(fields[5])
            local = td + timedelta(seconds=9*3600-delta)
            if 2023 <= local.year <= 2050:
                data = (f"SE{td:%Y%b%d}{fields[8][0]}beselm.html" if kind == 'solar' else
                        [float(v) for v in fields[13:16] if v != '-'])
                events[str(local.date())] = td, delta, data
    if len(events) != 125 or sum(isinstance(d, str) for _, _, d in events.values()) != 62:
        raise ValueError('NASA catalog incomplete')
    return events


def land_points(path):
    chunks, labels = [], []
    with shapefile.Reader(str(path)) as units:
        for item in units.iterShapeRecords():
            r = item.record
            code = CODES.get(r.GU_A3, r.ISO_A2_EH)
            if code in ('-99', 'XD'):
                continue  # unassigned areas
            land = shape(item.shape.__geo_interface__)
            # Preserve islands and sample the coasts, borders and interior separately.
            edge = land.simplify(.005).segmentize(.04 if code != 'KR' else .01)
            x, y, right, top = land.bounds
            xx, yy = np.meshgrid(np.arange(x, right, .5), np.arange(y, top, .5))
            inside = shapely.contains_xy(land, xx, yy)
            points = np.vstack([shapely.get_coordinates(edge),
                                shapely.get_coordinates(shapely.point_on_surface(shapely.get_parts(land))),
                                np.column_stack([xx[inside], yy[inside]])])
            chunks.append(points)
            labels.extend([code] * len(points))
    codes, index = np.unique(labels, return_inverse=True)
    if len(codes) < 249:
        raise ValueError('Incomplete map')
    lon, lat = np.radians(np.vstack(chunks).T)
    u = np.arctan(RATIO * np.tan(lat))
    return codes, index, lon, np.cos(u), RATIO * np.sin(u)


def elements(path):
    text = path.read_text()
    if re.sub(r'\s+', '', text.split('Polynomial Besselian Elements for:')[1])[:9] != path.name[2:11]:
        raise ValueError(path)
    delta = float(re.search(r'&Delta;T =\s+([\d.]+)', text)[1])
    f1, f2 = map(float, re.findall(r'Tan &#402;[12] = ([\d.]+)', text))
    rows = re.findall(r'^\s+[0-3] +([-0-9. ]+)$', text, re.M)
    a = np.zeros((4, 6))
    for i, size in enumerate([6, 6, 5, 2]):
        a[i, :size] = list(map(float, rows[i].split()))
    a[:, [2, 5]] = np.radians(a[:, [2, 5]])
    a[0, 5] -= np.radians(.00417807 * delta)

    origin = datetime.strptime(re.search(r'Elements for: +([0-9]+ [A-Za-z]+ +[0-9]+ +[0-9]+):', text)[1],
                               '%Y %b %d %H')
    return origin, delta, f1, f2, a


def solar(a, f1, f2, lon, c, s):
    def poly(i, t):
        return a[0,i] + t*(a[1,i] + t*(a[2,i] + t*a[3,i]))

    def plane(t):
        h, d = lon + poly(5, t), poly(2, t)
        cos_d, sin_d = np.cos(d), np.sin(d)
        xi, q = c*np.sin(h), c*np.cos(h)
        eta, z = s*cos_d - q*sin_d, s*sin_d + q*cos_d
        return poly(0,t)-xi, poly(1,t)-eta, z, q, xi, sin_d

    # Closest approach on the fundamental plane during the valid six-hour window.
    t = 0.
    for _ in range(5):
        x, y, z, q, xi, sin_d = plane(t)
        dx = a[1,0] + t*(2*a[2,0]+3*t*a[3,0]) - a[1,5]*q
        dy = a[1,1] + t*(2*a[2,1]+3*t*a[3,1]) - a[1,5]*xi*sin_d + (a[1,2]+2*t*a[2,2])*z
        t = np.clip(t - (x*dx+y*dy)/(dx*dx+dy*dy), -3, 3)

    def phase(t):
        x, y, z, *_ = plane(t)
        r2 = x*x + y*y
        outer, inner = poly(3,t)-z*f1, poly(4,t)-z*f2
        return np.where(z < 0, 0, np.where(r2 < inner*inner, np.where(inner < 0, 3, 2),
                                          r2 < outer*outer)).astype('uint8')

    result = phase(t)
    # The unconstrained maximum may be below the horizon. Check both daylight edges.
    nearby = (result == 0) & (np.abs(plane(t)[2]) < .65)
    lon, c, s = lon[nearby], c[nearby], s[nearby]
    for sign in (-1, 1):
        t = 0.
        for _ in range(3):
            angle = sign*np.arccos(np.clip(-s/c*np.tan(poly(2,t)), -1, 1))
            t = ((angle-lon-a[0,5]+np.pi) % (2*np.pi)-np.pi)/a[1,5]
        t = np.clip(t - sign/3600, -3, 3)
        result[nearby] = np.maximum(result[nearby], phase(t))
    return result


def lunar(ts, eph, td, delta, durations, lon, c, s):
    # NASA TD phase lengths are centered on greatest eclipse. Include both endpoints.
    center = ts.tt(td.year, td.month, td.day, td.hour, td.minute, td.second)
    result = np.zeros(len(lon), dtype='uint8')
    x, y = c*np.cos(lon), c*np.sin(lon)
    for level, minutes in enumerate(durations, 1):
        times = center + np.linspace(-minutes/2, minutes/2, int(minutes/10)+2)/1440
        ra, dec, dist = eph['earth'].at(times).observe(eph['moon']).apparent().radec(epoch='date')
        h = np.radians(15*times.gast + .00417807*(times.delta_t-delta)) - ra.radians
        # Topocentric geometric horizon of the Moon's center, no refraction.
        sin_lat = s/RATIO**2
        for angle, d, km in zip(h, dec.radians, dist.km):
            above = ((x*np.cos(angle) - y*np.sin(angle))*np.cos(d) + sin_lat*np.sin(d)) > 6378.137/km
            result[above] = level
    return result


def calculate(folder, events):
    codes, index, *points = land_points(folder / 'units.zip')
    # Use only the packaged DE421. The NASA catalogs supply ΔT, not finals2000A.
    loader = Loader(str(files('skyfield_data') / 'data'))
    ts, eph = loader.timescale(builtin=True), loader('de421.bsp')
    print(len(codes), 'regions,', len(index), 'land samples', flush=True)
    data, local = {}, {}
    for date, (td, delta, source) in sorted(events.items()):
        if isinstance(source, str):
            origin, dt, f1, f2, a = elements(folder / source)
            local[date] = korea.sun_elements(date, origin, dt, f1, f2, a)
            levels = solar(a, f1, f2, *points)
            names = ('partial', 'annular', 'total')
        else:
            local[date] = korea.moon_elements(ts, eph, td, delta, source)
            levels = lunar(ts, eph, td, delta, source, *points)
            names = ('penumbral', 'partial', 'total')
        best = np.zeros(len(codes), dtype='uint8')
        np.maximum.at(best, index, levels)
        data[date] = {name: codes[best == i].tolist() for i, name in enumerate(names, 1) if i in best}
    return data, local


def refresh(folder):
    fetch(NASA+'SEcat5/SE2001-2100.html', folder/'solar.html')
    fetch(NASA+'LEcat5/LE2001-2100.html', folder/'lunar.html')
    fetch(LAND, folder/'units.zip')
    events = catalog(folder)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda name: fetch(NASA+'SEbeselm/SEbeselm2001/'+name, folder/name),
                      (s for _, _, s in events.values() if isinstance(s, str))))
    domestic = korea.latest_map(folder, fetch)
    data, domestic['events'] = calculate(folder, events)
    return data, domestic


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        data, domestic = refresh(Path(tmp))
    # Limit each value to less than Linux's single-environment-variable limit.
    raw = json.dumps(domestic, separators=(',', ':'), ensure_ascii=False).encode()
    encoded = base64.b64encode(gzip.compress(raw, mtime=0)).decode()
    if len(encoded) > 240000:
        raise ValueError('Domestic map too large')
    with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
        print('korea1=' + encoded[:120000], file=out)
        print('korea2=' + encoded[120000:], file=out)
        print('visibility=' + json.dumps(data, separators=(',', ':')), file=out)
