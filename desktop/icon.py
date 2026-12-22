from PIL import Image, ImageDraw
im=Image.new('RGBA',(256,256))
d=ImageDraw.Draw(im)
d.rounded_rectangle((6,6,250,250),60,fill='#101f39')
d.rounded_rectangle((43,55,213,201),24,fill='#66e5c8')
d.polygon([(106,89),(106,167),(168,128)],fill='#10213b')
im.save('studio.ico',sizes=[(s,s) for s in (16,24,32,48,64,128,256)])

