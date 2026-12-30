import flipa_comedero_v1 as C
from PIL import Image
# Comedero
img=C.background(3.0); ov=Image.new('RGBA',(C.W,C.H),(0,0,0,0))
C.photo_card(ov,3.0,C.FULL,540,1010,0.78,-3)
C.pill_text(ov,'COKI…',C.F_BIG,540,330,C.NAVY,C.YEL,1.0,-3)
C.pill_text(ov,'¡YA TIENE EL SUYO!',C.F_T2,540,500,C.WHITE,C.COR,1.0,3)
C.pill_text(ov,'Comedero con su nombre',C.F_T3,560,1580,C.WHITE,C.NAVY,1.0,-2)
C.paste_center(ov,C.draw_cube(260),880,1330,1.0,10)
C.small_logo(ov,1.0)
img.alpha_composite(ov); img.convert('RGB').save('flipa3d_comedero_portada_v1.jpg',quality=90)
# Presentación
img=C.background(5.0); ov=Image.new('RGBA',(C.W,C.H),(0,0,0,0))
C.pill_text(ov,'¡HOLA,',C.F_T1,540,330,C.WHITE,C.NAVY,1.0,-3)
C.pill_text(ov,'SOY FLIPA!',C.F_BIG,540,490,C.NAVY,C.YEL,1.0,3)
for name,x,y,r in [('llaveros',270,880,-6),('lampara',810,880,6),('maceta',270,1260,4),('comedero',810,1260,-4)]:
    C.paste_center(ov,C.card(name,380),x,y,1.0,r)
C.paste_center(ov,C.draw_cube(300),540,1070,1.0,0)
C.pill_text(ov,'Diseñamos lo que te flipa',C.F_T3,540,1580,C.WHITE,C.COR,1.0,-2)
C.small_logo(ov,1.0)
img.alpha_composite(ov); img.convert('RGB').save('flipa3d_presentacion_portada_v1.jpg',quality=90)
