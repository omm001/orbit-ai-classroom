import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import time,json,sys
root=Path(__file__).parent/'qa-results'
root.mkdir(exist_ok=True)
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:3000/'
with sync_playwright() as b:
    browser=b.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    p=browser.new_page(viewport={'width':1380,'height':910},reduced_motion="reduce")
    p.set_default_timeout(15000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url)
    def click(k):
        p.locator(f'[data-go="{k}"]:visible').first.click()
    def ask(question):
        p.locator('#ask textarea').fill(question)
        t=time.time()
        with p.expect_response(lambda r:'/api/teach' in r.url,timeout=180000) as resp:
            p.locator('#ask [type=submit]').click()
        answer=resp.value.json()
        print('Tutor',round(time.time()-t,1),answer,flush=True)
        assert resp.value.ok
        expect(p.locator('#chatlog')).to_contain_text(answer['text'][:45])
        assert not errors,errors
        return answer['text']
    click('open:cell')
    expect(p.locator('main')).to_contain_text('Orbit AI')
    answer=ask('Why does glucose need a transporter to cross the cell membrane?')
    assert 'glucose' in answer.lower()
    p.screenshot(path=root/'ai-tutor.png',full_page=True)
    click('Home')
    click('new')
    p.locator('#composer [name=title]').fill('Water on the move')
    p.locator('#composer [name=notes]').fill('The Sun provides energy for liquid water to change into water vapor through evaporation. Condensation happens when water vapor cools and becomes liquid droplets. Clouds are made up of such tiny water droplets. In precipitation, water falls back to Earth as rain, snow, or hail.')
    p.locator('#composer [name=method]').select_option('ai')
    p.locator('#composer [name=count]').select_option('2')
    t=time.time()
    with p.expect_response(lambda r:'/api/lesson' in r.url,timeout=220000) as resp:
        p.locator('#composer [type=submit]').click()
    plan=resp.value.json()
    print('Lesson',round(time.time()-t,1),plan,flush=True)
    assert resp.value.ok and len(plan['slides'])==2,plan
    expect(p.locator('.slideBox')).to_contain_text(plan['slides'][0]['title'])
    p.screenshot(path=root/'ai-slides.png',full_page=True)
    click('tab:Quiz')
    quiz=p.locator('.choice')
    correct=plan['slides'][0]['answer']
    assert quiz.count()==3
    for i in range(3):
        if quiz.nth(i).inner_text().strip().split('. ',1)[-1].strip()!=correct:
            quiz.nth(i).click()
            break
    with p.expect_response(lambda r:'/api/teach' in r.url,timeout=180000) as resp:
        click('why')
    review=resp.value.json()
    print('Mistake explanation',review,flush=True)
    assert resp.value.ok
    assert correct in review['text']
    expect(p.locator('#chatlog')).to_contain_text('passage from the lesson')
    expect(p.locator('#chatlog')).to_contain_text(correct)
    click('tab:Quiz')
    click('continueQuiz')
    expect(p.locator('main')).to_contain_text('Question 2 of 2')
    click('settings')
    click('disconnect')
    p.reload()
    click('open:cell')
    expect(p.locator('main')).to_contain_text('On device')
    browser.close()
    assert not errors,errors
    print('Private AI tests passed',flush=True)
