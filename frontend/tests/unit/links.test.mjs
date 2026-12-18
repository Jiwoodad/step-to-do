// 링크·장소 도우미
import { test } from "node:test";
import assert from "node:assert/strict";
import { isHttpUrl, mapSearchUrl, normalizeUrlInput, urlHost } from "../../js/links.js";

test("입력한 주소 다듬기: 빈 값은 null, 도메인만 쓰면 https://를 붙인다", () => {
  assert.equal(normalizeUrlInput("   "), null);
  assert.equal(normalizeUrlInput(" example.com "), "https://example.com");
  assert.equal(normalizeUrlInput("example.com:8080/a?b=1"), "https://example.com:8080/a?b=1");
  assert.equal(normalizeUrlInput("http://example.com"), "http://example.com");
  for (const raw of ["javascript:alert(1)", "javascript:a.b", "mailto:a@example.com", "a@example.com", "그냥 글자"]) {
    assert.equal(normalizeUrlInput(raw), raw, "주소가 아니면 바꾸지 않는다");
    assert.equal(isHttpUrl(raw), false, raw);
  }
});

test("http(s) 주소만 링크로 인정", () => {
  for (const ok of ["http://localhost:3000", "https://example.com/한글?q=1#a", "HTTPS://EXAMPLE.COM"]) assert.equal(isHttpUrl(ok), true, ok);
  for (const bad of [null, undefined, "", "https://", "https:example.com", "ftp://example.com", "data:text/html,x", " javascript:alert(1)"]) {
    assert.equal(isHttpUrl(bad), false, String(bad));
  }
});

test("목록용 호스트 이름과 지도 검색 주소", () => {
  assert.equal(urlHost("https://www.example.com/a/b"), "example.com");
  assert.equal(urlHost("이상한 값"), "이상한 값");
  assert.equal(mapSearchUrl("강남역 A/B?"), "https://map.kakao.com/link/search/%EA%B0%95%EB%82%A8%EC%97%AD%20A%2FB%3F");
});
