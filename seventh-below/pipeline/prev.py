"""turnaround sheets: prev.py outdir name [name...]   (runs 4 at a time)"""
import sys,os,subprocess,time
V=dict(cleric=(1.,2.3),mage=(1.,2.3),husk=(1.,2.3),skel=(1.,2.3),imp=(.8,2.),hexer=(1.,2.3),brute=(1.1,2.9),hound=(.6,2.3),wraith=(1.,2.4),ferryman=(1.1,2.6),glutton=(1.05,2.9),hoarder=(1.1,2.9),queen=(1.05,2.6),butcher=(1.3,3.2),oathless=(1.2,2.8),lucent=(1.4,3.3))
def one(out,n):
    import heroes,monsters
    from build import sheet
    t=time.time(); sheet(getattr(heroes if hasattr(heroes,n) else monsters,n)()[0],f'{out}/{n}.png',(0,V[n][0],0),V[n][1]); print(n,round(time.time()-t,1),'s',flush=True)
if __name__=='__main__':
    if len(sys.argv)==3: one(*sys.argv[1:])
    else:
        q=sys.argv[2:]; run=[]
        while q or run:
            while q and len(run)<4: run.append(subprocess.Popen([sys.executable,__file__,sys.argv[1],q.pop(0)],env={**os.environ,'NUMBA_NUM_THREADS':'1'}))
            run[0].wait(); run=[r for r in run if r.poll() is None]
