"""Build a portable browser review from the maintained Python counting module."""
import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.flower import analyze, annotate

THRESHOLDS = (0.10, 0.25, 0.90, 0.96)
CSS = """
*{box-sizing:border-box}body{margin:0;background:#f8f6fa;color:#322b3b;font:15px/1.5 system-ui,sans-serif}
main{max-width:1120px;margin:auto;padding:28px 24px}header{border-bottom:1px solid #ded5e6;padding:12px 0 22px}
.brand{font-size:12px;letter-spacing:2px;color:#784a86;font-weight:750}h1{font-size:clamp(28px,5vw,44px);line-height:1.12;margin:9px 0}h2{font-size:19px;margin:0 0 10px}
p{margin:7px 0}.notice{background:#eee5f2;padding:12px 15px;border-radius:8px;margin:16px 0;color:#62426e}
.controls{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0}.card,section{background:white;border:1px solid #e1dbe6;border-radius:12px;padding:17px}
label{display:block;font-weight:650}select{font:inherit;margin-top:8px;width:100%;padding:10px;border:1px solid #bba8c7;border-radius:7px;background:white;color:#322b3b}
.value{font-size:36px;font-weight:800;line-height:1.2;color:#684076}.small{color:#74687e;font-size:13px}
.images{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}img{width:100%;display:block;border-radius:7px;border:1px solid #e1dbe6}
figcaption{font-size:13px;margin:8px 0 0;color:#74687e}section{margin:12px 0}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:9px;border-bottom:1px solid #ebe4ee}
a{color:#714584}footer{font-size:12px;color:#74687e;margin-top:18px}
@media(max-width:680px){main{padding:14px 12px}.images{grid-template-columns:1fr}.controls{grid-template-columns:1fr}.card,section{padding:12px}}
"""


def image_uri(image):
    buf = BytesIO()
    image.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    fixture = ROOT / "examples/predictions.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))["predictions"]
    with Image.open(ROOT / "examples/synthetic_flowers.png") as original:
        source = original.convert("RGB")
    rows = []
    for threshold in THRESHOLDS:
        result = analyze(data, source.size, threshold)
        overlay = annotate(source, result)
        rows.append({"threshold": threshold, "result": result, "overlay": image_uri(overlay)})
    summary = {"scope": "Supplied fictional boxes; no neural inference or real-photo accuracy.",
               "source_sha256": hashlib.sha256((ROOT/"examples/synthetic_flowers.png").read_bytes()).hexdigest(),
               "predictions_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest(),
               "thresholds": [{"threshold": r["threshold"], **r["result"]} for r in rows]}
    (output / "review-results.json").write_text(json.dumps(summary, indent=2) + "\n")
    payload = json.dumps(rows, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    html = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Flower count / interactive review</title><style>""" + CSS + """</style><body><main>
<header><div class="brand">COMPUTER VISION / INTERACTIVE REVIEW</div><h1>How confidence changes a count</h1>
<p>Inspect the same detection records at different confidence thresholds, without sending an image to an external service.</p></header>
<div class="notice">Generated illustration and supplied fictional detections. All overlays and counts below were computed by the Python application before this page was built; no live model is running.</div>
<div class="controls"><div class="card"><label for="threshold">Minimum confidence</label><select id="threshold">
<option value="0">0.10 — include low-confidence box</option><option value="1" selected>0.25 — default</option><option value="2">0.90 — strict</option><option value="3">0.96 — none retained</option></select>
<p class="small">Choose a preset to inspect actual precomputed Python results.</p></div><div class="card"><div class="small">Retained detections</div><div class="value" id="count" aria-live="polite"></div><p class="small" id="summary"></p></div></div>
<div class="images"><figure class="card"><h2>Input illustration</h2><img alt="Generated flower illustration" src='""" + image_uri(source) + """'><figcaption>Fictional 640 × 360 input.</figcaption></figure>
<figure class="card"><h2>Filtered detection overlay</h2><img id="overlay" alt="Overlay produced by the maintained Python annotation code"><figcaption>Actual output for the selected threshold.</figcaption></figure></div>
<section><h2>Retained boxes</h2><table><thead><tr><th>Class</th><th>Confidence</th><th>Pixel bounds</th></tr></thead><tbody id="rows"></tbody></table><p><a href="review-results.json">Download machine-readable results</a></p></section>
<footer>No accuracy claim, no credentials, no external requests. This page presents precomputed outputs and does not implement a detector.</footer></main>
<script>const variants=""" + payload + """;
const choose=document.getElementById('threshold');
function render(){
  const item=variants[Number(choose.value)], r=item.result;
  document.getElementById('count').textContent=r.count;
  document.getElementById('summary').textContent=Object.entries(r.class_counts).map(([k,v])=>k+': '+v).join(' · ')||'No detections retained';
  document.getElementById('overlay').src=item.overlay;
  const tbody=document.getElementById('rows');tbody.replaceChildren();
  for(const d of r.detections){const row=document.createElement('tr');for(const v of [d.class,d.confidence.toFixed(2),d.box.join(', ')]){const cell=document.createElement('td');cell.textContent=v;row.append(cell)}tbody.append(row)}
}
choose.addEventListener('change',render);render();</script></body></html>"""
    (output / "review.html").write_text(html, encoding="utf-8")
    print("FLOWER_REVIEW", json.dumps({"counts":[r["result"]["count"] for r in rows], "thresholds":list(THRESHOLDS)}))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    build(parser.parse_args().output)
