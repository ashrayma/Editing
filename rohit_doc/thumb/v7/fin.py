from PIL import Image
im=Image.open('thumb_2x.png').convert('RGB'); t=im.resize((1280,720),Image.LANCZOS); t.save('Rohit_Thumbnail_v7.jpg',quality=94)
t.resize((320,180),Image.LANCZOS).save('mobile.png')
