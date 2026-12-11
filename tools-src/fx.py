"""Python mirrors of tools.js formulas - used to print worked examples that always match the live calculator."""
def inr(n):
    n=round(n); s=str(abs(n))
    if len(s)>3:
        h=s[-3:]; r=s[:-3]; parts=[]
        while len(r)>2: parts.insert(0,r[-2:]); r=r[:-2]
        if r: parts.insert(0,r)
        s=','.join(parts+[h])
    return ('-' if n<0 else '')+'₹'+s
def cr(n):
    a=abs(n)
    if a>=1e7: return '₹%.2f crore'%(a/1e7)
    if a>=1e5: return '₹%.2f lakh'%(a/1e5)
    return inr(n)
def sip_fv(p,r,y):
    i=r/1200; n=round(y*12)
    return p*((1+i)**n-1)/i*(1+i) if i else p*n
def emi(p,r,m):
    i=r/1200
    return p*i*(1+i)**m/((1+i)**m-1) if i else p/m
def stepup(p,s,r,y):
    bal=0;inv=0;i=r/1200
    for _ in range(y):
        for _ in range(12): bal=(bal+p)*(1+i); inv+=p
        p*=1+s/100
    return bal,inv
def ppf(p,r,y):
    b=0
    for _ in range(y): b=(b+p)*(1+r/100)
    return b
def fd(p,r,y,q=4): return p*(1+r/100/q)**(q*y)
def rd(p,r,y):
    n=round(y*12); return sum(p*(1+r/400)**(4*(n-k+1)/12) for k in range(1,n+1))
def swp(p,r,w,y):
    bal=p;paid=0;m=0;n=round(y*12)
    while m<n and bal>0:
        bal*=1+r/1200; t=min(w,bal); bal-=t; paid+=t; m+=1
    return paid,bal,m
