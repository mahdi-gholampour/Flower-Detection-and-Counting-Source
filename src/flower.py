"""Validate center-format object detections and annotate an RGB image."""
import argparse
import json
from collections import Counter
from math import floor, ceil, isfinite
from pathlib import Path
from PIL import Image, ImageDraw


def analyze(predictions, image_size, min_confidence=0.25):
    if type(min_confidence) not in (float, int) or not 0 <= min_confidence <= 1:
        raise ValueError('Invalid confidence threshold')
    if not isinstance(predictions, list):
        raise ValueError('predictions must be a list')
    width, height = image_size
    if width <= 0 or height <= 0:
        raise ValueError('Invalid image dimensions')
    retained = []
    for row in predictions:
        if not isinstance(row, dict):
            raise ValueError('Detection must be an object')
        label = row.get('class')
        values = [row.get(k) for k in ('x', 'y', 'width', 'height', 'confidence')]
        if not isinstance(label, str) or not label.strip() or any(type(v) not in (int, float) or not isfinite(v) for v in values):
            raise ValueError('Invalid detection')
        x, y, w, h, score = values
        if w <= 0 or h <= 0 or not 0 <= score <= 1:
            raise ValueError('Invalid box dimensions or confidence')
        if score < min_confidence:
            continue
        x1, y1 = max(0, floor(x-w/2)), max(0, floor(y-h/2))
        x2, y2 = min(width, ceil(x+w/2)), min(height, ceil(y+h/2))
        if x1 >= x2 or y1 >= y2:
            continue
        retained.append({'class':label.strip(), 'confidence':score, 'box':[x1,y1,x2,y2]})
    counts = dict(sorted(Counter(d['class'] for d in retained).items()))
    return {'count':len(retained), 'class_counts':counts, 'detections':retained}


def annotate(image, result):
    out = image.convert('RGB')
    draw = ImageDraw.Draw(out)
    for d in result['detections']:
        x1,y1,x2,y2 = d['box']
        draw.rectangle((x1,y1,x2-1,y2-1), outline='#ff4b4b', width=3)
        # ASCII labels avoid assuming a particular Unicode font is installed.
        text = f"{d['class']} {d['confidence']:.2f}".encode('ascii','replace').decode()
        draw.text((x1,max(0,y1-14)),text,fill='#ffffff',stroke_width=1,stroke_fill='#181818')
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',type=Path)
    parser.add_argument('predictions',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--min-confidence',type=float,default=.25)
    args=parser.parse_args()
    with Image.open(args.image) as image:
        data=json.loads(args.predictions.read_text(encoding='utf-8'))
        result=analyze(data['predictions'],image.size,args.min_confidence)
        args.output.mkdir(parents=True,exist_ok=True)
        annotate(image,result).save(args.output/'annotated.png')
    (args.output/'counts.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    main()
