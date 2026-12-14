from film import *
# AFTERIMAGE. The camera never leaves the nave. Positions are in bars, including pickups.
def smooth(a,b,x):return ease((x-a)/(b-a))
def ramps(b,points):
    for (t,v),(u,w) in zip(points,points[1:]):
        if b<u:return v+(w-v)*smooth(t,u,b)
    return points[-1][1]
class Director(Movie):
 def orbit(self,yaw,r,h,target=(0,.82,0),fov=42,roll=0):
    self.view(np.array(target)+[sin(yaw)*r,h,cos(yaw)*r],target,fov,roll)
 def clock(self,placement,rate):
    rig=self.ident.copy()
    a=rate
    rig[1]=rz(-a);rig[2]=rz(-a/12+.89)
    self.draw('dial',placement,rig)
 def shot(self,b):
    # angle of view, optical centre and camera moves for a continuous axis.
    f=self.flow
    def seg(a,z):return clip((b-a)/(z-a))
    def track(p,a,b):
        a=np.array(a);return a+(np.array(b)-a)*p
    def dolly(p,a,b,x,y,F=38,roll=0):
        self.view(track(p,a,b),track(p,x,y),F,roll)
    d=self.d
    if b<2:
        p=seg(0,2)
        self.focus=.85
        dolly(p,(.84,.91,.91),(1.05,.782,.26),(.61,.734,.13),(.63,.738,-.19),32,-.064)
    elif b<8:
        p=seg(2,8)
        self.orbit(-.23+.19*p,3.65+3.01*ease(p),.19+1.05*p,(0,1.38+.31*p,0),37,-.031+.031*p)
        self.opacity=window(b,3.24,7.9,.58)
        self.exposure*=1-.4*self.opacity
    elif b<12:
        p=seg(8,12);self.focus=1.54
        dolly(p,(1.68,.89,-1.17),(1.63,1.41,.61),(.38,.79,-.19),(.05,.93,.15),36,.036-.113*p)
    elif b<16:
        p=seg(12,16);self.focus=1.45
        dolly(p,(1.13,1.84,.96),(1.26,1.12,-.86),(-.08,.82,.08),(.33,.83,-.26),39,-.11+.24*p)
    elif b<20:
        p=seg(16,20)
        self.orbit(.74-.97*p,4.81+.73*p,-.15+1.11*p,(0,.63-.63*p,0),40)
    elif b<24:
        p=seg(20,24)
        self.orbit(-.36+.76*p,3.97-.52*p,1.64-.31*p,(0,-.52+.13*p,0),38,-.044+.064*p)
    elif b<28:
        p=seg(24,28)
        self.orbit(.17-.09*p,5.95+.34*p,1.1+.2*p,(.08,.025+.02*p,0),41)
    elif b<31:
        p=seg(28,31)
        dolly(p,(-.34,1.36,1.47),(-.029,.774,.46),(-.84,.81,.02),(-.639,.738,-.22),34,-.16+.17*p)
        self.focus=.79
    elif b<36:
        p=seg(31,36)
        dolly(p,(.67,.32,2.33),(1.63,1.48,5.75),(.84,.01,0),(.09,.94,0),40,.02)
    elif b<40:
        p=seg(36,40)
        self.orbit(-.34+.97*p,3.1-.81*p,.089+1.235*p,(d-.19,.98,0),38,-.074+.079*p)
    elif b<44:
        p=seg(40,44)
        self.orbit(.07-.36*p,2.74-p*1.72,2.49+p*2.29,(0,.81,0),48,-.095+p*.42)
    elif b<48:
        p=seg(44,48)
        dolly(p,(.25,1.82,2.51),(-.44,.98,1.51),(-.83,.915,-.14),(.84,.829,.15),39,-.07+.14*p)
        self.focus=1.62
    elif b<52:
        p=seg(48,52)
        self.orbit(-.32+.54*p,5.37-.43*p,.12+.48*p,(0,.86,0),38,-.059+.1*p)
    elif b<56:
        p=seg(52,56)
        self.orbit(-.29+.58*p,1.61,5.38-.72*p,(0,.64,0),43,-f+.96)
    elif b<60:
        p=seg(56,60)
        self.orbit(-.25+.39*p,5.25,.89+.78*p,(0,.86,0),40,-.082+.16*p)
    elif b<64:
        p=seg(60,64)
        self.orbit(-.26+.28*p,2.11+3.44*p,.534+2.98*p,(0,.98,0),44,.16*(1.-p))
    elif b<68:
        p=seg(64,68)
        self.orbit(.16-.19*p,6.68-1.34*p,.25+.52*p,(0,.836,0),37)
    elif b<72:
        p=seg(68,72);self.focus=1.02
        dolly(p,(.013,1.033,-1.11),(.013,1.391,-.198),(-d+.569,.739,.05),(-d+.569,.737,-.152),32,.042*sin(p*pi))
    elif b<76:
        p=seg(72,76);self.focus=1.13
        dolly(p,(-.27,1.23,.945),(.047,.909,.81),(d-.542,.76,-.003),(d-.591,.738,.244),35,.068-.148*p)
    elif b<80:
        p=seg(76,80)
        self.orbit(.065-.15*p,1.57+3.36*p,1.971-p*1.9,(0,.85,0),40)
    elif b<84:
        p=seg(80,84)
        self.orbit(-.286+.216*p,4.62-.92*p,.28+1.21*p,(0,.93+.71*p,0),49,-.12+.1*p)
    elif b<88:
        p=seg(84,88)
        dolly(p,(0,2.34,-1.33),(.24,4.22,-7.884),(0,3.95,-10.8),(0,5.1,-11.7),49,.024+.24*p*p)
    elif b<92:
        p=seg(88,92)
        self.orbit(.37+.18*p,1.4+3.52*p,3.56-p*2.73,(0,.68,0),50,-.36+.44*p)
    elif b<96:
        p=seg(92,96)
        dolly(p,(.14,.81,1.14),(.16,1.86,.98),(-d+.51,.74,.14),(d-.34,.92,.08),44,.085*sin(p*tau)+.021*sin(b*tau))
    elif b<100:
        p=seg(96,100);self.focus=1.19
        dolly(p,(-.24,1.18,-1.097),(.04,.922,-.819),(-d+.593,.767,-.372),(-d+.568,.735,.18),37,.032-.072*p+.021*sin(b*tau))
    elif b<104:
        p=seg(100,104);self.focus=1.12
        dolly(p,(.279,1.1,.86),(-.38,1.35,1.182),(d-.59,.748,.242),(d-.51,.767,-.28),33,-.021+.061*p+.021*sin(b*tau))
    elif b<108:
        p=seg(104,108)
        self.orbit(.38-p*.62,5.7-.41*p,1.23-1.61*p,(0,1.,0),42,.16-.23*p)
    elif b<112:
        p=seg(108,112)
        self.orbit(.13-.46*p,2.91-2.29*p,3.3+2.1*p,(0,.89,0),43,-.24+.51*p)
    elif b<116:
        p=seg(112,116)
        self.orbit(-.46+.8*p,5.29-.22*p,.28+1.31*p,(0,.91,0),40)
    elif b<120:
        p=seg(116,120)
        self.orbit(.17-.2*p,3.32-1.74*p,2.67-1.46*p,(0,1.074,0),40,-p*.127)
    elif b<124:
        p=seg(120,124)
        self.orbit(-.37+.54*p,4.67+1.44*p,1.19-.97*p,(0,1.27,0),44,-.103+.191*p)
    elif b<128:
        p=seg(124,128)
        dolly(p,(-.19,1.29,.997),(.52,1.85,2.716),(-.89,1.01,.106),(-.99,1.62,0),41,-.06+.123*p)
    elif b<132:
        p=seg(128,132)
        self.orbit(.2-.38*p,2.96-1.98*p,3.54+2.58*p,(-.18,1.32,0),46,.13-.82*p)
    elif b<136:
        p=seg(132,136)
        self.orbit(-.344+.31*p,5.63-.05*p,.43+.82*p,(0,.88+.35*p,0),41,.09-.09*p)
    elif b<140:
        p=seg(136,140)
        self.orbit(-.271+.37*p,3.98-.45*p,.19-.33*p,(d-.08,.79-.4*p,0),40)
    elif b<144:
        p=seg(140,144)
        self.orbit(-.48+.3*p,5.4,1.46-.45*p,(.01,-.34+.19*p,0),39,.031)
    elif b<146:
        p=seg(144,146);self.focus=1.
        dolly(p,(-1.46,.93,-.668),(-1.27,.84,-.245),(-.568,.75,.01),(-.52,.756,.082),34)
    else:
        p=seg(146,152)
        self.orbit(-.19+.19*p,6.76+2.22*ease(p),.7+.9*p,(0,.005+.32*p,0),37)
 def frame(self,t):
    self.start(t);b=self.b
    self.d=d=1.365*smooth(23.6,32,b)*(1.-smooth(135,141,b))
    self.flow=f=ramps(b,[(0,0),(48,0),(56,pi),(64,tau),(103,tau),(116,2*tau),(152,2*tau)])
    dark_y=-1.92*smooth(129.5,136,b)
    pale_y=-1.86*(1-smooth(31.0,35.16,b))
    self.tint=rgb('3160c9');self.accent=rgb('eb5378')
    self.fog=ramps(b,[(0,.057),(32,.044),(60,.064),(64,.09),(79,.076),(84,.041),(136,.057),(152,.081)])
    self.light=.79+.18*self.mid+.18*self.high
    self.beams=.75+.31*sin(.36*t)
    self.exposure=ramps(b,[(0,.82),(8,1.03),(32,1.15),(62,1.05),(64,.85),(80,.99),(120,1.14),(136,.93)])
    self.prism=.85*window(b,117,136,3)
    self.mono=.27*window(b,63,81,2)
    self.fade=.11+.89*smooth(0,1,b)
    self.fade*=1-smooth(149,151.88,b)
    self.stress=.055*window(b,31.8,63.8)*self.bass+.084*window(b,88,136)*self.bass
    self.flash=sum(.051*math.exp(-(b-k)*9) for k in [32,48,64,80,88,104,120,136] if k<=b<k+1.)
    self.shot(b)
    self.setup()
    # Clock in the rose window, and a reflected dial beneath the duet.
    self.draw('hall')
    self.draw('pipes')
    rate=t*.616+.086*sin(t*3.)
    self.clock(mat(0,5.1,-11.69)@scale(3.98),rate)
    if b>29 and b<142:
        r=(3.07+.037*self.bass)*window(b,29,142,5)
        if r>.03:self.clock(mat(0,.012,0)@rx(-pi/2)@rz(f*.5)@scale(r),-rate)
    self.draw('dust',ry(.081*t))
    # The octave split in the bridge is taken from the user's piano roll.
    idx=np.arange(110)
    tail=np.zeros(110,'f')
    for j in [0,.04,.093,.158,.24,.33]:
        tail=np.maximum(tail,self.s.roll(b-j)*math.exp(-j*8.6))
    rise=smooth(9,20,b)
    merge=smooth(29,35,b)
    exchange=smooth(134,139,b)
    delay=(.125*rise)*(1.-smooth(44,62,b))
    low=1.-window(b,64,80,.7)*(idx>=65)
    high=1.-window(b,64,80,.7)*(idx<65)
    pulse=ramps(b,[(0,.42),(7,.58),(16,1.),(30,1.42),(48,1.75),(64,.48),(76,.58),(88,2.18),(112,1.62),(127,2.4),(138,.65),(148,.13)])
    for who,level in [(0,dark_y),(1,pale_y)]:
        if level<-1.72:continue
        M=ry(f)@mat((1 if who else -1)*d,level,0)@ry((-1 if who else 1)*pi/2)
        mask=high if who else low
        play=self.s.roll(b-delay*who,who)*mask
        echo=self.s.roll(b-delay,who)*low if not who else self.s.roll(b,who)*mask
        self.p['keyboard'].write(play.astype('f').tobytes())
        self.p['echoKeys'].write(echo.astype('f').tobytes())
        if 88<=b<104.38:
            tail=np.maximum.reduce([self.s.roll(b-j,who)*math.exp(-j*8.6) for j in [0,.04,.093,.158,.24,.33]])
        self.p['trails'].write((tail*mask).astype('f').tobytes())
        identity=float(who)
        opposite=1.-exchange if who else rise*(1.-merge)
        warp=window(b,120.,134.,3.5)*(1.-who)
        upload(self.p,identity=identity,refidentity=opposite,alternate=1.,flux=pulse,orbs=d,exitstage=warp)
        # An impossible reflection detaches and trades places with the second grand.
        detached=(not who and b<32)
        if detached and d>.0001:
            self.draw('piano',M,refl=False)
            upload(self.p,reflectOnly=1)
            self.draw('piano',mat(d,1.96*smooth(31,32,b),0)@ry(pi/2-pi*smooth(23.6,31,b)),refl=False)
            upload(self.p,reflectOnly=0)
        else:self.draw('piano',M)
        if level>-.85:self.draw('spark',M,refl=False)
        if d>1.1 and 35<b<130:
            upload(self.p,flux=window(b,35,130,2.)*(.8+.77*self.en))
            self.draw('notes',M,refl=False)
    if 32<=b<35.35 or 80<=b<83.2:self.draw('rain',mat(0,0,0),refl=False)
    if 121.5<b<136:
        size=window(b,121.5,136,4.)
        self.draw('dust',mat(-1.,.2,0)@ry(-t*.23)@scale(.13+size*.29),refl=False)
    self.finish()

