// 할 일에 붙이는 링크(url)와 장소(place)를 다루는 도우미.
// 장소는 이름만 저장한다. 좌표·지도 API 키 없이, 누르면 지도 검색 화면을 새 탭으로 연다.

export const URL_MAX = 2048;
export const PLACE_MAX = 100;

/** 지도 서비스를 바꾸려면 이 값과 index.html의 "카카오맵에서 열기" 문구를 고친다. */
const MAP_SEARCH_URL = "https://map.kakao.com/link/search/";

/** 주소처럼 보이지만 http(s)://를 빠뜨린 입력: example.com, example.com:8080/path */
const BARE_DOMAIN = /^[^\s:/?#@]+\.[^\s:/?#@]+(:\d+)?([/?#]|$)/;

/** 입력값을 서버로 보낼 값으로 바꾼다. 비었으면 null, 도메인만 썼으면 https://를 붙인다. */
export function normalizeUrlInput(text) {
  const value = text.trim();
  if (!value) return null;
  return BARE_DOMAIN.test(value) ? `https://${value}` : value;
}

/** http(s) 주소만 링크로 인정한다. javascript: 같은 주소가 클릭되는 링크가 되지 않게 한다. */
export function isHttpUrl(value) {
  if (typeof value !== "string" || !/^https?:\/\//i.test(value)) return false;
  try {
    return Boolean(new URL(value).hostname);
  } catch {
    return false;
  }
}

/** 목록에 보일 짧은 이름: https://www.example.com/a/b → example.com */
export function urlHost(value) {
  return isHttpUrl(value) ? new URL(value).hostname.replace(/^www\./, "") : value;
}

export const mapSearchUrl = (place) => MAP_SEARCH_URL + encodeURIComponent(place);
