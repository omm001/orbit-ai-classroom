from docx import Document
from pptx import Presentation
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright,expect
import os
from pathlib import Path
root=Path(__file__).parent/'qa-results'
root.mkdir(exist_ok=True)
sample=['Mitochondria produce much of the ATP for a cell.', 'Ribosomes read genetic instructions to build proteins.', 'Chlorophyll helps plants absorb sunlight.']
for ext in ('txt','md'):
    (root/f"Botany.{ext}").write_text(('\n' if ext=='txt' else '\n\n').join(sample))
doc=Document()
for t in sample:doc.add_paragraph(t)
doc.save(root/'Botany.docx')
pdf=canvas.Canvas(str(root/'Botany.pdf'))
for t in sample:pdf.drawString(50,700,t);pdf.showPage()
pdf.save()
p=Presentation()
for t in sample:
    s=p.slides.add_slide(p.slide_layouts[1])
    s.shapes.title.text=t
p.save(root/'Botany.pptx')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    page=b.new_page(viewport={'width':1200,'height':800},reduced_motion='reduce')
    page.on('pageerror',lambda e: print('ERROR',e))
    page.on('console',lambda m: print(m.type,m.text[:350]) if m.type in ('error','warning') else None)
    page.on('requestfailed',lambda r:print('requestfailed',r.url,r.failure))
    page.on('response', lambda r:print('PDF engine',r.status,r.url[:100]) if 'pdf' in r.url else None)
    page.set_default_timeout(30000)
    page.goto('http://127.0.0.1:3000/',wait_until='domcontentloaded')
    for ext in ('txt','md','docx','pptx','pdf'):
        try:
            page.reload(wait_until='domcontentloaded')
            page.locator('button[data-go="new"]').click()
            with page.expect_file_chooser() as fc:page.locator('label#drop').click()
            fc.value.set_files(str(root/f'Botany.{ext}'))
            page.wait_for_function("document.querySelector('#fileInfo').innerText.includes('unavailable') || document.querySelector('[name=notes]').value.length>5")
            notes=page.locator('[name=notes]').input_value()
            msg=page.locator('form .error').inner_text()
            print(ext,'notes=',notes,'error',msg)
            assert all(t in notes for t in sample)
            page.locator('button[type=submit]').click()
            expect(page.locator('h1')).to_have_text('Botany')
            for i,t in enumerate(sample):
                expect(page.locator('.slideBox')).to_contain_text(t)
                if i+1<len(sample): page.locator('[data-go=next]').click()
            print(ext,'PASS')
        except Exception as e:
            print(ext,'FAIL',repr(e))
            raise
    b.close()
