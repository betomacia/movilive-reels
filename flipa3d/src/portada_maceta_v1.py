import flipa_maceta_v1 as M
from PIL import Image
img=M.background(3.0); ov=Image.new('RGBA',(M.W,M.H),(0,0,0,0))
M.photo_card(ov,(80,140,820,1456),540,1010,0.78,-3)
M.pill_text(ov,'MACETAS',M.F_BIG,540,330,M.NAVY,M.YEL,1.0,-3)
M.pill_text(ov,'CON CARA… ¡Y ACTITUD!',M.F_T2,540,500,M.WHITE,M.COR,1.0,3)
M.pill_text(ov,'¡Tú eliges color y tamaño!',M.F_T3,560,1580,M.WHITE,M.NAVY,1.0,-2)
M.paste_center(ov,M.draw_cube(260),880,1330,1.0,10)
M.small_logo(ov,1.0)
img.alpha_composite(ov); img.convert('RGB').save('flipa3d_maceta_portada_v1.jpg',quality=90)
