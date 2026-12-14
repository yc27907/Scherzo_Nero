from direct import *
def sheet(times,w=512,h=288,n=3,name='board'):
    m=Director(w,h);img=Image.new('RGB',(n*w,h*math.ceil(len(times)/n)))
    for j,b in enumerate(times):
        m.frame(b/1.05);tile=m.pic();ImageDraw.Draw(tile).text((6,1),str(b),fill='white');img.paste(tile,(j%n*w,j//n*h))
    img.save(qa/(name+'.jpg'),quality=93)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        sheet([.58,2.9,6,11,17,21,25,29,31.5,34,41,50,53,57,66,69.5,74,77,78.6,83,89,91,98,101,105,117,121,129,138,141,144.9,147,150],440,248,4)
    elif sys.argv[1]=='pick':
        sheet([float(z) for z in sys.argv[2:]],768,432,2,'pick')

