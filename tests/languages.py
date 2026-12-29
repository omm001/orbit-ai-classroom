"""Exercise the offline classes and, with --ai, multilingual tutoring from personal notes."""
import argparse
import json
import os
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


LANGUAGES = {"English", "Hindi", "Hinglish"}
DEVANAGARI = re.compile(r"[\u0900-\u097f]")
ROMAN_HINDI = re.compile(r"\b(hai|hain|hota|hoti|ko|ke|ki|ka|mein|me|se|aur|liye)\b", re.I)


def run(browser, base, width):
    page = browser.new_page(viewport={"width": width, "height": 900},
                            reduced_motion="reduce", accept_downloads=True)
    page.set_default_timeout(20000)
    url = base.rstrip("/") + "/Orbit.html"
    errors, requests = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    stage = page.locator("#teacherStage")
    explanation = stage.locator(".teacherText")

    def go(action):
        page.locator(f'[data-go="{action}"]:visible').first.click()

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width

    def languages(selector):
        control = page.locator(selector)
        expect(control).to_be_visible()
        options = control.locator("option").evaluate_all("items => items.map(o => o.value)")
        assert LANGUAGES.issubset(options), (selector, options)
        return control

    def check_language(language):
        expect(languages("#teacherLang")).to_have_value(language)
        if language == "Hindi":
            expect(explanation).to_contain_text(DEVANAGARI)
        else:
            expect(explanation).to_contain_text(
                ROMAN_HINDI if language == "Hinglish" else "glucose needs a transport protein"
            )
            expect(explanation).not_to_contain_text(DEVANAGARI)
        fits()

    try:
        response = page.goto(url)
        assert response.ok
        # Replay the saved document for the reload so the entire test can stay offline.
        html = response.body()
        page.route(url, lambda route: route.fulfill(body=html, content_type="text/html; charset=utf-8"))
        page.context.set_offline(True)
        page.on("request", lambda req: requests.append(req.url)
                if not (req.is_navigation_request() and req.url == url) else None)
        languages("#homeLang").select_option("Hindi")
        fits()
        go("pick:AI Teacher")
        go("use:cell")
        check_language("Hindi")
        go("settings:setup")
        setup = page.locator("#localTutorGuide")
        expect(setup).to_have_js_property("open", True)
        expect(setup).to_contain_text("python3 start.py")
        expect(setup).to_contain_text(DEVANAGARI)
        expect(setup.locator("a").first).to_have_attribute("href", re.compile("main.zip$"))
        fits()
        go("return")
        check_language("Hindi")
        for language in ("English", "Hinglish"):
            page.locator("#teacherLang").select_option(language)
            check_language(language)

        go("guide:check")
        expect(stage.locator("h3.pre")).to_contain_text(ROMAN_HINDI)
        go("guide:answer:1")
        expect(stage.locator('[data-go="guide:answer:1"].good')).to_be_visible()
        fits()
        go("guide:next")
        expect(stage.locator('[data-go="guide:topic:1"]')).to_have_attribute("aria-current", "step")
        go("settings")
        with page.expect_download() as event:
            go("backup")
        path = event.value.path()
        log = json.loads(Path(path).read_text(encoding="utf-8"))["log"]["cell"]
        first = log["teacher"]["0"]
        assert first["done"] and first["first"] == first["last"] == 1
        assert log["i"] == 1 and 0 in log["seen"] and not log["miss"]

        page.reload()
        expect(languages("#homeLang")).to_have_value("Hinglish")
        go("pick:AI Teacher")
        go("use:cell")
        expect(stage.locator('[data-go="guide:topic:1"]')).to_have_attribute("aria-current", "step")
        expect(stage.locator('[data-go="guide:topic:0"] .done')).to_be_visible()
        check_language("Hinglish")
        page.locator("#teacherLang").select_option("Hindi")
        check_language("Hindi")
        go("guide:topic:0")
        go("guide:check")
        expect(stage.locator("h3.pre")).to_contain_text(DEVANAGARI)
        expect(stage.locator('[data-go="guide:answer:1"].good')).to_be_visible()
        fits()
        go("Home")
        expect(languages("#homeLang")).to_have_value("Hindi")
        go("new")
        expect(languages("#lessonLang")).to_have_value("Hindi")
        fits()
        assert not requests, requests
        assert not errors, errors
        print(f"PASS offline teaching languages, quiz, backup and resume at {width}px", flush=True)
    except Exception:
        out = Path(__file__).parent / "qa-results"
        out.mkdir(exist_ok=True)
        page.screenshot(path=out / f"languages-failure-{width}.png", full_page=True)
        print("Browser errors", errors, "Unexpected requests", requests)
        raise
    finally:
        page.context.close()


def run_ai(browser, base):
    """Translate notes and ask the actual local teacher for two new answers."""
    page = browser.new_page(viewport={"width": 1200, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(30000)
    try:
        page.goto(base.rstrip("/") + "/")
        page.locator("#homeLang").select_option("Hindi")
        page.locator('[data-go="new"]:visible').first.click()
        form = page.locator("#composer")
        form.locator("[name=title]").fill("Photosynthesis")
        form.locator("[name=notes]").fill(
            "Plants use sunlight to make food from carbon dioxide and water. "
            "During photosynthesis, plants release oxygen."
        )
        form.locator("[name=guided]").check()
        form.locator("[type=submit]").click()
        for lang, question, pattern in [
            ("Hindi", "पौधों को सूरज की रोशनी क्यों चाहिए?", DEVANAGARI),
            ("Hinglish", "Plants ko sunlight kyun chahiye?", ROMAN_HINDI),
        ]:
            page.locator("#teacherLang").select_option(lang)
            reply = page.locator(".teacherText")
            expect(reply).to_contain_text(pattern, timeout=60000)
            page.locator("#teacherAsk input").fill(question)
            with page.expect_response(lambda r: r.url.endswith("/api/teacher"), timeout=250000) as event:
                page.locator('#teacherAsk button[type="submit"]').click()
            response = event.value
            assert response.request.post_data_json["language"] == lang
            result = response.json()
            assert response.ok and pattern.search(result.get("text", "")), result
            if lang == "Hinglish":
                assert not DEVANAGARI.search(result["text"]), result
            expect(reply).to_contain_text(result["text"].strip()[:40])
            print(f"PASS private {lang} lesson and generated answer", flush=True)
        assert not errors, errors
    finally:
        page.context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:3000")
    parser.add_argument("--ai", action="store_true", help="Also test local translation and Qwen")
    args = parser.parse_args()
    with sync_playwright() as pw:
        chromium = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        try:
            for viewport_width in (1360, 390):
                run(chromium, args.base, viewport_width)
            if args.ai:
                run_ai(chromium, args.base)
        finally:
            chromium.close()
