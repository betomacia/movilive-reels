import sys; sys.argv=['x','none']
import importlib.util
spec=importlib.util.spec_from_file_location('L','/home/claude/flipa3d/flipa_llaveros_v2.py'); L=importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
from PIL import Image, ImageDraw
img=L.background(3.0); ov=Image.new('RGBA',(L.W,L.H),(0,0,0,0))
# foto central (zona segura 3:4: y 240-1680)
L.photo_card(ov,'camila',(60,180,840,1567),540,1010,0.78,-3)
L.pill_text(ov,'LLAVEROS',L.F_BIG,540,330,L.NAVY,L.YEL,1.0,-3)
L.pill_text(ov,'QUE FLIPAN',L.F_T1,540,500,L.WHITE,L.COR,1.0,3)
L.pill_text(ov,'¡Con tu nombre!',L.F_T2,560,1580,L.WHITE,L.NAVY,1.0,-2)
cube=L.draw_cube(260); L.paste_center(ov,cube,880,1330,1.0,10)
L.small_logo(ov,1.0)
img.alpha_composite(ov); img.convert('RGB').save('/home/claude/flipa3d/flipa3d_llaveros_portada_v1.jpg',quality=90)
