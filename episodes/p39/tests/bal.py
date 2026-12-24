import sys; sys.path.insert(0,'/home/claude/p39'); src=open('/home/claude/p39/music39.py').read(); src=src.replace("y, lu, tp = S.master(f + m_ + v)","BAL(n, f, m_, v); y, lu, tp = S.master(f + m_ + v)").replace("os.makedirs(f'{PT.P}/{n}/build', exist_ok=True); sf.write(","None and sf.write(").replace("if __name__ == '__main__'","if False")
def BAL(n,f,m,v):
    h=24000; q=lambda x:[10*np.log10((phone(x)[i:i+h]**2).mean()+1e-9) for i in range(0,len(x)-h//2,h)]
    a,b,c=q(f),q(m),q(v); print('part',n,'song minus effects per half second:',' '.join(f'{int(round(y-x))}{"v" if z>-32 else ""}' for x,y,z in zip(a,b,c)))
exec(compile(src,'m','exec')); [globals()['p'+str(k)]() for k in (1,2,3,4)]
