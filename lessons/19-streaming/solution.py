import json
def assemble(chunks,max_line=4096):
    buf=b''; out=[]; done=False
    for chunk in chunks:
        buf+=chunk
        while b'\n' in buf:
            line,buf=buf.split(b'\n',1)
            if len(line)>max_line or done: raise ValueError('invalid frame')
            event=json.loads(line.decode('utf8'))
            if not isinstance(event,dict): raise ValueError('event')
            if set(event)=={'delta'} and isinstance(event['delta'],str): out.append(event['delta'])
            elif set(event)=={'done'} and event['done'] is True: done=True
            else: raise ValueError('event')
        if len(buf)>max_line: raise ValueError('line limit')
    if buf or not done: raise ValueError('incomplete')
    return ''.join(out)
