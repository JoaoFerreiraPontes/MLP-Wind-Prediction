import re
cites=open('cites.tex').read()
cp={m.group(1):m.group(2) for m in re.finditer(r'\\defref\{([^}]*)\}\{(.*?)\}\{',cites)}
art=open('artigo.tex').read()
keys=sorted({k.strip() for g in re.findall(r'\\cite[t]?\{([^}]*)\}',art) for k in g.split(',')})
refs=open('../tex9/refs.tex').read()
body=refs.split('\\raggedright',1)[1].rsplit('\\end{singlespace}',1)[0]
ents=[e.strip() for e in body.split('\n\n') if e.strip()]
out=[];miss=[]
for k in keys:
    lab=cp[k]; 
    sur=re.split(r'[ ;,]',lab.replace('\\textit{et al.}',''))[0].rstrip('.')
    yr=(re.findall(r"(\d{4}[a-z]?)",lab) or ["s.d."])[-1]
    c=[e for e in ents if e.upper().startswith(sur.upper()) and yr[:4] in e]
    if len(c)!=1: miss.append((k,lab,len(c),[x[:60] for x in c]))
    else: out.append(c[0])
print(miss)
seen=[];[seen.append(e) for e in sorted(out,key=lambda s:s.upper()) if e not in seen]
open('refs_art.tex','w').write('\n\n'.join(seen)+'\n')
print(len(keys),len(seen))
