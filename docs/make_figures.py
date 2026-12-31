"""Generate wiring and kinematics diagrams and synthetic trace plot."""
from pathlib import Path
import csv, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Arc, Circle
D=Path(__file__).resolve().parent; M=D.parent/'media'
BG='#f4f7f8';INK='#153243';TEAL='#0f7279';MUTED='#496573';RED='#b64b40';GOLD='#c58927';BLUE='#3675a4';GRAY='#617582'
def setup(w,h):
    f=plt.figure(figsize=(w,h),facecolor=BG);a=f.add_axes([0,0,1,1]);a.set_xlim(0,w);a.set_ylim(0,h);a.axis('off');return f,a
def box(a,x,y,w,h,title,details='',fc='white',ec='#b6c7cc',fontsize=10):
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.025,rounding_size=.12',facecolor=fc,edgecolor=ec,linewidth=1.2))
    a.text(x+.13,y+h-.17,title,va='top',weight='bold',color=INK,fontsize=fontsize)
    if details:a.text(x+.13,y+h-.43,details,va='top',color=MUTED,fontsize=fontsize-1,linespacing=1.4)
def line(a,p,q,c=GRAY,lw=1.8,ls='-'):
    a.plot([p[0],q[0]],[p[1],q[1]],color=c,lw=lw,ls=ls,solid_capstyle='round')
def arrow(a,p,q,c=GRAY):
    a.annotate('',xy=q,xytext=p,arrowprops=dict(arrowstyle='->',color=c,lw=1.6))
def txt(a,x,y,s,c=INK,fs=10,**kw):a.text(x,y,s,fontsize=fs,color=c,**kw)
def wiring():
    f,a=setup(12,8.4)
    txt(a,.45,8.04,'Electrical architecture',fs=23,weight='bold');txt(a,.45,7.67,'Separate motor power, common reference, three analog feedback channels',MUTED,12)
    box(a,.45,6.30,2.55,.95,'Regulated 5 V DC adapter','Provisional 5 A; verify current')
    box(a,3.30,6.30,2.55,.95,'Protection + disconnect','DC rated; separate physical switch')
    box(a,6.15,6.30,2.45,.95,'Servo +5 V distribution','No Uno 5 V connection')
    arrow(a,(3,6.79),(3.30,6.79),RED);arrow(a,(5.85,6.79),(6.15,6.79),RED)
    box(a,.45,4.05,3.0,1.8,'Arduino Uno R3','USB logic power\nD9   D10   D11  (commands)\nA0   A1     A2   (feedback)\nD2  (NC stop loop)',fc='#e3eeee',ec=TEAL)
    for i,(label,dp,ap) in enumerate([('Yaw servo','D9','A0'),('Shoulder servo','D10','A1'),('Elbow servo','D11','A2')]):
        yy=5.85-i*.87
        box(a,8.95,yy-.65,2.60,.73,label,f'5 V / GND / {dp} / feedback',fontsize=10)
        line(a,(8.6,6.78),(8.75,6.78),RED);line(a,(8.75,6.78),(8.75,yy-.13),RED);arrow(a,(8.75,yy-.13),(8.95,yy-.13),RED)
        # explicit signal mapping via labels: avoid confusing crossed wire bundles.
    box(a,4.02,4.04,4.2,1.82,'Signal map','D9  → yaw       D10 → shoulder       D11 → elbow\nA0  ← yaw       A1  ← shoulder       A2  ← elbow\nEach analog input uses the divider below.\nCommon ground between Uno and DC supply.',fc='white',ec='#b6c7cc')
    arrow(a,(3.45,5.20),(4.02,5.20),BLUE);arrow(a,(8.22,5.20),(8.95,5.20),BLUE)
    arrow(a,(8.95,4.55),(8.22,4.55),TEAL);arrow(a,(4.02,4.55),(3.45,4.55),TEAL)
    line(a,(1.3,4.05),(1.3,3.63),GRAY);line(a,(1.3,3.63),(8.50,3.63),GRAY);line(a,(8.50,3.63),(8.50,4.02),GRAY);a.add_patch(Circle((8.50,3.63),.035,color=GRAY))
    txt(a,4.8,3.68,'COMMON STAR GROUND (all returns)',GRAY,9,ha='center',weight='bold')
    box(a,.45,1.93,3.0,1.36,'NC dry-contact stop loop','D2 internal pull-up\nContact closed to GND = ready\nOpen = software fault',fc='white')
    arrow(a,(1.1,3.29),(1.1,4.05),GOLD)
    box(a,4.02,1.13,7.53,2.14,'Repeat this divider for A0, A1 and A2',fc='white')
    y=2.34
    txt(a,4.2,y+.14,'Servo feedback',TEAL,10,va='bottom')
    line(a,(4.37,y),(5.25,y),TEAL);a.add_patch(plt.Rectangle((5.25,y-.12),1.0,.24,fc='#e1f0ef',ec=TEAL));txt(a,5.75,y+.19,'47 kΩ',TEAL,9,ha='center')
    line(a,(6.25,y),(8.8,y),TEAL);a.add_patch(Circle((7.15,y),.045,color=TEAL));arrow(a,(8.8,y),(10.8,y),TEAL);txt(a,10.75,y+.16,'ADC input',TEAL,10,ha='right')
    line(a,(7.15,y),(7.15,2.08),TEAL);a.add_patch(plt.Rectangle((7.03,1.60),.24,.48,fc='#e1f0ef',ec=TEAL));txt(a,6.9,1.82,'47 kΩ',TEAL,9,ha='right',va='center');line(a,(7.15,1.6),(7.15,1.45),GRAY)
    line(a,(8.25,y),(8.25,1.98),TEAL);line(a,(8.02,1.98),(8.48,1.98),GRAY);line(a,(8.02,1.86),(8.48,1.86),GRAY);line(a,(8.25,1.86),(8.25,1.45),GRAY);txt(a,8.56,1.92,'100 nF',GRAY,9,va='center')
    line(a,(6.9,1.45),(8.5,1.45),GRAY);txt(a,7.7,1.32,'GND',GRAY,9,ha='center')
    txt(a,.48,.71,'Use measured calibration and a separate power disconnect; this is not a safety-rated circuit.',RED,11,weight='bold')
    txt(a,.48,.39,'Servo rail bulk capacitor and fuse/terminal ratings are selected during bench commissioning. Refer to WIRING.md.',MUTED,10)
    f.savefig(M/'wiring.png',dpi=135,facecolor=BG);plt.close(f)
def kinematics():
    f,a=setup(10,5.6)
    txt(a,.34,5.27,'Joint coordinates & nominal home position',fs=20,weight='bold')
    txt(a,.34,4.96,'Yaw is about the vertical axis; elbow flexion subtracts from the upper-link pitch.',MUTED,10)
    x0,z0=2.1,1.65;scale=.026
    sh,el=math.radians(75),math.radians(40)
    e=(x0+85*scale*math.cos(sh),z0+85*scale*math.sin(sh))
    tip=(e[0]+65*scale*math.cos(sh-el),e[1]+65*scale*math.sin(sh-el))
    a.add_patch(plt.Rectangle((.65,.55),2.9,.23,fc=GRAY,ec=INK));a.add_patch(plt.Rectangle((1.55,.78),1.1,.87,fc='#d6e8e8',ec=TEAL))
    line(a,(x0,z0),e,TEAL,7);line(a,e,tip,BLUE,7)
    for p in [(x0,z0),e,tip]:a.add_patch(Circle(p,.09,fc='white',ec=INK,lw=1.8,zorder=4))
    line(a,(x0,z0),(x0+1.4,z0),GRAY,1,'--');line(a,e,(e[0]+1.0*math.cos(sh),e[1]+1.0*math.sin(sh)),GRAY,1,'--')
    a.add_patch(Arc((x0,z0),1.28,1.28,theta1=0,theta2=75,ec=GOLD,lw=1.8));txt(a,x0+.60,z0+.5,'75°',GOLD,11,weight='bold')
    a.add_patch(Arc(e,1,1,theta1=35,theta2=75,ec=GOLD,lw=1.8));txt(a,e[0]+.40,e[1]+.7,'40°',GOLD,11,weight='bold')
    txt(a,x0-.22,z0-.22,'Shoulder axis',INK,10,ha='right');txt(a,e[0]-.12,e[1]+.13,'Elbow',INK,10,ha='right')
    txt(a,tip[0]+.14,tip[1]-.05,'Marker',INK,10,va='center')
    txt(a,x0-.3,(z0+e[1])/2,'L1 = 85 mm',TEAL,11,ha='right',weight='bold')
    txt(a,(e[0]+tip[0])/2+.12,(e[1]+tip[1])/2-.25,'L2 = 65 mm',BLUE,10,weight='bold')
    box(a,6.05,2.88,3.65,1.70,'Joint software limits','Yaw: −35° to +35°\nShoulder: 55° to 95°\nElbow flexion: 15° to 65°')
    box(a,6.05,.68,3.65,1.9,'Forward kinematics','r = L1 cos(s) + L2 cos(s − e)\nz = 106 + L1 sin(s) + L2 sin(s − e)\nx = r cos(yaw), y = r sin(yaw)\nCoordinate lengths in millimeters.')
    f.savefig(M/'kinematics.png',dpi=140,facecolor=BG);plt.close(f)
def trace():
    def rd(p):
        with open(p) as f:return {k:np.array([float(r[k]) for r in rows]) for k in rows[0]} if (rows:=list(csv.DictReader(f))) else {}
    n=rd(D/'demo/normal.csv');b=rd(D/'demo/blocked.csv')
    fig,ax=plt.subplots(2,1,figsize=(10,6),facecolor=BG,gridspec_kw={'height_ratios':[2,1]})
    for col,label,color in [('yaw','Yaw',TEAL),('shoulder','Shoulder',BLUE),('elbow','Elbow',GOLD)]:
        ax[0].plot(n['time_s'],n[col+'_cmd'],label=label+' command',color=color,lw=1.8)
        ax[0].plot(n['time_s'],n[col+'_est'],color=color,lw=1.15,ls='--')
    ax[0].set_ylabel('Angle (deg)');ax[0].legend(ncol=3,frameon=False,loc='upper center',bbox_to_anchor=(.5,1.10),fontsize=9)
    ax[1].plot(b['time_s'],b['yaw_cmd'],label='Yaw command',color=TEAL,lw=2)
    ax[1].plot(b['time_s'],b['yaw_est'],label='Yaw estimate',ls='--',color=BLUE,lw=2)
    ax[1].axvline(2.7,color=RED,ls=':',lw=2,label='Tracking fault latched')
    ax[1].set_ylabel('Yaw (deg)');ax[1].set_xlabel('Simulated time (s)');ax[1].legend(frameon=False,fontsize=9,loc='lower left')
    for q in ax:q.set_facecolor('white');q.spines[['top','right']].set_visible(False);q.grid(alpha=.2,axis='y')
    fig.text(.09,.965,'Firmware demonstration — virtual feedback only',fontsize=18,weight='bold',color=INK,va='top')
    fig.text(.09,.907,'Solid: command. Dashed: synthetic sensed estimate. Lower panel: blocked virtual yaw.',fontsize=10,color=MUTED,va='top')
    fig.subplots_adjust(left=.10,right=.965,top=.84,bottom=.11,hspace=.36)
    fig.savefig(M/'simulation.png',dpi=135,facecolor=BG);plt.close(fig)
if __name__=='__main__':wiring();kinematics();trace()
