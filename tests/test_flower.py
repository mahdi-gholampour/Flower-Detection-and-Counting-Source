import sys
import unittest
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.flower import analyze, annotate


def det(**kwargs):
    row=dict(x=50,y=40,width=20,height=20,confidence=.9,**{'class':'flower'})
    row.update(kwargs)
    return row


class FlowerTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(analyze([], (100,80))['count'],0)
    def test_center_conversion(self):
        self.assertEqual(analyze([det()],(100,80))['detections'][0]['box'],[40,30,60,50])
    def test_clipping(self):
        self.assertEqual(analyze([det(x=1,y=1)],(100,80))['detections'][0]['box'],[0,0,11,11])
    def test_right_bottom_clipping(self):
        self.assertEqual(analyze([det(x=99,y=79)],(100,80))['detections'][0]['box'],[89,69,100,80])
    def test_outside_removed(self):
        self.assertEqual(analyze([det(x=-20)],(100,80))['count'],0)
    def test_confidence(self):
        self.assertEqual(analyze([det(confidence=.1),det(confidence=.25)],(100,80))['count'],1)
    def test_class_counts(self):
        self.assertEqual(analyze([det(),det(**{'class':'rose'}),det()],(100,80))['class_counts'],{'flower':2,'rose':1})
    def test_bad_values(self):
        for row in [det(width=0),det(confidence=2),det(x=float('nan')),det(y=True),det(**{'class':''})]:
            with self.subTest(row=row),self.assertRaises(ValueError):
                analyze([row],(100,80))
    def test_bad_threshold(self):
        with self.assertRaises(ValueError):analyze([],(100,80),-1)
    def test_bad_image_size(self):
        with self.assertRaises(ValueError):analyze([],(0,80))
    def test_overlay(self):
        image=Image.new('RGB',(100,80),'black')
        result=analyze([det()],image.size)
        out=annotate(image,result)
        self.assertEqual(out.size,image.size)
        self.assertEqual(image.getpixel((40,30)),(0,0,0))
        self.assertEqual(out.getpixel((40,30)),(255,75,75))
    def test_invalid_predictions(self):
        with self.assertRaises(ValueError):analyze({},(100,80))

if __name__=='__main__':unittest.main()
