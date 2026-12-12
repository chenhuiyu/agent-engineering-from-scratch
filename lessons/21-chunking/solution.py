def chunk(doc_id,text,size,overlap):
    if not 0<=overlap<size: raise ValueError('window')
    words=text.split(); out=[]
    for i in range(0,len(words),size-overlap):
        j=min(i+size,len(words)); out.append((doc_id,i,j,' '.join(words[i:j])))
        if j==len(words): break
    return out
