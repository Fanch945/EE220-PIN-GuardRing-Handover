"""Rebuild the two figures from CSV. Requires numpy and matplotlib, and a CJK font."""
from pathlib import Path
import csv, numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import tri
from matplotlib.font_manager import fontManager
from matplotlib.ticker import FormatStrFormatter
home=Path(__file__).resolve().parents[1]
d=home/'data';out=home/'figs';out.mkdir(exist_ok=True)
font=next((i for i in ['Noto Sans CJK JP','Noto Sans CJK SC','Microsoft YaHei','PingFang SC','SimHei','WenQuanYi Zen Hei'] if any(q.name==i for q in fontManager.ttflist)),'sans-serif')
navy='#132e49';teal='#00796e';gold='#b34a1a';mid='#405c70';grid='#d8e4eb'
mpl.rcParams.update({'font.family':[font,'DejaVu Sans'],'font.size':11,'text.color':navy,'axes.edgecolor':'#adc1cb','axes.titleweight':'bold','axes.labelcolor':mid,'xtick.color':mid,'ytick.color':mid,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'axes.titlepad':10,'axes.titlesize':12,'axes.labelsize':10.5,'xtick.labelsize':10,'ytick.labelsize':10})
def rows(name):
 with (d/name).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def gt(a):
 a.grid(axis='y',color=grid,lw=.8);a.tick_params(length=3);a.set_axisbelow(True)
def title(a,t):a.set_title(t,loc='left',pad=10)
x,y,E=np.loadtxt(d/'mesh50_nodes.csv',delimiter=',',skiprows=1,usecols=(1,2,3),unpack=True)
T=np.loadtxt(d/'mesh50_tri.csv',delimiter=',',skiprows=1,dtype=int)-1
mesh=tri.Triangulation(x,y,T)
F=tri.LinearTriInterpolator(mesh,E)
fig=plt.figure(figsize=(11.1,6.45))
cm=mpl.colors.LinearSegmentedColormap.from_list('coldhot',['#0b1d36','#16496b','#158e99','#4fc2b6','#ffd477','#f57741','#cf352e'])
def field(rect,hi,xb,yb,t,xt,yt):
 ax=fig.add_axes(rect)
 xx,yy=np.meshgrid(np.linspace(*xb,1350),np.linspace(0,yb,570))
 a=ax.imshow(F(xx,yy),extent=(*xb,yb,0),origin='upper',aspect='auto',cmap=cm,interpolation='bilinear',vmin=0,vmax=hi)
 ax.set_xlabel('横向 x (μm)',labelpad=1);ax.set_ylabel('深度 y (μm)',labelpad=2)
 title(ax,t);ax.tick_params(length=2.5,pad=2);ax.set_xticks(xt);ax.set_yticks(yt)
 cb=fig.colorbar(a,cax=fig.add_axes([rect[0]+rect[2]+.009,rect[1],.011,rect[3]]),ticks=[0,65,130,195,260] if hi==260 else [0,15,30,45])
 cb.ax.tick_params(length=2.5,pad=2,labelsize=9);return ax
ax=field([.061,.603,.365,.318],260,[0,5000],550,'A    全厚度   /   0–260 kV/cm',[0,1000,2500,4000,5000],[0,100,250,400,550])
ax.text(2500,225,'550 μm 硅体',color='white',ha='center',fontsize=11)
ax=field([.557,.603,.362,.318],45,[0,5000],50,'B    顶部 50 μm   /   0–45 kV/cm（截顶）',[0,1000,2500,4000,5000],[0,10,20,30,40,50])
ax.axvline(2500,ls=(0,(3,3)),lw=1.1,color='#f3f8fa');ax.text(2590,41,'D 剖面',color='#ffffff',fontsize=10)
ax=field([.061,.105,.365,.317],260,[995,1005],3,'C    左结边缘   /   0–260 kV/cm',[995,998,1000,1002,1005],[0,1,2,3])
ax.annotate('254.66 kV/cm',xy=(1000,.22024),xytext=(996,2.2),color='white',arrowprops=dict(arrowstyle='->',lw=1.3,color='white'),fontsize=11)
ax=fig.add_axes([.557,.105,.417,.317]);gt(ax)
for V,col in [(50,teal),(5,gold)]:
 q=[(float(r['y_um']),float(r['E_kV_cm'])) for r in rows('profiles.csv') if r['case']=='M1x_low' and r['cut']=='centre' and int(r['Vc_V'])==V and float(r['y_um'])<=45]
 ax.plot(*zip(*q),lw=2.1,marker='o',ms=3,color=col,label=f'{V} V')
ax.set(xlim=(0,45),ylim=(-1,48),xticks=[0,10,20,30,40,45],yticks=[0,10,20,30,40])
ax.set_xlabel('深度 y (μm)',labelpad=1);ax.set_ylabel('|E| (kV/cm)',labelpad=1)
ax.legend(loc='upper right',frameon=False,ncol=2,fontsize=10.5)
title(ax,'D    中心线 x = 2500 μm   /   实际节点')
ax.annotate('30 μm 处仅 0.022',xy=(30,.022),xytext=(21,18),color=teal,arrowprops=dict(arrowstyle='->',lw=1,color=teal),fontsize=10)
fig.savefig(out/'field.png',dpi=200,facecolor='white');plt.close()
R=[r for r in rows('accepted.csv') if r['case']=='baselineBV_0ring']
V,I=np.array([(float(r['Vc_V']),abs(float(r['Ic_A_um']))*1e6)for r in R]).T
fig=plt.figure(figsize=(11.1,3.6))
a=fig.add_axes([.08,.19,.506,.67]);gt(a)
a.plot(V,I,color=teal,lw=2.4)
a.set(xlim=(0,605),ylim=(-9,380),yticks=[0,100,200,300],xticks=[0,100,200,300,400,500,600])
a.set_xlabel('反偏幅值 (V)',labelpad=1);a.set_ylabel('阴极电流幅值 (μA/μm)',labelpad=3)
title(a,'A    无环粗网格   /   放宽限流后的 307 个记录点')
a.axvline(498.57,ls='--',lw=1.25,color=gold)
a.annotate('论文无环参考 498.57 V',xy=(498.57,269.085),xytext=(141,321),arrowprops=dict(arrowstyle='->',color=gold),color=gold,fontsize=10.5)
a.annotate('原限流触发点 274 V',xy=(274,12.266),xytext=(27,88),arrowprops=dict(arrowstyle='->',color=mid),color=mid,fontsize=10.5)
a.scatter([274,600],[12.266,348.688],s=24,color=teal,zorder=4)
a=fig.add_axes([.683,.19,.29,.67]);gt(a)
ok=(V>=492)&(V<=506)
a.plot(V[ok],I[ok],lw=1.6,marker='o',ms=5,color=teal)
a.axvline(498.57,ls='--',lw=1.2,color=gold)
a.scatter([498.57],[np.interp(498.57,V,I)],s=52,color='white',edgecolor=gold,lw=1.6,zorder=4)
a.set(xlim=(492,506),ylim=(262,277),yticks=[264,268,272,276],xticks=[492,496,500,504])
a.set_xlabel('反偏幅值 (V)',labelpad=1);a.set_ylabel('|Ic| (μA/μm)',labelpad=1)
title(a,'B    参考值附近   /   2 V 一点')
a.annotate('插值 269.09',xy=(498.57,269.085),xytext=(499.6,265),arrowprops=dict(arrowstyle='->',color=gold),fontsize=10,color=gold)
fig.savefig(out/'iv.png',dpi=205,facecolor='white');plt.close()
