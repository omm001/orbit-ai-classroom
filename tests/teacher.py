"""Run the guided class in Chromium. Add --ai to exercise the private model."""
import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


FIRST = "A living boundary"
SECOND = "Instructions in the nucleus"
SOURCE = "glucose needs a transport protein"
QUESTION = "Why does glucose need a transporter to enter the cell?"
CORRECT = "Fewer glucose transporters at the surface"


def run(browser, base, ai, width):
    page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
    page.set_default_timeout(20000)
    errors, requests = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: requests.append(req.url))
    stage = page.locator("#teacherStage")

    def go(action):
        page.locator(f'[data-go="{action}"]:visible').first.click()

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width

    def turn(mode, action):
        if not ai:
            action()
            return
        with page.expect_response(
            lambda res: urlsplit(res.url).path == "/api/teacher" and res.request.method == "POST",
            timeout=250000,
        ) as event:
            action()
        response = event.value
        sent = response.request.post_data_json
        assert sent["mode"] == mode and sent["title"] == FIRST, sent
        assert SOURCE in sent["body"].lower()
        if mode == "question":
            assert sent["question"] == QUESTION
        if mode == "review":
            assert sent["correct"] == CORRECT and sent["answer"] == "More oxygen outside"
        result = response.json()
        assert response.ok and result.get("text", "").strip(), result
        expect(stage).to_contain_text(result["text"].strip()[:40], timeout=20000)
        assert not errors, errors
        print(f"PASS private teacher {mode}", flush=True)

    try:
        page.goto(base.rstrip("/") + ("/" if ai else "/Orbit.html"))
        if not ai:
            page.context.set_offline(True)
            requests.clear()
        go("pick:AI Teacher")
        turn("teach", lambda: go("use:cell"))
        expect(stage).to_contain_text(FIRST)
        expect(stage).to_contain_text(SOURCE)
        fits()
        before = stage.inner_text()
        turn("simplify", lambda: go("guide:simple"))
        assert stage.inner_text() != before, "Simplify did not change the teacher's response"
        form = page.locator("#teacherAsk")
        form.locator('[name="question"]').fill(QUESTION)
        before = stage.inner_text()
        turn("question", lambda: form.locator('button[type="submit"]').click())
        assert stage.inner_text() != before, "No response to the student's question"
        go("guide:check")
        expect(stage).to_contain_text("Which change would most directly slow glucose entry?")
        fits()
        turn("review", lambda: go("guide:answer:0"))
        expect(stage).to_contain_text(CORRECT)
        fits()
        if not ai:
            go("guide:retry")
            go("guide:answer:1")
            go("guide:next")
            expect(stage).to_contain_text(SECOND)
            go("tab:Lesson")
            expect(page.locator(".slideBox")).to_contain_text(SECOND)
            go("tab:AI Teacher")
            expect(stage).to_contain_text(SECOND)
            assert not requests, requests
            page.context.set_offline(False)
            page.reload()
            go("open:cell")
            expect(page.locator(".slideBox")).to_contain_text(SECOND)
            go("tab:AI Teacher")
            expect(stage).to_contain_text(SECOND)
            fits()
            print(f"PASS offline teacher, retry, navigation and resume at {width}px", flush=True)
        assert not errors, errors
    except Exception:
        out = Path(__file__).parent / "qa-results"
        out.mkdir(exist_ok=True)
        page.screenshot(path=out / f"teacher-failure-{width}.png", full_page=True)
        print("Browser errors", errors)
        raise
    finally:
        page.context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ai", action="store_true", help="Use the running private Qwen server")
    parser.add_argument("--base", default="http://127.0.0.1:3000")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        try:
            run(browser, args.base, args.ai, 1360)
            if not args.ai:
                run(browser, args.base, False, 390)
        finally:
            browser.close()
