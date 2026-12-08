from pathlib import Path
import base64
from playwright.sync_api import sync_playwright, expect
from interactive_report import build
path=build()
out=Path("results/browser")
out.mkdir(parents=True,exist_ok=True)
def capture(page,name):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
    data=page.screenshot(path=str(out/(name+".jpg")),type="jpeg",quality=80,full_page=True)
    enc=base64.b64encode(data).decode()
    for i in range(0,len(enc),6000):print(f"CAPTURE {name} {i} {enc[i:i+6000]}")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    page=b.new_page(viewport={"width":1440,"height":900})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.route("http**/*",lambda route:route.abort())
    page.goto(path.resolve().as_uri())
    expect(page.locator("#rows tr")).to_have_count(19)
    expect(page.locator("#name-a")).to_have_text("Real Madrid")
    capture(page,"desktop")
    page.locator("#a").select_option("Atlético Madrid")
    page.locator("#b").select_option("Real Sociedad")
    expect(page.locator("#name-a")).to_have_text("Atlético Madrid")
    page.locator("#order").select_option("goals_minus_xg")
    expect(page.locator("#rows tr").first).to_contain_text("Atlético Madrid")
    capture(page,"comparison")
    page.set_viewport_size({"width":390,"height":844})
    capture(page,"mobile")
    assert not errors,errors
    b.close()
print("Browser companion validation passed")
