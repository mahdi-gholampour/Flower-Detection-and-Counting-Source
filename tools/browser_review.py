import base64
import hashlib
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect


def main():
    root=Path(sys.argv[1]).resolve()
    records=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width,height in [(1280,900),(390,844)]:
            page=browser.new_page(viewport={"width":width,"height":height})
            page.goto((root/"review.html").as_uri())
            expect(page.locator("#count")).to_have_text("3")
            expect(page.locator("#rows tr")).to_have_count(3)
            for value,count in [("0",4),("2",2),("3",0),("1",3)]:
                page.locator("#threshold").select_option(value)
                expect(page.locator("#count")).to_have_text(str(count))
                expect(page.locator("#rows tr")).to_have_count(count)
                assert page.locator("#overlay").evaluate("(e)=>e.complete && e.naturalWidth===640")
            if page.evaluate("document.documentElement.scrollWidth>window.innerWidth"):
                raise RuntimeError("Horizontal overflow")
            name=f"review-{width}.jpg"
            page.screenshot(path=str(root/name),type="jpeg",quality=82,full_page=True)
            data=(root/name).read_bytes()
            records.append({"file":name,"sha256":hashlib.sha256(data).hexdigest()})
            b64=base64.b64encode(data).decode("ascii")
            for i in range(0,len(b64),1000):
                print("FLOWER_CAPTURE",name,b64[i:i+1000])
            page.close()
        browser.close()
    (root/"browser-results.json").write_text(json.dumps({"thresholds":[.1,.25,.9,.96],"counts":[4,3,2,0],"captures":records},indent=2)+"\n")
    print("FLOWER_BROWSER",json.dumps(records))


if __name__=="__main__":
    main()
