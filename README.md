# 천문·음력 달력 · Astro Calendar

**[달력 열기](https://blingstarhamal.github.io/astro-calendar/)** · 서울 기준 · 한국 표준시(KST) · 2023년 1월부터 2050년 12월까지

오늘 저녁에 목성을 어느 방향에서 볼 수 있을까요? 유성우가 가장 활발할 때 달빛이 밝을까요? 이 달력은 관측 날짜를 정하는 가족과 동호인, 수업을 준비하는 선생님이 해와 달의 움직임, 행성 관측 시간, 주요 천문 현상을 한 달 단위로 살펴볼 수 있도록 만들었습니다. 한국 음력과 공휴일을 함께 표시해 관측 일정을 잡을 때도 쓸 수 있습니다.

휴대폰이나 PC에서 위 링크를 열어 보세요. 설치와 회원 가입이 필요 없고 카카오톡으로 같은 링크를 공유할 수 있습니다. 최신 예보를 받으려면 인터넷에 연결해 공개 주소로 접속하세요.

## 관측 날짜 고르기

1. 상단에서 연도와 월을 고릅니다. 모바일에서는 달력 위의 천문 현상 목록을 옆으로 밀어 보세요.
2. 날짜나 현상 이름을 누르면 일출·일몰, 시민·천문박명, 월출·월몰, 달의 밝기와 거리, 해당 날짜의 천문 현상을 확인할 수 있습니다.
3. **행성 관측 시간표 ↓**를 누르면 수성부터 해왕성까지 지구를 제외한 일곱 행성의 관측 시간대와 가장 높이 보이는 시각·방향·고도가 나옵니다. 자정 이후의 관측은 다음 날짜의 새벽 시간표를 확인하세요.

예를 들어 **2026년 12월 14일**을 선택하면 쌍둥이자리 유성우의 예상 극대가 밤 10시 40분 무렵으로 표시됩니다. 이때 서울에서는 달이 지평선 아래에 있습니다. 관측을 계획할 때는 구름과 주변 조명도 확인하세요.

## 무엇을 볼 수 있나요?

| 항목 | 달력에 표시하는 정보 |
| --- | --- |
| 해와 달 | 출몰, 시민·천문박명, 달 모양과 조명률, 삭·상현·망·하현, 달의 근지점·원지점과 거리 |
| 절기와 음력 | 24절기 시각, 한국 음력 날짜·윤달·간지, 대한민국 공휴일 |
| 일식·월식 | 일식 62건과 월식 63건의 세계 최대식 시각. ‘세계’ 표시는 국내 관측 여부 미확인 |
| 유성우 | 주요 유성우 10종의 예상 극대, 서울의 낮·박명·밤 구분, 달의 고도와 조명률, 시간당 유성 수 지표(ZHR) |
| 행성 | 수성·금성의 최대이각, 화성·목성·토성·천왕성·해왕성의 충, 관측 시간대 중 3° 이내로 가까워지는 달과 행성 또는 두 행성 |

**천문박명**은 태양 중심이 지평선 아래 18°를 지나는 시각을 기준으로 합니다. 저녁 천문박명이 끝나면 천문학적 밤이 시작되고, 다음 날 새벽 천문박명이 시작되면 끝납니다. 달빛과 주변 조명도 함께 확인하세요.

**관측 시간표**는 태양 고도가 −6° 이하이고 행성 고도가 10° 이상인 시각을 10분 간격으로 찾습니다. 표의 방향과 고도는 이 조건에서 가장 높았던 표본 기준입니다. 실제 시야는 건물과 산, 대기 상태, 광공해에 따라 달라집니다. 천왕성·해왕성 관측에는 장비를 권장합니다.

**유성우**는 사분의자리, 거문고자리, 물병자리 에타, 남쪽 물병자리 델타, 페르세우스자리, 용자리, 오리온자리, 사자자리, 쌍둥이자리, 작은곰자리를 다룹니다. ZHR은 어두운 하늘에서 복사점이 머리 위에 있다고 가정한 시간당 유성 수입니다. 서울에서 실제로 보이는 수는 더 적을 수 있습니다. 극대와 관측하기 좋은 시간은 다를 수 있습니다.

## 사용 API와 데이터 출처

| 출처 | 역할과 갱신 방식 |
| --- | --- |
| [SunriseSunset.io API](https://sunrisesunset.io/api/) | 페이지를 열거나 월을 바꿀 때 브라우저가 표시할 한 달의 해·달 출몰, 시민·천문박명, 달 위상·조명률을 한 번에 조회합니다. |
| [Astronomy Engine](https://github.com/cosinekitty/astronomy/tree/master/source/js) 2.1.19 | 브라우저에서 천체 위치, 절기, 월상 전환, 달의 거리, 유성우 극대와 행성 정보를 계산합니다. |
| [Korean Lunar Calendar](https://github.com/usingsky/korean_lunar_calendar_js) 0.4.0 | 한국 음력·윤달·간지를 계산합니다. 양력 2050년 12월 31일까지 지원합니다. |
| [국제유성기구(IMO) 2026 연감](https://www.imo.net/files/meteor-shower/cal2026.pdf) · [2027 연감](https://www.imo.net/files/data/calendar/cal2027.pdf) | 연감 표 5의 극대 태양 황경(J2000)과 ZHR을 사용합니다. 해당 연도 자료가 없으면 이전의 가장 최근 연감으로 계산해 ‘장기 추정’으로 표시합니다. 돌발 극대는 포함하지 않습니다. |
| NASA GSFC [일식](https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html) · [월식](https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html) | Fred Espenak과 Jean Meeus의 예측 자료를 바탕으로 최대식 시각을 한국 시각으로 환산해 파일에 포함했습니다. |
| [Google Noto Emoji 국기 자료](https://github.com/googlefonts/noto-emoji/tree/3f09871afd5de7289104b2feb6192f5c196af32a/third_party/region-flags) | 일식 관측 지역의 국기 16종을 PNG로 내장합니다. 해와 달 아이콘은 SVG로 표시합니다. |
| [Python holidays](https://holidays.readthedocs.io/en/latest/) | 대한민국 규칙으로 공휴일과 대체공휴일을 계산합니다. 임시공휴일이나 법령 변경은 라이브러리 반영 시점에 따라 늦어질 수 있습니다. |

새벽 천문박명 시작은 `first_light`, 저녁 천문박명 종료는 `last_light`를 사용합니다. 시민박명 시각은 `dawn`과 `dusk`입니다.

### 월별 API 요청 예시

[2026년 12월 서울 응답 보기](https://api.sunrisesunset.io/json?lat=37.5665&lng=126.9780&timezone=Asia%2FSeoul&elevation=0&date_start=2026-12-01&date_end=2026-12-31&time_format=24)

```http
GET https://api.sunrisesunset.io/json?lat=37.5665&lng=126.9780&timezone=Asia%2FSeoul&elevation=0&date_start=2026-12-01&date_end=2026-12-31&time_format=24
```

별도 인증키는 필요 없습니다. 사용자 기기의 위치 권한을 요청하지 않으며 서울의 고정 좌표와 조회 기간을 보냅니다. 날짜 상세와 테마 변경에는 추가 요청이 없습니다. 공유 페이지는 월별 조회 결과를 기기에 따로 저장하지 않습니다. 월별 API에 연결할 수 없으면 화면에서 다시 시도할 수 있습니다.

## 배포와 자동 갱신

- GitHub Pages가 `main` 브랜치 루트의 [index.html](index.html)을 제공합니다. HTML 한 파일에 화면과 계산 라이브러리가 들어 있습니다. 파일을 내려받아 브라우저에서 열어도 월별 조회에는 인터넷이 필요합니다.
- [GitHub Actions](https://github.com/BlingstarHamal/astro-calendar/actions/workflows/holidays.yml)가 매주 월요일 오전 4시 17분(한국 시각)에 최신 공휴일 규칙과 올해·내년의 IMO 연감을 확인합니다. 새 연감이 없거나 표 검증에 실패하면 기존 유성우 자료를 유지합니다.
- 검증된 변경이 있으면 HTML과 [공휴일·유성우 JSON](calendar-data.json)을 함께 갱신하고 공개 페이지와 비교합니다. 내려받은 파일에는 이후 변경이 적용되지 않습니다. 음력 라이브러리와 일월식 자료의 교체는 별도 작업입니다.
- 매월 첫 점검에서 공개 HTML과 JSON이 저장소 자료와 일치하면 [점검 기록](.github/calendar-check.json)을 남깁니다. 점검일(한국 시각), 공휴일 라이브러리 버전과 날짜 수, 이번에 확인한 IMO 연감 연도와 달력에 포함된 연도, 실행 링크가 담깁니다. 같은 달에는 첫 성공 기록을 유지하고, [지난 기록](https://github.com/BlingstarHamal/astro-calendar/commits/main/.github/calendar-check.json)은 커밋 내역에서 확인할 수 있습니다.
- [GitHub 예약 실행 정책](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)에 따라 공개 저장소에 60일간 활동이 없으면 예약이 중지될 수 있습니다. 관리자는 Actions에서 **Enable workflow**로 다시 켜고 **Run workflow**로 직접 실행할 수 있습니다.
