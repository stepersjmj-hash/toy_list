# 우리 동네 보드

공공 API 카드 15개(출발 전 안내, 버스 도착, 주차장 빈자리, 최저가 주유소, 랜덤 여행지, 실거래가, 휴게소 맛집, 서울 버스 위치, 문화행사, 건축인허가, 착한가격업소 도장깨기, 교통 CCTV, 그림책, 놀이터, 레시피)을 카드로 보여주는 한 페이지짜리 웹페이지.

## 구성

- `index.html` — 화면 전부(HTML·CSS·JS). 차트는 직접 그린 SVG, 지도는 Leaflet 1.9.4 + OSM 타일, 좌표 변환은 proj4 (둘 다 unpkg CDN).
- `server.py` — 표준 라이브러리만 쓰는 로컬 서버. 정적 파일 서빙 + API 중계(`/proxy/<이름>/…`, 허용 목록 `UPSTREAM` 밖은 404) + `/keys.json`(키 있음/없음만). 포트는 `PORT` 환경 변수로 바꿀 수 있다.
- `보드 실행.bat` — Windows 바로실행(더블클릭 → `mjkey run -- python server.py` + 브라우저 열기). 8790 에 이미 새 서버가 있으면 브라우저만 열고, `/keys.json` 이 없는 예전 서버면 안내만 한다. UTF-8·CRLF, `chcp 65001`.
- `보드 실행.command` — macOS 바로실행(Finder 더블클릭, 실행 권한 100755 로 커밋). bat 과 같은 흐름이고 `python3` 을 쓴다(macOS 에는 `python` 이 없다). 서버가 뜬 걸 확인한 뒤 브라우저를 열고, `mjkey run` 이 5초 안에 실패하면(이 Mac 의 keys 저장소에 키가 없을 때) 키 없이 다시 띄운다.
- `.mjkey` — `mjkey run` 이 넣어 줄 키 이름 목록(값 없음, 커밋함).
- `.claude/launch.json` — 미리보기 서버(`mjkey run -- python server.py`, 이름 `board`, 포트 8790). macOS 용은 `board-mac`(`python3 server.py`, 키 없음).

## 실행

`mjkey run -- python server.py` 후 http://localhost:8790 로 연다(키 없이 예시만 볼 때는 `python server.py`). 주유소 카드만 `server.py` 가 꼭 필요하고(오피넷이 CORS 미허용), 나머지는 아무 정적 서버로도 된다.
포트는 2026-12-31 에 8765 에서 8790 으로 바꿨다 — `wing`(uvicorn)·`kids`(`serve.bat`)가 8765 를 써서 같이 띄우면 겹쳤다. 다른 저장소가 쓰는 포트(3000·4173·5173·5580·8000·8081·8765·8787)는 피한다. 브라우저 저장값(localStorage)은 주소(포트)별이라 8765 에서 화면에 넣어 둔 위치·키·모아보기는 8790 으로 따라오지 않는다.
Tailscale 로 다른 기기에서 보기(2026-12-31): 환경 변수 `BOARD_TAILSCALE=1` 이면 `server.py` 가 `tailscale status --json` 으로 이 기기의 Tailscale IPv4·이름(MagicDNS 전체 이름·짧은 이름)을 찾아 그 IP 에도 서버를 하나 더 띄우고 `HOSTS`(허용하는 Host 머리글)에 넣는다. `0.0.0.0` 으로는 열지 않는다 — 서버에 닿으면 키로 API 를 부를 수 있어서 tailnet 안으로만. 기기별 설정이라 저장소에는 주소를 넣지 않는다(사용자 환경 변수, EcoBe-A1 에 켜 둠). `mjkey run` 은 환경 변수를 그대로 넘긴다. https 로 감싸는 `tailscale serve` 는 쓰지 않는다 — 화면이 `location.protocol` 이 http 일 때만 서버 중계를 쓴다. 확인은 그 PC 에서 자기 Tailscale 주소로 부른 것까지(200, 다른 Host 이름은 403)이고, 다른 기기에서 여는 것(방화벽)은 아직 확인하지 못했다. http·비 localhost 라 다른 기기에서는 `navigator.geolocation` 이 안 된다.
인증키가 없는 카드는 예시(샘플) 데이터로 동작한다. 키는 `KEY_FIELDS` 에 모여 있다: 공공데이터포털(`key`), 서울 열린데이터광장(`seoulKey`), 서울 실시간 지하철(`subwayKey`, 일반 키와 별개), 오피넷(`opinetKey`), 브이월드(`vworldKey`), ITS(`itsKey`), 정보나루(`libKey`), 식품안전나라(`foodKey`, 선택). 모두 localStorage 의 `board.` 접두어. 휴게소는 키 `test` 로 된다.

## 인증키 (mjkey)

키는 중앙 저장소 keys(`mjkey`)에 두고 `mjkey run` 이 환경 변수로 넣는다. 값은 서버에만 있고 브라우저로 가지 않는다.

- 흐름: 화면이 시작할 때 `/keys.json` 으로 어떤 키가 있는지만 받아 `SRV` 에 둔다 → `store.get(키이름)` 이 로컬 값이 없고 서버에 있으면 표식 `@mjkey@` 를 돌려준다 → `window.fetch` 래퍼가 표식이 든 주소를 `/proxy/<이름>/…` 으로 돌린다 → `server.py` 가 표식을 실제 값으로 바꿔 부른다.
- 화면의 "인증키 설정"에 직접 넣은 값(localStorage)이 있으면 그쪽이 우선이고, 전처럼 브라우저가 직접 부른다. 대화상자는 `store.raw()` 로 읽어 표식이 저장되지 않게 한다.
- 화면 키 이름 → 환경 변수(= keys 저장소의 이름): `key` → `DATA_GO_KR_API_KEY`, `seoulKey` → `SEOUL_OPENAPI_KEY`, `subwayKey` → `SEOUL_SUBWAY_API_KEY`, `opinetKey` → `OPINET_API_KEY`, `vworldKey` → `VWORLD_API_KEY`, `itsKey` → `ITS_API_KEY`, `libKey` → `DATA4LIBRARY_API_KEY`, `foodKey` → `FOODSAFETY_API_KEY`.
- 새 키를 붙일 때: 사용자가 터미널에서 `mjkey set <이름>` → `.mjkey` 에서 그 줄의 `#` 을 지운다. `.mjkey` 에는 저장소에 있는 이름만 켜 둔다.
- 새 API 호스트를 쓰면 `server.py` 의 `UPSTREAM` 과 `index.html` 의 `UPSTREAM` 양쪽에 같은 이름으로 추가한다.
- GitHub Pages 에는 서버가 없어 이 방식이 동작하지 않는다(전처럼 화면에 직접 넣은 키만).
- `.mjkey` 의 키 8개는 모두 저장소에 있다. 국회 추적기 카드는 2026-12-25 에 뺐다(`ASSEMBLY_API_KEY`·`naKey`·중계 `na` 도 함께 제거).
- 실제 키로 확인한 카드(2026-12-24): 버스(TAGO·서울), 지하철, 주차, 주유소, 여행지, 실거래가, 서울 버스 위치, 건축인허가(브이월드 좌표 포함), 착한가격업소, CCTV(영상 재생), 놀이터, 레시피.
- 그림책(정보나루)은 2026-12-30 에 키가 승인돼 실제 응답으로 확인했다(영유아 30권, 표지 사진 포함). 승인 전에는 "API 활성화 상태가아닙니다" 가 온다.
- 문화행사는 2026-12-30 에 자료를 바꿨다: 한국문화정보원 「한눈에보는문화정보」(`B553457/cultureinfo/period2`)는 포털 목록에서 빠져 활용신청을 할 수 없어(호출하면 403 「등록되지 않은 서비스키」), 서울시 문화행사 + 관광공사 행사정보로 대신한다. 포털에 다시 올라오면 되돌릴 수 있다.

## 데이터 소스 (경로만 적힌 것은 `https://apis.data.go.kr/`, 브라우저 직접 호출 — CORS 허용 확인함)

| 카드 | 경로 | 비고 |
|---|---|---|
| 버스 도시코드 | `1613000/BusSttnInfoInqireService/getCtyCodeList` | JSON(`_type=json`) |
| 버스 정류장 검색 | `1613000/BusSttnInfoInqireService/getSttnNoList` | `cityCode`, `nodeNm` |
| 버스 도착 | `1613000/ArvlInfoInqireService/getSttnAcctoArvlPrearngeInfoList` | `cityCode`, `nodeId`, `arrtime` 은 초 |
| 서울 버스 정류장 검색 | `http://ws.bus.go.kr/api/rest/stationinfo/getStationByName` | `stSrch`, `resultType=json`, 다른 호스트·http 전용 |
| 서울 버스 도착 | `http://ws.bus.go.kr/api/rest/stationinfo/getStationByUid` | `arsId`, `arrmsg1/2`·`traTime1/2` |
| 여행지 | `B551011/KorService2/areaBasedList2` | KorService1 은 폐지됨(400) |
| 주차 실시간 | `http://openapi.seoul.go.kr:8088/{키}/json/GetParkingInfo/1/1000/` | 서울 시영주차장 약 120곳, 좌표 없음, http 전용. 키 `sample` 은 1~5건만 |
| 주차장 좌표 | `…/GetParkInfo/{from}/{to}/` | `LAT`·`LOT`(0 인 곳 있음), `PKLT_CD` 로 조인, 7일 캐시 |
| 주유소 | `https://www.opinet.co.kr/api/aroundAll.do` | `code`(키)·`x`·`y`(KATEC)·`radius`(≤5000)·`prodcd`·`sort=1`·`out=json`. CORS 없음 → `server.py` 중계. 상표 항목은 `POLL_DIV_CD` |
| 휴게소 위치 | `https://data.ex.co.kr/openapi/locationinfo/locationinfoRest` | `key=test&type=json`, 페이지당 최대 99건, `pageSize` 가 전체 페이지 수 |
| 휴게소 대표음식 | `https://data.ex.co.kr/openapi/restinfo/restBestfoodList` | `bestfoodyn=Y` 로 거름, `stdRestCd` 로 위치와 조인, 24시간 캐시 |
| 주소 검색 | `https://nominatim.openstreetmap.org/search` | 위치 설정 대화상자에서만, 키 없음 |
| 서울 노선 검색·경로 | `http://ws.bus.go.kr/api/rest/busRouteInfo/getBusRouteList`·`getRoutePath` | `strSrch` / `busRouteId` |
| 서울 버스 위치 | `http://ws.bus.go.kr/api/rest/buspos/getBusPosByRtid` | `busRouteId`, `gpsX/gpsY`, `congetion`(3 여유~6 매우혼잡), 15초 주기 |
| TAGO 노선 검색·경유 정류장 | `1613000/BusRouteInfoInqireService/getRouteNoList`·`getRouteAcctoThrghSttnList` | 버스 위치 카드의 서울 외 도시. `cityCode`+`routeNo` / `routeId`. 노선 모양은 정류장(`gpslati`·`gpslong`, `nodeord` 순)을 이어 그림 |
| TAGO 버스 위치 | `1613000/BusLcInfoInqireService/getRouteAcctoBusLcList` | `cityCode`·`routeId`, 30초 주기, 혼잡도 없음 |
| 전국 주차(서울 외) | `B553881/Parking_v1/PrkSttusInfo_v1`·`PrkOprInfo_v1`·`PrkRealtimeInfo_v1` | `format=2`(JSON)·`sigunguCd`(5자리). 응답은 `{resultCode,totalCount,<오퍼레이션명>:[…]}`. 시설·요금은 7일 저장(`board.prkLots`), 실시간만 1분마다 |
| TAGO 지하철 시간표 | `1613000/SubwayInfo/GetKwrdFndSubwaySttnList`·`GetSubwaySttnAcctoSchdulList` | 오퍼레이션 이름이 대문자 G 로 시작. 실시간이 없는 역(수도권 밖)의 대체. 하루 한 번 받아 `board.subTT` 에 저장 |
| 문화행사(서울) | `http://openapi.seoul.go.kr:8088/{키}/json/culturalEventInfo/{from}/{to}/` | 약 2만 건, 시작일 늦은 순. 앞 2,000건을 받아 2주 안에 열리는 것만 남김(약 175건). `TITLE`·`CODENAME`·`GUNAME`·`PLACE`·`STRTDATE`·`END_DATE`·`LAT`·`LOT`·`MAIN_IMG`·`ORG_LINK`. 뒤에 `/분야/제목/날짜` 를 붙이는 필터는 시작일이 그 날짜인 것만 준다 |
| 문화행사(서울 밖) | `B551011/KorService2/searchFestival2` | `eventStartDate`(YYYYMMDD, 그날 이후 끝나는 행사)·`_type=json`. 전국 50여 건, `mapx`·`mapy`·`firstimage`. 분류는 `lclsSystm2`(EV01 축제·EV02 공연·EV03 행사 — 이름은 추정), `cat2`·`areaCode` 는 비어 있어 쓸 수 없다 |
| 법정동코드 | `1741000/StanReginCd/getStanReginCdList` | `type=json`, `locatadd_nm`, `region_cd` 앞 5자리=시군구·뒤 5자리=법정동 |
| 건축인허가 | `1613000/ArchPmsHubService/getApBasisOulnInfo` | `sigunguCd`·`bjdongCd` 둘 다 필수, `startDate`·`endDate`, 좌표 없음 |
| 주소→좌표 | `https://api.vworld.kr/req/address` | `request=getCoord&type=PARCEL`, `server.py` 중계, 결과는 `board.geo` 에 캐시 |
| 지하철 도착 | `http://swopenAPI.seoul.go.kr/api/subway/{키}/json/realtimeStationArrival/0/30/{역명}` | `arvlMsg2`, `lstcarAt`(1=막차). 키 `sample` 은 「서울」역 5건만. 하루 호출 한도가 작아 출발 20분 전부터만 1분 주기로 갱신 |
| 착한가격업소 | `https://api.odcloud.kr/api/3045247/v1/uddi:0d236000-…` (`GP_URL`) | 한글 필드(업소명·주소·업종·메뉴1·가격1), 좌표 없음, 필터 없음 → 전국 약 1.3만 건을 받아 내 시군구만 남김. uddi 는 분기 갱신 때 바뀔 수 있음 |
| 교통 CCTV | `https://openapi.its.go.kr:9443/cctvInfo` | `apiKey`·`type=ex|its`·`cctvType=1`(HLS)·bbox. `getType=json` 이어도 XML 로 옴. 키 `test` 는 고정 샘플 20건(영상 401) |
| 인기 도서 | `https://data4library.kr/api/loanItemSrch` | `authKey`·`age`(0·6·8)·`addCode=7`·`format=json` |
| 어린이공원 | `https://api.data.go.kr/openapi/tn_pubr_public_cty_park_info_api` | 호스트가 `api.`(s 없음). `parkSe=어린이공원`, `items` 가 바로 배열. 전국분을 받아 30일 캐시(`board.kidParks`) |
| 레시피 | `https://openapi.foodsafetykorea.go.kr/api/{키}/COOKRCP01/json/1/100/RCP_PARTS_DTLS=재료` | 키 `sample` 은 5건. 사진은 장당 100KB 이상이라 늦게 뜬다 |
| 역지오코딩 | `https://nominatim.openstreetmap.org/reverse` | `myRegion()` — 내 위치의 시도·시군구 이름 |
| 실거래가 | `1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade` | XML 전용, `LAWD_CD`(5자리)·`DEAL_YMD` |

코드·문서에 키를 넣지 않는다. 키는 mjkey(위 절) 또는 페이지의 "인증키 설정"(localStorage)으로만 들어온다.

## 함정

- 카드 순서(2026-12-31): CCTV 카드가 맨 위(`<main class="grid">` 의 첫 `section`, 바로가기 `nav.jump` 의 첫 링크). 나머지는 그대로. 순서를 바꿀 때는 `section` 블록과 바로가기 링크, README 카드 표를 같이 옮긴다.
- `hidden` 속성으로 숨기는 요소에 `display` 를 주는 CSS 가 있으면 숨겨지지 않는다. 안내 상자(`#httpsNote`·`#notice`)가 `.notice { display:flex }` 때문에 늘 보였다 → `.notice[hidden] { display:none }` 추가(2026-12-31).

- TAGO 버스 API 에는 서울이 없다. 도시 선택이 `seoul` 이면 서울시 API(`seoulApi`)로 분기하고, `seoulArrivals()` 가 TAGO 와 같은 형식으로 바꿔 전광판 하나로 그린다.
- 서울시 API(ws.bus.go.kr)는 https 가 안 된다. http://localhost 에서는 되지만 https 로 배포하면 혼합 콘텐츠로 막히므로 프록시가 필요하다.
- 서울시 API 응답은 `msgHeader.headerCd` 가 "0" 이면 정상, "4" 는 결과 없음.
- 응답의 `items` 는 결과가 없으면 빈 문자열, 1건이면 배열이 아닌 객체로 온다 — `items()` 헬퍼로 정규화.
- 실거래가는 해제 거래(`cdealType`)를 제외하고, 이번 달은 신고 기한 때문에 건수가 적다.
- 인증키를 URLSearchParams 로 인코딩하므로 Encoding 키가 들어오면 먼저 디코딩한다.
- 문화행사 카드(`culShow()`)는 서울 열린데이터광장 키가 있고 `myRegion()` 이 서울이면 `culSeoul()`, 아니면 `culTour()`, 키가 없으면 예시. `locChanged()` 때 다시 고르고, 받은 목록은 같은 자료면 1시간 동안 다시 쓴다(`culGot`).
- 건축인허가 응답에는 좌표가 없다. 키 없는 Nominatim 은 한국 지번 주소를 못 찾아서(빈 결과) 브이월드 지오코더를 쓴다. 브이월드 키가 없으면 목록만 나온다.
- 어린이공원 표준데이터 응답은 `response` 로 감싸지 않고 `{header, body:{items:{item}}}` 로 온다 — `items()` 가 둘 다 받는다. 빈 결과는 `board.kidParks` 에 저장하지 않는다.
- 경기도 시내 도로·지방도 CCTV(2026-12-30): 경기도교통정보센터 누리집 지도가 쓰는 공개 주소를 쓴다(키 없음, 공식 API 아님 — 그쪽이 바뀌면 끊길 수 있다). 목록 `https://gits.gg.go.kr/web/map/webLoadCCTVData.do`(약 3,700곳, 서울·인천 일부 포함. 「id/이름/경도/위도/…」 레코드가 `@` 로 이어진 글자) → `gitsList()`, 화면을 닫을 때까지 메모리에만 둔다. 영상 주소는 볼 때마다 안내 창 `…/web/popup/webCctvPopup.do?cctvId=id` 에서 새로 받는다(`gitsUrl()`): `<video src="https://gitsview.gg.go.kr/…">`(MP4, 그대로 재생)이거나, `$.get("//gitsview.gg.go.kr/…!hls")` 주소를 한 번 더 불러야 HLS 주소가 글자로 오는 것(브라우저에서 바로 불러도 됨). 둘 다 `server.py` 중계 `gitsweb`(키 없는 중계 — `/keys.json` 에는 안 나온다)을 거치므로 Pages 에서는 안 나온다. 경기도 것은 이름이 겹쳐 `gid` 로 구분하고(`camKey()`), 모아보기에도 `gid` 를 함께 저장한다. 목록에 국도 CCTV 도 들어 있어 ITS 것과 같은 자리(±0.0005도)는 뺀다. ITS 키가 없어도 서버만 있으면 경기도 CCTV 는 나온다.
- 경기도교통정보센터 공식 OpenAPI(https://openapigits.gg.go.kr, 키 `GITS_API_KEY`)는 CCTV 에 쓰지 못한다: 설명서에서 CCTV 쪽(`manual_getCctvKtictInfo.jsp` 등)이 내려갔고, 오퍼레이션 목록(`/api/rest?_wadl`)에 남은 `getCctvKtictInfo`(`g_cctvType`·`g_MinX`·`g_MaxX`·`g_MinY`·`g_MaxY`)는 값을 어떻게 줘도 21초 뒤 내용 없는 응답만 온다(같은 키로 `getRoadInfoList` 는 정상). 그래서 `.mjkey` 에 이 키를 넣지 않았다.
- ITS 는 월 호출 한도가 작다(개발용 100건, 운영용 1,000건). CCTV 목록은 구역별로 30분 저장(`board.cctvCache`)하고, 「새로고침」 버튼만 강제로 다시 부른다.
- 공공데이터포털 활용신청은 2026-12-24 에 버스(TAGO 2종)·서울 버스 3종·관광·실거래가·건축인허가·법정동·착한가격업소·도시공원 11개를 했다. 새 API 를 쓰면 같은 계정으로 활용신청을 추가해야 한다.
- Git Bash 의 curl 에 한글 인자를 그대로 주면 깨져서 빈 결과가 온다. 한글이 들어가는 호출은 python urllib 로 인코딩해서 시험할 것.
- Nominatim 은 도로명 주소는 건물 단위로 찾지만 지번 주소는 동 단위로만 찾는다(`place_rank < 26` 은 버림). 그래서 착한가격업소(도로명)는 키 없이 되고, 건축인허가(지번)는 브이월드 키가 필요하다. 1초에 1건으로 늦춰 부른다.
- 지하철 「지연」 여부는 이 API 에 없다. 막차(`lstcarAt`)와 다음 열차 안내만 한다.
- 음성 안내(SpeechSynthesis)는 탭을 한 번이라도 클릭한 뒤에만 소리가 난다. 자동 안내는 페이지가 열려 있을 때만 동작.
- 카드 안 작은 지도(`miniMap(id, pins, me)`, 2026-12-25): 버스 전광판(`#busStopMap` — 검색 결과 정류장을 찍고 점을 눌러 선택, 선택 뒤에는 그 정류장), 주유소(`#gasMap` — 순위·가격 표, 오피넷 `GIS_X_COOR`·`GIS_Y_COOR` 는 KATEC 이라 `proj4(KATEC).inverse`), 주차장(`#parkMap` — 빈자리 수 표). 카드 본문(`#busBody`·`#parkBody`)은 통째로 다시 그리므로 지도 div 는 그 밖에 둔다. 핀 좌표가 그대로면 화면을 다시 맞추지 않는다.
- 지도에서 바로 위치 설정(`locClick(map)`·`setLocAt()`, 2026-12-25): 카드 지도(`miniMap` 전부와 휴게소·버스 위치·새 건물·착한가격·놀이터)의 빈 곳을 누르면 「여기를 내 위치로」 말풍선이 뜨고, 누르면 `board.loc` 을 바꾼 뒤 `locChanged()`. 점(`circleMarker`)의 클릭은 지도까지 올라오므로 `originalEvent.target` 이 `.leaflet-interactive` 등이면 무시한다. 이름은 Nominatim 역지오코딩으로 "○○구 ○○동 ○○길 부근"(실패하면 좌표). 새 지도를 만들 때는 `locClick(L.map(…))` 으로 감싼다.
- 버스 전광판 지도의 주변 정류장(2026-12-25): `busStopPin()` 이 고른 정류장(파랑) 둘레의 정류장(회색, 최대 30곳)을 함께 찍고, 누르면 `board.stop` 을 바꿔 `busShow()`. 서울은 `stationinfo/getStationByPos`(`tmX`=경도·`tmY`=위도·`radius` 400, 응답 `arsId`·`stationNm`·`gpsX`·`gpsY`, `arsId` 0 은 버림), 그 밖은 TAGO `BusSttnInfoInqireService/getCrdntPrxmtSttnList`(`gpsLati`·`gpsLong`, 같은 `citycode` 만). 결과는 정류장별로 메모리(`busNear`)에만 둔다.
- 버스 전광판 지도는 늘 보인다(2026-12-26, `busMap()`): 찍을 정류장이 없으면(키 없는 예시, 정류장 고르기 전, 좌표 없는 정류장) 내 위치를 가운데에 보여 줘서 빈 곳을 눌러 위치를 정할 수 있다. `miniMap()` 은 핀이 없어도 `me` 가 있으면 숨기지 않는다. 정류장 고르는 화면에서는 `busLocMap()` 이 내 위치 500m 안 정류장(`stopsAround()` — 서울시 `getStationByPos` + TAGO `getCrdntPrxmtSttnList` 를 함께 불러 되는 쪽)을 찍어 눌러서 고르게 하고, `locChanged()` 때 다시 찍는다. 주변 정류장 표시는 이 Mac 에 키가 없어 실제 응답으로는 아직 확인하지 못했다.
- CCTV 지도(`cctvMapDraw()`, `#cctvMap`, 2026-12-30): 내 위치 둘레(경도 ±0.15·위도 ±0.12)의 CCTV(`cctvAll`, 최대 150곳)를 회색 점으로 찍고, 점을 누르면 `cctvToggle()` 로 모아보기(`board.cctvFav`, 최대 4개)에 담거나 뺀다(담긴 것은 노란 점). 화면은 가까운 16곳(`cctvNear`, 아래 목록과 같음)에만 맞춘다 — `miniMap()` 의 넷째 인자 `fit`. 담고 빼도 목록은 30분 저장분을 쓰므로 ITS 호출이 늘지 않는다.
- 실거래가는 내 위치를 따라간다(`aptFollowLoc()`): `locChanged()` 때와 시작할 때 내 위치의 시군구 코드로 조회한다. 코드는 브이월드 주소 API 의 역지오코딩(`/req/address`, `request=getAddress&type=PARCEL&point=경도,위도` → `structure.level4LC` 앞 5자리, 이름은 `level1 level2`)으로 찾아 `board.sggName` 에도 넣는다. 브이월드 데이터 API(`/req/data`, `LT_C_ADSIGG_INFO`)는 2026-12-30 에 같은 키로 계속 `INCORRECT_KEY` 를 줘서(주소 API 는 정상) 이 용도로는 쓰지 않는다. 브이월드 키가 없으면 `myRegion()`+`sggCodes()` 결과가 하나일 때만 쓴다.
- 실거래가 카드에는 지역 선택이 없다(2026-12-30, 구 선택·법정동코드 입력·조회 버튼 제거): 시군구는 늘 내 위치를 따라가고(`aptCode` 변수, 마지막 값은 `board.apt`), 카드 맨 위 지도(`#aptMap`)가 단지가 없어도 내 위치를 보여 줘서 빈 곳을 눌러 지역을 바꾼다. 시작할 때는 지난번 시군구를 먼저 그리고 내 위치의 시군구가 다르면 바꾼다. 구가 여럿인 시에서 브이월드 키가 없으면 시군구를 못 정해 안내문만 나온다. 겹친 조회는 `aptRun` 으로 마지막 것만 그린다.
- 실거래가 가까운 단지(`aptMap()`·`aptNearDraw()`, `#aptMap`·`#aptNear`, 2026-12-30 에 「거래 많은 15곳」에서 바꿈): 고른 면적대에서 내 위치와 가까운 단지 12곳을 지도(표는 가장 최근 실거래가)와 목록(거리·건수·중위가)에 보여 주고, 단지를 누르면 그 단지의 최근 거래 10건을 편다(`aptSel`). 응답에 좌표가 없어 「시군구 이름 + `umdNm` + `jibun`」을 브이월드 지오코더(PARCEL)로 바꾼다 → 브이월드 키와 `server.py` 가 있어야 나온다. 단지를 전부 바꾸면 수백 건이라 동마다 대표 단지 하나로 가까운 동을 고른 뒤(3~8개 동) 그 동의 단지만 바꾼다. 같은 시군구 안의 단지만 나온다(경계 너머 이웃 시군구 단지는 빠진다). 차트와 맨 아래 「시군구 전체 최근 거래」는 시군구 단위다. 월별 저장 키는 `apt2.`(지번 포함).
- 시군구 코드 → 이름: 법정동코드 API 는 `region_cd` 로 거르지 못한다(무시하고 첫 행을 준다 — 대구 주소가 나와 단지가 대구에 찍혔다). 서울은 `SEOUL` 목록, 그 밖은 브이월드 데이터 API(`/req/data`, `LT_C_ADSIGG_INFO`, `attrFilter=sig_cd:=:코드` → `full_nm`)로 찾아 `board.sggName` 에 저장한다.
- 브이월드는 같은 키로 연달아 부르면 가끔 `INCORRECT_KEY` 오류를 섞어 준다. 시군구 이름은 3번, 단지 좌표는 2번까지 다시 부른다.
- 서울 버스 API 의 `tmX`·`tmY` 는 이름과 달리 경도·위도(WGS84)다. 정류장 좌표는 `board.stop` 에 `lat`·`lng` 로 저장하고, 좌표 없이 저장된 예전 정류장은 `busStopPin()` 이 이름으로 한 번 다시 찾아 채운다.
- 아이 이름은 `KID` 상수(그림책·놀이터 카드 제목).
- 서울 밖 확대(2026-12-25): 버스 위치는 도시 선택으로 TAGO 분기, 주차는 내 위치(`myRegion()`)가 서울이 아니면 한국교통안전공단 API, 지하철은 실시간 결과가 없으면 TAGO 시간표. 4개 API(TAGO 버스위치·버스노선·지하철정보, 교통안전공단 주차정보)를 활용신청했고(즉시 승인) 실제 응답으로 확인했다: 수원 13-4번 버스 위치, 수원 주차 실시간 60곳, 부산 서면역 시간표.
- 주차장 카드의 지역 선택(`#parkRegion`, 2026-12-25): 「내 위치 기준」 또는 경기도 31개 시군(`GG`). 고른 값은 `board.parkRegion`. 고르면 내 위치와 상관없이 그 시군의 주차장을 8곳까지 보여 주고 지도에는 내 위치를 넣지 않는다. 시군구 코드는 `board.sggCodes`(지역별), 공영 시설·요금은 `board.prkLots`(최근 8개 지역, 7일).
- 실시간 응답에는 이름·좌표가 같이 온다. 시설 목록(공영만 저장)에 없는 곳도 실시간이 오면 그 값으로 목록에 넣는다(성남은 시설 목록과 관리번호가 안 맞아 이렇게 해야 실시간 101곳이 나온다). 전체 0면·빈자리 0대는 미입력이라 버린다.
- 경기 실시간 제공 현황(2026-12-25 오전): 화성 134·남양주 127·부천 123·성남 104·과천 104·안양 98·수원 95·의정부 73·평택 71·고양 67곳 등. 구리·하남·김포·포천·연천·가평은 0곳, 용인은 1곳.
- 알림(🔔)은 지금 보고 있는 지역의 주차장만 확인한다. 다른 지역으로 바꾸면 앞 지역의 알림은 울리지 않는다.
- 교통안전공단 주차: 시설정보에는 민영·부설까지 다 들어 있다(수원 약 5,600곳). 공영(`prk_manage_agent_nm`)이거나 실시간이 있는 곳만 보여 준다. 실시간 제공은 지역 차이가 크다(수원 60곳, 부산진구 0곳). 운영정보의 기본요금 0원은 미입력인 곳이 많아 "무료"로 쓰지 않는다. 숫자도 문자열로 온다.
- TAGO 지하철: 노선 이름(`subwayRouteName`)에 도시가 없다("1호선"). 같은 이름의 역은 역 ID 머리글자(부산 `MTRBS`, 대전 `MTRDJ`, 서울 `MTRS1` 확인 / 대구 `MTRDG`·광주 `MTRGJ` 는 추정)로 내 지역 것만 고른다. 자정 넘긴 열차는 `00xx` 로 와서 24시대로 바꿔 정렬한다.
- 교통안전공단 주차 API 주소는 오퍼레이션 뒤에도 `_v1` 이 붙는다(`Parking_v1/PrkSttusInfo_v1`). `_v1` 이 없으면 "서비스 없음".
- 구가 있는 시(수원·성남·고양 등)는 시군구 코드가 구마다 다르고 Nominatim 이 구를 안 줄 때가 있다. `sggCodes()` 가 법정동코드 API 로 그 시의 구 코드를 모두 모아 구마다 부른다(`myRegion().full`).
- TAGO 지하철 시간표는 평일·토·일(`dailyTypeCode` 01·02·03)만 구분한다. 공휴일은 평일 시간표로 나온다.
- 서울 열린데이터광장은 오류를 JSON 요청에도 XML 로 준다(`<RESULT><MESSAGE>`).
- 도로공사 API 는 User-Agent 없는 요청(curl 기본)에 400 을 준다. 브라우저에서는 문제없다.
- 도로공사 원본 좌표에 오류가 있다(예: 홍천(양양)휴게소가 부산 좌표). 원본 문제라 그대로 둔다.
- 주차 알림은 페이지가 열려 있을 때만 동작한다(1분 주기 폴링, 만차→자리 생김 / 3대 이하로 감소).
- 내 위치는 `board.loc`(기본 서울시청). 바뀌면 `locChanged()` 가 주차·주유소·휴게소를 다시 그린다.
- 공개 배포(GitHub Pages 등) 시 키가 브라우저에 남으므로 개인용으로만 쓰거나 프록시(Cloudflare Workers)를 둔다.

## 저장소·관례

- GitHub: `stepersjmj-hash/toy_list` (공개), 기본 브랜치 `main`.
- 배포: GitHub Pages — `main` 브랜치 루트를 그대로 서빙. `main` 에 푸시하면 1~2분 뒤 https://stepersjmj-hash.github.io/toy_list/ 에 반영된다(별도 빌드 없음).
- Pages 는 https 라서 http 전용 API(서울 버스·주차·지하철)와 `/proxy/…`(주유소·브이월드)가 동작하지 않는다. 화면 상단 `#httpsNote` 로 안내한다. 전체 기능은 `python server.py` 로 쓴다.
- 공개 저장소이므로 인증키·내부 주소·개인정보를 넣지 않는다.
- 커밋 메시지는 한글 한 줄 요약(무엇을 추가·수정했는지).
- 사용자용 설명은 `README.md`. 카드·키·실행 방법이 바뀌면 함께 고친다.
- 인증키는 어떤 파일에도 넣지 않는다(코드에 있는 `sample`·`test` 는 각 기관의 공개 샘플 키).

## 관련 저장소

- `mjmap` — 같은 오피넷 주유소 API 를 Python 프록시(`proxy.py`, 키를 서버 `.env` 에 보관, KATEC 변환 `coordinates.py`)로 쓰는 지도 프로젝트. 이 보드를 외부에 배포하게 되면 그쪽 프록시·NAS 배포 방식을 재사용할 수 있다.
