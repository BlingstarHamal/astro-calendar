"""공개 달력의 공휴일·유성우·일월식 자료를 검증하고 교체한다."""

import base64
import gzip
import io
import json
import os
from datetime import date
from pathlib import Path
from korea_check import validate_korea
from meteors import validate as validate_meteors


def validate(previous, current):
    if not isinstance(current, dict):
        raise ValueError("공휴일 목록 오류")
    for key, name in current.items():
        day = date.fromisoformat(key)
        if key != day.isoformat() or not 2023 <= day.year <= 2050:
            raise ValueError("공휴일 날짜 범위 오류")
        if not isinstance(name, str) or not name.strip() or len(name) > 150 or not name.isprintable():
            raise ValueError("공휴일 이름 오류")

    for year in range(2023, 2051):
        for fixed in ("01-01", "03-01", "05-05", "06-06", "08-15", "10-03", "10-09", "12-25"):
            if f"{year}-{fixed}" not in current:
                raise ValueError(f"{year}-{fixed} 공휴일 누락")

    # 이미 한국 음력과 대조한 명절 날짜가 달라지면 자동 게시를 중단한다.
    for holiday in ("설날", "추석", "부처님오신날"):
        before = {k for k, v in previous.items() if holiday in v.split("; ")}
        after = {k for k, v in current.items() if holiday in v.split("; ")}
        if before != after or len(after) != 28:
            raise ValueError(f"{holiday} 음력 날짜 확인 필요")


def read_labels(html):
    marker = '<script id="calendarLabels" type="application/json">'
    if html.count(marker) != 1:
        raise ValueError("calendarLabels 위치 확인 필요")
    start = html.index(marker) + len(marker)
    end = html.index("</script>", start)
    return start, end, json.loads(html[start:end])


def check_regions(labels, visibility):
    old = labels["visibility"]
    if visibility.keys() != old.keys() or len(visibility) != 125:
        raise ValueError("일월식 날짜 누락")
    known = {c for groups in old.values() for codes in groups.values() for c in codes}
    for day, groups in visibility.items():
        title = labels["eclipses"][day]["title"]
        allowed = {"total": "개기" in title, "annular": "금환" in title,
                   "partial": "반영" not in title, "penumbral": "월식" in title}
        seen = set()
        for phase, codes in groups.items():
            if not (allowed.get(phase) and isinstance(codes, list) and codes
                    and set(codes) <= known and seen.isdisjoint(codes) and len(set(codes)) == len(codes)):
                raise ValueError(f"{day} 단계 또는 코드 오류")
            seen.update(codes)
        if len(seen) < sum(map(len, old[day].values())) * .8:
            raise ValueError(f"{day} 관측 지역 대량 누락")
    if (set(visibility["2024-04-09"]["total"]) != {"MX", "CA", "US"}
            or "KR" not in visibility["2035-09-02"]["total"]
            or "KR" not in visibility["2041-10-25"]["annular"]
            or "KR" not in visibility["2042-04-20"]["partial"]):
        raise ValueError("기준 일식 경로 불일치")


def update(html, current, forecasts, visibility, domestic):
    start, end, labels = read_labels(html)
    previous = labels["holidays"]
    validate(previous, current)
    for year, rows in forecasts.items():
        if not (year.isascii() and year.isdigit() and len(year) == 4 and 2023 <= int(year) <= 2050):
            raise ValueError("유성우 연도 범위 오류")
        validate_meteors(rows)
    changed_years = [y for y, rows in forecasts.items() if labels["meteors"].get(y) != rows]
    check_regions(labels, visibility)
    validate_korea(domestic, labels["eclipses"])
    if domestic["version"] < labels["korea"]["version"]:
        raise ValueError("이전 경계 자료로 변경 불가")
    print("일월식 125건 검증, 변경", sum(labels["visibility"][d] != v for d, v in visibility.items()))
    if previous == current and not changed_years and visibility == labels["visibility"] and domestic == labels["korea"]:
        return html
    labels["korea"] = domestic
    labels["visibility"] = visibility
    labels["meteors"].update(forecasts)
    print("유성우 변경 연도:", ", ".join(changed_years))
    changed = [d for d in previous.keys() | current.keys() if previous.get(d) != current.get(d)]
    print("변경 날짜:", ", ".join(sorted(changed)))
    labels["holidays"] = dict(sorted(current.items()))
    # Django json_script와 동일하게 HTML 문맥을 벗어나는 문자를 이스케이프한다.
    data = json.dumps(labels).translate({60: r"\u003C", 62: r"\u003E", 38: r"\u0026"})
    return html[:start] + data + html[end:]


if __name__ == "__main__":
    path = Path("index.html")
    original = path.read_text(encoding="utf-8")
    packed = base64.b64decode(os.environ["KOREA_1"] + os.environ["KOREA_2"], validate=True)
    with gzip.GzipFile(fileobj=io.BytesIO(packed)) as stream:
        raw = stream.read(600001)
    if len(raw) > 600000:
        raise ValueError("국내 자료 크기 초과")
    updated = update(original, json.loads(os.environ["HOLIDAYS_JSON"]), json.loads(os.environ["METEORS_JSON"]),
                     json.loads(os.environ["VISIBILITY_JSON"]), json.loads(raw))
    if updated != original:
        path.write_text(updated, encoding="utf-8")
    _, _, labels = read_labels(updated)
    feed = {key: labels[key] for key in ("holidays", "meteors", "visibility", "korea")}
    Path("calendar-data.json").write_text(
        json.dumps(feed, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
