"""Render images directly from generated CadQuery geometry; no stock illustration."""
from build import *
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

BG="#f4f7f8"; INK="#142f40"; SLATE="#466575"; TEAL="#0e777a"
def render(ax,items,elev=23,azim=-66):
    faces=[]; colors=[]; mins=[]; maxs=[]
    light=np.array([-.4,-.65,.75]); light/=np.linalg.norm(light)
    for _,s,color,*_ in items:
        verts, tris=s.tessellate(.55,.35)
        v=np.array([(p.x,p.y,p.z) for p in verts])
        if len(tris)==0: continue
        t=v[np.asarray(tris)]
        normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        norm=np.linalg.norm(normal,axis=1)
        normal=normal/np.maximum(norm[:,None],1e-10)
        intensity=.47+.53*np.maximum(0,normal@light)
        col=np.clip(np.array(color)[None,:]*intensity[:,None]+.09*(1-intensity[:,None]),0,1)
        faces.extend(t);colors.extend(col)
        mins.append(v.min(axis=0));maxs.append(v.max(axis=0))
    pc=Poly3DCollection(faces,facecolors=colors,edgecolors="none",linewidths=0,zsort="average")
    ax.add_collection3d(pc)
    lo=np.min(mins,axis=0);hi=np.max(maxs,axis=0);mid=(lo+hi)/2
    spread=max(hi-lo)*.55
    ax.set_xlim(mid[0]-spread,mid[0]+spread);ax.set_ylim(mid[1]-spread,mid[1]+spread);ax.set_zlim(mid[2]-spread,mid[2]+spread)
    ax.set_box_aspect((1,1,1));ax.view_init(elev=elev,azim=azim)
    ax.set_proj_type("ortho");ax.set_axis_off()
    ax.set_facecolor(BG)

def cover():
    fig=plt.figure(figsize=(9,7),facecolor=BG)
    ax=fig.add_axes([0.02,.01,.96,.86],projection="3d")
    render(ax,assembly(),26,-62)
    fig.text(.048,.96,"REHAB ARM / BMET-P01",fontsize=10,weight="bold",color=TEAL)
    fig.text(.048,.91,"Desktop robotic motion demonstrator",fontsize=23,weight="bold",color=INK)
    fig.text(.048,.875,"Home pose • 3 positional axes • CAD geometry, not a photograph",fontsize=11,color=SLATE)
    fig.text(.048,.035,"Nominal 150 × 130 mm footprint   |   85 mm upper link   |   65 mm forearm",fontsize=10,color=INK)
    fig.savefig(MEDIA/"assembly_home.png",dpi=145,facecolor=BG);plt.close(fig)
def gallery():
    fig=plt.figure(figsize=(12,10.4),facecolor=BG)
    for i,(key,s) in enumerate(parts.items()):
        ax=fig.add_subplot(4,4,i+1,projection="3d")
        render(ax,[(key,s,(.11,.53,.56))],32,-65)
        ax.set_title(key.replace("_"," ").replace("P0","P0",1),fontsize=9,weight="bold",color=INK,pad=-2)
    fig.suptitle("Custom printable parts — 15 unique models",x=.045,y=.98,ha="left",fontsize=23,weight="bold",color=INK)
    fig.text(.045,.94,"Isometric views from the exported solids; views individually scaled. P15 is the interface-fit coupon.",color=SLATE,fontsize=11)
    fig.subplots_adjust(left=.015,right=.985,top=.915,bottom=.025,wspace=.02,hspace=.02)
    fig.savefig(MEDIA/"part_gallery.png",dpi=145,facecolor=BG);plt.close(fig)
def exploded():
    # Explode rotor from base in Z, upper and forearm fork halves along Y;
    # relative alignment illustrative, not an assembly motion trajectory.
    ex=[]
    for n,s,c,g in assembly():
        dz=0;dy=0;dx=0
        if n.startswith("P01"): dz=-35
        elif n.startswith("P03"): dz=-18
        elif n.startswith("P02"): dz=0
        elif n.startswith(("P04","S1")): dz=15
        elif n.startswith("H1"): dz=26
        elif n.startswith("P05"): dz=38
        else:
            dz=52
            if g=="upper" or n.startswith(("H2","S3","B2")):
                dz+=13
                if n.startswith("P07"):dy=-24
                elif n.startswith("P08"):dy=24
                elif n.startswith("S3"):dy=-37
                elif n.startswith("B2"):dy=40
            if g=="fore" or n.startswith("H3"):
                dz+=35;dx+=24
                if n.startswith("P11"):dy=-20
                elif n.startswith("P12"):dy=20
        ex.append((n,s.translate((dx,dy,dz)),c,g))
    fig=plt.figure(figsize=(10,8),facecolor=BG)
    ax=fig.add_axes([.03,.015,.94,.85],projection="3d")
    render(ax,ex,25,-57)
    fig.text(.04,.96,"ASSEMBLY / EXPLODED CONCEPT",fontsize=10,weight="bold",color=TEAL)
    fig.text(.04,.91,"Base stack, servo yoke and two link forks",fontsize=21,weight="bold",color=INK)
    fig.text(.04,.875,"Illustrative separation of parts. Fasteners, shim tape and cables are not modeled.",fontsize=11,color=SLATE)
    fig.savefig(MEDIA/"exploded_assembly.png",dpi=145,facecolor=BG);plt.close(fig)
if __name__=="__main__":
    cover();gallery();exploded()
