from mesh import *
from scipy.interpolate import CubicSpline
def keyx(n):return (sum(k%12 not in (1,3,6,8,10) for k in range(21,n))-25.5-.5*(n%12 in (1,3,6,8,10)))*.028
body='100f16'
bronze='ab6c37'
def piano(m):
    # A bent laminated rim with separate rim lining, cast plate and pin block.
    points=np.array([[.803,.406],[.803,.05],[.793,-.207],[.715,-.415],[.436,-.576],[.066,-.682],[-.119,-.877],[-.185,-1.225],[-.301,-1.477],[-.484,-1.566],[-.678,-1.545],[-.796,-1.39],[-.806,-1.16],[-.806,.406]])
    pts=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))],points)
    def path(y,d=0):
        a=pts(np.linspace(0,pts.x[-1],162));p=np.c_[a[:,0],a[:,0]*0+y,a[:,1]]
        return p+([-0.3,y,-.38]-p)*d
    def plate(y,h,c,e=0,d=0,fx=30):
        m.fx=fx;u=path(y,d);v=u+[0,h,0];m.grid([u,v],c,e)
        for a in (u,v):
            m.faces([[(-.455,a[0,1],-.226),z,r] for z,r in zip(a,np.roll(a,-1,axis=0))],c,e)
    def bevel(y,h,c,e,d=0):
        m.fx=31
        m.grid([path(y,d),path(y+.24*h,d-.002),path(y+.89*h,d-.002),path(y+h,d)],c,e)
    plate(.593,.195,body)
    m.grid([path(.779),path(.884),path(.884,.051),path(.765,.051)],body)
    bevel(.606,.008,gold,.35);bevel(.874,.006,gold,.27)
    # Enamel arches pressed into the curved rim, traced by arc length.
    rtext=path(.69,-.0032)
    interp=CubicSpline(np.linspace(0.,1.,len(rtext)),rtext)
    m.fx=38
    for y,th in [(.635,.0024),(.645,.004),(.843,.002),(.851,.0028)]:
        m.grid([path(y,-.004),path(y+th,-.004)],gold,.3,False)
    for i in range(23):
        xx=np.linspace(-1.,1.,31)
        q=interp((i+.5+.49*xx)/23.)
        for s in [-1,1]:
            q[:,1]=.745+s*.085*(1.-abs(xx))**.61
            m.grid([q,q+[0,.0026,0]],gold,.14,False)
            q[:,1]=.745+s*.042*np.sin((xx+1.)*pi)
            m.grid([q,q+[0,.0019,0]],gold,.25,False)
        xyz=interp((i+.5)/23.);xyz[1]=.745
        m.ball(xyz,(.005,.013,.005),gold,.45,8)
    plate(.795,.015,'723811',.04,.06,32)
    # Treble and bass strings, bridges, felt pads and tuning pins.
    for n in range(21,109):
        t=(n-21)/87;x=keyx(n)
        ze=-.31-1.11*(1.-t)**1.48
        xe=x*.80-.105
        if t<.4: xe=min(xe,-.28)
        for j in range(1 if n<36 else 2 if n<58 else 3):
            u=j*.0032
            m.at(n,mat(),33)
            a=(x+u,.855,.341);b=(xe+u,.851,ze)
            m.rod(a,b,.00123 if n<46 else .00072,bronze if n<49 else 'bfab8c',.19,N=5)
            m.at(0,mat(),31)
            m.rod((a[0],.806,a[2]-j*.012),(a[0],.871,a[2]-j*.012),.00335,gold,.17,N=7)
        m.box((xe,.832,ze),(.023,.04,.023),bronze)
        if n<91:
            m.at(n,mat(),34)
            m.box((x,.877,.247),(.0138,.018,.082),'241723',.025)
            m.box((x,.866,.247),(.014,.006,.079),'d6b799',.13)
    m.at(0,mat(),31)
    for x,z,w in [(-.683,-1.452,-.647),(-.334,-1.239,-.234),(.18,-.59,.045),(.637,-.315,.48)]:
        m.rod((x,.828,.336),(w,.833,z),.019,bronze,.13,.014,12)
    for x,z in [(-.68,.344),(.68,.344),(-.519,-1.363)]:
        rings=[(.042,.019),(.064,.035),(.104,.035),(.133,.024),(.36,.042),(.41,.046),(.465,.061),(.50,.059),(.548,.077),(.60,.084)]
        m.at(0,mat(),30)
        m.lathe([(y,r,r,x,z) for y,r in rings],body,.02,32,.052)
        m.at(0,mat(),31)
        for y,r in [(.056,.037),(.11,.035),(.404,.047),(.45,.063),(.486,.062),(.552,.081),(.578,.085)]:
            m.rod((x,y,z),(x,y+.011,z),r,gold,.23,N=24)
        m.ball((x,.032,z),.032,bronze,.25,16)
    m.at(0,mat(),30)
    m.box((0,.624,.566),(1.616,.092,.328),body)
    m.box((0,.749,.418),(1.613,.253,.032),body)
    m.box((0,.347,.338),(.157,.52,.066),body)
    m.box((0,.097,.371),(.244,.087,.106),body)
    for i in [-1,0,1]:
        m.at(0,mat(),31)
        m.box((i*.065,.081,.473),(.032,.018,.166),gold,.33,rx(.09))
        m.ball((i*.065,.073,.556),(.016,.011,.021),gold,.21)
    for s in [-1,1]:
        m.at(0,mat(),30)
        m.box((s*.77,.694,.569),(.073,.136,.321),body)
        m.at(0,mat(),31)
        m.box((s*.77,.759,.571),(.073,.006,.322),gold,.48)
        m.box((s*.053,.341,.374),(.005,.492,.005),gold,.36)
        for j in range(4):
            x=s*(.087+j*.013)
            m.box((x,.822,.437),(.004,.004,.003),gold,.21,rz(.785))
        m.box((s*.393,.822,.437),(.493,.0016,.003),gold,.35)
    m.box((0,.769,.444),(1.472,.013,.019),'8c0c21',.26)
    m.box((0,.623,.736),(1.622,.005,.005),gold,.31)
    for j in range(3):m.ring(0,.824,.438,.012+j*.009,.0025,gold,.57,36)
    for n in range(21,109):
        m.at(n,mat(),5)
        x=keyx(n)
        if n%12 in [1,3,6,8,10]:
            m.box((x,.747,.531),(.0164,.057,.168),black)
            m.box((x,.775,.53),(.014,.002,.165),'1b1922',.05)
        else:
            m.box((x,.694,.58),(.02694,.064,.277),'c4ac8b',.095)
            # Ivory lip with a bevel along both sides.
            def face(y,w,l):
                return [(x+a*w,y,.58+b*l) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            edge=face(.729,.01272,.1381)
            m.grid([face(.721,.01347,.1395),face(.727,.01347,.1395),edge],'f7e8c9',.18)
            m.quad(*edge,'fff1d5',.18)
    for z in [-1.28,-.73,-.06,.31]:
        m.at(0,mat(),31)
        m.rod((-.804,.902,z-.071),(-.804,.902,z+.071),.022,gold,.16,N=12)
        m.box((-.789,.902,z),(.025,.071,.109),gold,.19)
    m.at(0,mat(-.804,.921,0)@rz(.518)@mat(.804,0,0))
    plate(0,.044,body)
    bevel(.002,.004,gold,.46);bevel(.038,.004,gold,.36)
    # Lid inlay on both surfaces
    for s in [-1,1]:
        y=.045 if s==1 else -.001
        m.fx=31
        for d in [.055,.064,.113]:
            m.grid([path(y,d),path(y,d+.0037)],gold,.39)
        keep=m.m
        m.at(0,keep@mat(-.263,y,-.178)@rx(pi/2),31)
        for j in range(12):
            angle=j*tau/12
            m.ring(.167*cos(angle),.167*sin(angle),0,.129,.0017,bronze,.38,40)
            m.rod(pol(.065,angle),pol(.324,angle),.001,bronze,.22,N=3)
        for r in [.048,.306,.316]:m.ring(0,0,0,r,.003,gold,.37)
        m.fx=38
        for j in range(12):
            a=tau*j/12
            for k in [-1,1]:
                z=.001*s
                t=np.linspace(0,pi,30)
                def leaf(d):
                    r=.049+.228*t/pi
                    a2=a+k*(.154+d)*np.sin(t)
                    return np.c_[r*np.cos(a2),r*np.sin(a2),t*0+z]
                m.grid([leaf(0),leaf(.021)],gold,.42,False)
            m.ring(.335*cos(a),.335*sin(a),.001*s,.014,.005,gold,.55,18)
        m.ring(0,0,.001*s,.361,.004,gold,.22)
        m.at(0,keep)
    m.at(0,mat(),31);m.rod((.592,.858,-.193),(.325,1.56,-.193),.012,gold,.32,N=12)
    m.at(0)
def organ(m):
    # Two ranks of scalloped silver pipes frame each rose window.
    for side in [0,pi]:
        for s in [-1,1]:
            m.at(0,ry(side))
            for j in range(24):
                x=s*(.115+.19*j)
                z=-10.7+1.86*(j/23)**4
                height=.84+3.2*(j/23)**3+.24*cos(j*.69)
                r=.079
                m.at(0,ry(side),35)
                m.lathe([(0,.024,.024,x,z),(.18,r,r,x,z),(height,r,r,x,z)],'b4a593',.048,12)
                m.box((x,.274,z+.078),(.106,.068,.007),black,.02)
                m.rod((x,height-.061,z),(x,height-.035,z),r+.004,gold,.49,N=12)
            for j in range(14):
                m.at(0,ry(side)@mat(s*3.72,0,-8.2+j*.29),35)
                h=3.9+.81*cos(j*.54)+1.05*sin(j*.31)
                m.lathe([(0,.058,.058,0,0),(.36,.125,.125,0,0),(h,.125,.125,0,0)],'736a68',.03,16)
                m.rod((0,h-.11,0),(0,h-.069,0),.132,gold,.42,N=16)
    m.at(0)
def filaments(m):
    # Per-pitch rail meshes. Their endpoints are pinned to the matching keys.
    for n in range(27,102):
        m.at(n,mat(),36)
        u=np.linspace(0,1,50)
        pts=np.stack([keyx(n)+u*0,u,u*0],1)
        m.grid([pts+[0,0,-1],pts+[0,0,1]],ivory,1,False)
    m.at(0)

