from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open('/opt/y2/resim/62.png').convert('RGB').resize((1920,1108),3).crop((0,14,1920,1094)).resize((1280,720),3).filter(ImageFilter.UnsharpMask(2,80,2)).convert('RGBA')
g=Image.new('RGBA',im.size); q=ImageDraw.Draw(g); t=Image.new('RGBA',im.size); d=ImageDraw.Draw(t); F='/home/user/ekin-pekmez-cocuk-animasyon-serisi/40-hayvan/Baloo2-Bold.ttf'
for s,b,y,r in [('DÜŞEN YILDIZ',150,500,(255,218,74,255)),('Ekin ve Gökten',74,-14,(255,255,255,255))]:
    f=ImageFont.truetype(F,b); x=(1280-d.textlength(s,font=f))/2
    q.text((x,y+6),s,font=f,fill=(20,5,50,220),stroke_width=14,stroke_fill=(20,5,50,220)); d.text((x,y),s,font=f,fill=r,stroke_width=9,stroke_fill=(70,20,110,255))
Image.alpha_composite(Image.alpha_composite(im,g.filter(ImageFilter.GaussianBlur(9))),t).convert('RGB').save('/opt/y2/teslim/Kapak.jpg',quality=93)
