import os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
out=Path(__file__).parent/'qa-results'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    p=browser.new_page(accept_downloads=True,reduced_motion="reduce",viewport={'width':1360,'height':900})
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    def go(k):
        p.locator('[data-go="'+k+'"]:visible').first.click(timeout=19000)
    p.goto('http://127.0.0.1:3000/Orbit.html')
    go('new');go('example')
    title='Clouds </script> & Rain'
    p.locator('#composer [name=title]').fill(title)
    p.locator('#composer button[type=submit]').click()
    go('tab:Board');go('explainBoard')
    p.locator('#board').screenshot(path=out/'concept.png')
    go('tab:Notes');p.fill('#memo','only-in-original-file-0819')
    with p.expect_download() as dl:
        go('exportClass')
    target=out/'example.html'
    dl.value.save_as(target)
    content=target.read_text()
    assert 'only-in-original-file-0819' not in content
    p.route('http://127.0.0.1:3000/exported.html',lambda r:r.fulfill(path=str(target),content_type='text/html'))
    p.goto('http://127.0.0.1:3000/exported.html')
    expect(p.locator('h1')).to_have_text(title)
    go('tab:Quiz')
    expect(p.locator('main')).to_contain_text('Question 1 of 6')
    go('tab:Flashcards');go('flip')
    expect(p.locator('main')).to_contain_text('Evaporation')
    go('tab:Notes');expect(p.locator('#memo')).to_have_value('')
    assert not errors,errors
    print('Offline classroom reopened successfully. No private notebook text exported.')
    browser.close()
