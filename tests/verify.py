"""무음기록 브라우저 검사 — 화면과 사슬이 실제로 동작하는지 확인한다.

실행: python3 tests/verify.py
"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
passed, failed = [], []


def check(name, cond, detail=""):
    (passed if cond else failed).append(name)
    print(("PASS  " if cond else "FAIL  ") + name + (f"  [{detail}]" if detail and not cond else ""))


def add_entry(pg, place, note, chips):
    pg.click("#startBtn")
    pg.fill("#place", place)
    for c in chips:
        pg.click(f"#whatChips button:text-is('{c}')")
    if note:
        pg.fill("#note", note)
    pg.click("#saveBtn")
    pg.wait_for_timeout(150)


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(URL)
    pg.wait_for_timeout(300)

    # 1. 초기 상태
    check("처음에는 기록 0건", "아직 기록이 없습니다" in pg.inner_text("#entryList"))

    # 2. 두 건 기록
    add_entry(pg, "○○역 2번 출구 골목", "어제도 같은 시간에 있었다", ["따라옴", "말을 걸어댐"])
    add_entry(pg, "버스 정류장", "", ["촬영·촬영 시도"])
    count = pg.evaluate("JSON.parse(localStorage.getItem('silent-record/v1')).entries.length")
    check("두 건이 저장소에 들어감", count == 2, f"count={count}")
    check("목록에 2건 표시", pg.locator("#entryList li").count() == 2)

    # 3. 사슬 검증 통과
    pg.click("#verifyBtn")
    out = pg.inner_text("#verifyOut")
    check("사슬 검증 통과", "온전함" in out and "2건" in out, out)

    # 4. 사슬이 앞 지문을 이어받는지 (구조 확인)
    chain = pg.evaluate("""() => {
      const e = JSON.parse(localStorage.getItem('silent-record/v1')).entries;
      return {p0: e[0].prev, link: e[1].prev === e[0].hash, h0: e[0].hash.length};
    }""")
    check("첫 기록은 제네시스에서 시작", chain["p0"] == "0" * 64)
    check("둘째 기록이 첫 지문을 이어받음", chain["link"])
    check("지문은 SHA-256 64자", chain["h0"] == 64, str(chain["h0"]))

    # 5. 변조 감지 — 저장된 기록의 문구를 바꾼다
    pg.evaluate("""() => {
      const db = JSON.parse(localStorage.getItem('silent-record/v1'));
      db.entries[0].note = '바뀐 문장';
      localStorage.setItem('silent-record/v1', JSON.stringify(db));
    }""")
    pg.reload(); pg.wait_for_timeout(200)
    pg.click("#verifyBtn")
    out = pg.inner_text("#verifyOut")
    check("변조된 기록을 1번째에서 잡음", "1번째 기록에서 끊겼" in out, out)

    # 6. 변조된 기록을 지우면 다시 통과해야 한다 (사슬 재계산 아님 = 지운 뒤 남은 것이 온전)
    pg.evaluate("""() => {
      const db = JSON.parse(localStorage.getItem('silent-record/v1'));
      db.entries = db.entries.slice(1);
      db.entries[0].prev = '0'.repeat(64);
      const enc = new TextEncoder();
      localStorage.setItem('silent-record/v1', JSON.stringify(db));
    }""")
    pg.reload(); pg.wait_for_timeout(200)
    pg.click("#verifyBtn")
    out = pg.inner_text("#verifyOut")
    check("지운 뒤 남은 기록은 다시 검증 통과", "온전함" in out, out)

    # 7. 기록서 생성
    pg.click("#reportBtn"); pg.wait_for_timeout(200)
    rep = pg.inner_text("#reportBody")
    check("기록서에 표와 검증 결과가 들어감", "일시" in rep and "사슬 검증" in rep)
    check("기록서에 1건이 실림", pg.locator("#reportBody tbody tr").count() == 1)

    # 8. 내보내기
    with pg.expect_download() as dl:
        pg.click("#exportBtn")
    d = dl.value
    data = json.loads(pathlib.Path(d.path()).read_text())
    check("내보내기 JSON에 기록이 들어감", data.get("app") == "silent-record" and len(data["entries"]) == 1)

    # 9. 접근성: 칩 상태가 aria-pressed 로 바뀐다
    pg.click("#startBtn")
    chip = pg.locator("#whatChips button").first
    chip.click()
    check("칩을 누르면 aria-pressed=true", chip.get_attribute("aria-pressed") == "true")
    chip.click()
    check("다시 누르면 aria-pressed=false", chip.get_attribute("aria-pressed") == "false")

    # 10. 필수값 검사 — 아무것도 안 고르고 저장하면 막힌다
    pg.fill("#place", "테스트")
    pg.click("#saveBtn")
    msg = pg.inner_text("#saveMsg")
    check("무슨 일을 안 고르면 저장을 막음", "하나 이상" in msg, msg)
    n = pg.evaluate("JSON.parse(localStorage.getItem('silent-record/v1')).entries.length")
    check("막힌 입력은 저장되지 않음", n == 1, f"count={n}")

    # 11. 새로고침해도 남아 있다
    pg.reload(); pg.wait_for_timeout(200)
    check("새로고침 후에도 기록 유지", pg.locator("#entryList li").count() == 1)

    b.close()

print(f"\n{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
