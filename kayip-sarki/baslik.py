from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='../40-hayvan/Baloo2-Bold.ttf'
def yap(L,o):
    W,H=1920,1080; im=Image.new('RGBA',(W,H)); g=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); q=ImageDraw.Draw(g)
    for s,b,y,r in L:
        f=ImageFont.truetype(F,b); w=d.textlength(s,font=f); x=(W-w)/2
        q.text((x,y+8),s,font=f,fill=(20,40,20,190),stroke_width=b//9,stroke_fill=(20,40,20,190)); d.text((x,y),s,font=f,fill=r,stroke_width=b//13,stroke_fill=(74,38,12,255))
    Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)),im).save(o)
yap([('EKİN',210,250,(255,214,74,255)),('ve Sihirli Ormanın Kayıp Şarkısı',98,530,(255,250,232,255))],'/opt/yz/baslik.png'); yap([('SON',230,370,(255,226,120,255))],'/opt/yz/son.png')
