from PIL import Image,ImageDraw
im=Image.new('RGBA',(256,256))
d=ImageDraw.Draw(im)
d.rounded_rectangle((4,4,252,252),62,fill='#17213A')
d.rounded_rectangle((39,44,217,212),41,fill='#8264FF')
d.polygon([(100,83),(100,177),(176,130)],fill='white')
d.polygon([(199,17),(207,41),(230,49),(207,56),(199,79),(191,56),(168,49),(191,41)],fill='#7FFFD7')
im.save('windows/rainy.ico',sizes=[(n,n) for n in (16,24,32,48,64,128,256)])
