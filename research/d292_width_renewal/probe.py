"""Independent integer-probe certificate in actual physical signed differences."""


def test(row,seed,layout,tick):
    n=len(seed)
    k=len(row["hosts"])
    old_order=[sorted((v for v in range(n) if seed[v]%2==p),
                      key=lambda v:seed[v],reverse=bool(p)) for p in (0,1)]
    tick(n+2*k)
    if len(layout)!=2 or any(sorted(word)!=sorted(old_order[p]+list(range(n,n+k)))
                             or [v for v in word if v<n]!=old_order[p] for p,word in enumerate(layout)):
        return None

    def physical(widths):
        m=2*(n//2+sum(widths))-1
        old={}
        bands={}
        for p,word in enumerate(layout):
            j=0
            for token in word:
                tick(1)
                if token<n:
                    old[token]=m-2*j if p else 2*j
                    j+=1
                else:
                    w=widths[token-n]
                    if w:
                        bands[p,token-n]=(m-2*j,m-2*(j+w-1)) if p else (2*j,2*(j+w-1))
                    j+=w
        return old,bands

    def endpoints(widths):
        old,bands=physical(widths)
        fresh={}
        for (p,i),ends in bands.items():
            tick(1)
            at=old[row["hosts"][i]]
            fresh[p,i]=tuple(x-at for x in ends)
        return old,fresh

    units=[[int(i==j) for i in range(k)] for j in range(k)]
    donors=[endpoints(w) for w in units]
    for u,v in row["edges"]:
        if seed[u]%2==seed[v]%2:
            continue
        d=seed[u]-seed[v]
        for old,_ in donors:
            tick(1)
            if d*(old[u]-old[v]-d)<0:
                return None
    for i,h in enumerate(row["hosts"]):
        p=1-seed[h]%2
        initial=donors[i][1][p,i]
        for j in range(k):
            widths=units[i][:]
            widths[j]+=1
            shifted=endpoints(widths)[1][p,i]
            tick(2)
            if any(a*(b-a)<0 for a,b in zip(initial,shifted)):
                return None

    def ranks(widths):
        old,fresh=endpoints(widths)
        spectra=[{},{}]
        for j,(a,b) in enumerate(row["edges"]):
            tick(1)
            w=abs(old[a]-old[b])
            p=w%2
            spectra[p][f"E{j}"]=(w//2,1,None)
        for (lane,i),ends in fresh.items():
            tick(1)
            p=(lane+seed[row["hosts"][i]])%2
            spectra[p][f"B{i}"]=(min(map(abs,ends))//2,widths[i],i)
        return spectra

    base=ranks([1]*k)
    increments=[ranks([1+x for x in unit]) for unit in units]
    out=[]
    for p,intervals in enumerate(base):
        tick(len(intervals))
        prefix=1-p
        slopes=[0]*k
        coeffs=[]
        for key,(start,width,var) in sorted(intervals.items(),key=lambda e:e[1][0]):
            tick(k+1)
            if start!=prefix:
                return None
            observed=[other[p][key][0]-start for other in increments]
            if slopes!=observed:
                return None
            coeffs.append(dict(key=key,minimum=[start-sum(observed),*observed],variable=var))
            prefix+=width
            if var is not None:
                slopes[var]+=1
        target=(n+1)//2 if p==0 else n//2
        if prefix!=target+k or slopes!=[1]*k:
            return None
        out.append(coeffs)
    return out
