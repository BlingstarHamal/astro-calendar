"""Read peak solar longitude (J2000) and ZHR from the IMO annual calendar."""
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

# Nominal longitudes are a sanity check against shifted columns or wrong tables.
NOMINAL = dict(QUA=283, LYR=32, ETA=45, SDA=128, PER=140,
               DRA=195, ORI=208, LEO=235, GEM=262, URS=271)


def validate(rows):
    if not isinstance(rows, dict) or rows.keys() != NOMINAL.keys():
        raise ValueError("유성우 10종 확인 필요")
    for code, (lon, rate) in rows.items():
        if type(lon) not in (float, int) or not abs(lon - NOMINAL[code]) < 4:
            raise ValueError(f"{code} 황경 확인 필요")
        if not isinstance(rate, str) or not re.fullmatch(r"[1-9][0-9]{0,3}\+?|Var", rate):
            raise ValueError(f"{code} ZHR 확인 필요")


def parse(text, year):
    if not re.search(rf"maximum dates accurate only\s+for\s+{year}\b", text):
        raise ValueError("IMO 연도 확인 필요")
    rows = {}
    for line in text.splitlines():
        match = re.search(
            r"\(\d+ (\w{3})\)\s+[A-Z][a-z]{2}\s+\d+\s*[–-]\s*[A-Z][a-z]{2}\s+\d+"
            r"\s+[A-Z][a-z]{2}\s+\d+\s+(\d+)\s*[◦°](?:\s*\.\s*(\d+))?\s+"
            r"\d+\s*[◦°].*\s+(\S+)\s*$", line)
        if match and match[1] in NOMINAL:
            code, whole, fraction, rate = match.groups()
            if code in rows:
                raise ValueError(f"{code} 중복")
            rows[code] = [float(whole + "." + (fraction or "0")), rate]
    validate(rows)
    return rows


def fetch(year):
    for folder in ("data/calendar", "meteor-shower"):
        url = f"https://www.imo.net/files/{folder}/cal{year}.pdf"
        try:
            with urlopen(url, timeout=25) as response:
                data = response.read(25_000_001)
        except HTTPError as error:
            if error.code == 404:
                continue
            raise
        if not data.startswith(b"%PDF-") or len(data) > 25_000_000:
            raise ValueError("IMO PDF 형식 또는 크기 확인 필요")
        text = subprocess.check_output(
            ["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"], input=data, timeout=30)
        return parse(text.decode(), year)
    return None


if __name__ == "__main__":
    current = datetime.now(timezone.utc).year
    updates = {}
    for year in (current, current + 1):
        if not 2023 <= year <= 2050:
            continue
        try:
            rows = fetch(year)
            if rows:
                updates[str(year)] = rows
                print(f"IMO {year} 유성우 {len(rows)}종 확인")
            elif year == current:
                print(f"::warning::IMO {year} 자료 없음. 기존 자료 유지")
            else:
                print(f"IMO {year} 미발표 또는 주소 변경")
        except (URLError, OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"::warning::IMO {year} 기존 자료 유지 ({type(error).__name__})")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("meteors=" + json.dumps(updates, sort_keys=True), file=out)
