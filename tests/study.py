"""Regression tests for Orbit in an isolated Chromium profile, through visible controls."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import sys
import json
import time

host = sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:3000/Orbit.html"
out=Path(__file__).resolve().parent / "qa-results"
out.mkdir(exist_ok=True)
errors = []
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    p=browser.new_page(viewport={"width":1360,"height":900}, accept_downloads=True, reduced_motion="reduce")
    p.set_default_timeout(20000)
    p.on("pageerror", lambda err: errors.append(str(err)))
    def go(action):
        p.locator(f'[data-go="{action}"]:visible').first.click()
    def check(selector,txt):
        expect(p.locator(selector).first).to_contain_text(txt,timeout=10000)
    def submit(selector):
        p.locator(f'{selector} button[type="submit"]').click()
    def backup():
        go('settings')
        with p.expect_download() as download:
            go('backup')
        download.value.save_as(out / 'backup.json')
        return json.loads((out / 'backup.json').read_text())
    try:
        p.goto(host)
        go("open:cell")
        check(".slideBox","A living boundary")
        go("next")
        check(".slideBox","Instructions in the nucleus")
        go("prev")
        go('role:Coach')
        p.locator('#ask textarea').fill('What does glucose need?')
        submit('#ask')
        check('#chatlog','Hint from the lesson')
        go('discuss')
        for speaker in ['Classmate','Coach','Tutor']:
            check('#chatlog', speaker)
        expect(p.locator('#chatlog .bubble')).to_have_count(6)
        print('PASS slide navigation and three-role discussion')
        go('tab:Quiz')
        for question,answer in enumerate([0,2,0,3,1]):
            go('answer:'+str(answer))
            if question == 0:
                go('why')
                check('#chatlog', 'Fewer glucose transporters at the surface')
                check('#chatlog', 'Glucose needs a transport protein to cross the lipid barrier efficiently.')
                go('tab:Quiz')
            go('continueQuiz')
        check('main','4 / 5')
        go('retry:cell')
        check('main','Question 1 of 1')
        go('answer:1')
        go('continueQuiz')
        check('main','1 / 1')
        expect(p.locator('[data-go="retry:cell"]')).to_have_count(0)
        print('PASS quiz scoring and retry only missed concepts')
        go('tab:Flashcards')
        start=int(time.time()*1000)
        for rate in [0,1,2,1,2]:
            go('flip');go(f'rate:{rate}')
        check('main','Review complete')
        go('Practice')
        check('main','0 cards due')
        go('Home')
        go('new')
        go('example')
        p.locator('#composer [name=title]').fill('River <basin> & Clouds')
        submit('#composer')
        check('h1','River <basin> & Clouds')
        go('editSlide')
        p.locator('#editing [name=title]').fill('My custom slide')
        submit('#editing')
        check('.slideBox','My custom slide')
        go('tab:Notes')
        p.fill('#memo','Some personal notes.')
        data=backup()
        info=data['log']['cell']
        for key,lim in enumerate([600000,86400000,345600000]):
            assert abs(info['reviews'][str(key)]['due']-start-lim)<30000
        assert info['miss']==[] and [q['right'] for q in info['tries']]==[4,1]
        assert len(info['chat'])==8 and 'Glucose needs a transport protein' in info['chat'][-1]['text']
        print('PASS custom notes, editing, backup download and 10-minute/1-day/4-day scheduling')
        uid=data['last']
        go('Library')
        go('open:'+uid)
        go('delete')
        go('remove')
        expect(p.locator('[data-go="open:'+uid+'"]')).to_have_count(0)
        go('settings')
        p.get_by_text('Restore a backup',exact=True).click()
        p.locator('#restoreFile').set_input_files(out / 'backup.json')
        p.wait_for_function("() => document.querySelector('#restoreText').value.length > 100")
        go('restore')
        p.reload()
        go('open:'+uid)
        check('.slideBox','My custom slide')
        go('tab:Notes')
        expect(p.locator('#memo')).to_have_value('Some personal notes.')
        go('Progress')
        check('main','83%')
        print('PASS backup restore, reload, notes and progress')
        assert not errors, errors
    except Exception:
        print('Browser errors',errors)
        print('Current view',p.locator('main').inner_text()[:1500])
        p.screenshot(path=out/'failure.png',full_page=True)
        raise
    finally:
        browser.close()
