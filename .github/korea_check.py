"""Validate the public Korea map and eclipse elements in Django and before publishing."""
import re
from math import isfinite


COORD = r'[0-9]{1,4}(?:\.[0-9]{1,2})?'
RING = re.compile(rf'M{COORD},{COORD}(?: {COORD},{COORD}){{2,}}')


def number(value, low, high):
    return type(value) in (int, float) and low <= value <= high and isfinite(value)


def validate_korea(data, catalog):
    if not isinstance(data, dict) or set(data) != {'version', 'regions', 'events'}:
        raise ValueError('국내 자료 구조 오류')
    version, regions, events = data['version'], data['regions'], data['events']
    if not isinstance(version, str) or not re.fullmatch('20[0-9]{6}', version):
        raise ValueError('국내 경계 기준일 오류')
    if not isinstance(regions, list) or not 240 <= len(regions) <= 320:
        raise ValueError('시군구 누락')
    names = set()
    for province, district, lon, lat, path in regions:
        if not (all(isinstance(x, str) and re.fullmatch('[가-힣 ]{1,24}', x) for x in (province, district))
                and number(lon, 124, 132) and number(lat, 33, 39)
                and isinstance(path, str) and 12 <= len(path) < 60000 and path.endswith('Z')
                and all(RING.fullmatch(ring)
                        for ring in path[:-1].split('Z'))):
            raise ValueError('시군구 경계 오류')
        names.add((province, district))
    if len(names) != len(regions) or not {('강원특별자치도', '고성군'), ('경상북도', '울릉군')} <= names:
        raise ValueError('중복 또는 누락된 시군구')
    if not isinstance(events, dict) or events.keys() != catalog.keys():
        raise ValueError('국내 일월식 날짜 누락')
    for day, event in events.items():
        solar = catalog[day]['title'].endswith('일식')
        hours, minutes = map(int, catalog[day]['max_time'].split(':'))
        peak = 3600*hours + 60*minutes
        if not isinstance(event, dict):
            raise ValueError('국내 일월식 자료 오류')
        if solar:
            valid = (set(event) == {'zero', 'cones', 'curves'} and number(event['zero'], peak-2100, peak+2100)
                     and len(event['cones']) == 2 and all(number(x, .004, .005) for x in event['cones']))
        else:
            count = {'개기월식': 3, '부분월식': 2, '반영월식': 1}[catalog[day]['title']]
            valid = (set(event) == {'peak', 'minutes', 'curves'} and number(event['peak'], peak, peak+59)
                     and len(event['minutes']) == count and all(number(x, 0.01, 420) for x in event['minutes'])
                     and sorted(event['minutes'], reverse=True) == event['minutes'])
        rows, cols = (6, 4) if solar else (3, 6)
        if not (valid and isinstance(event['curves'], list) and len(event['curves']) == rows
                and all(isinstance(row, list) and len(row) == cols and all(number(x, -25, 25) for x in row)
                        for row in event['curves'])):
            raise ValueError(f'{day} 국내 일월식 계수 오류')
