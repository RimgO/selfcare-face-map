import sys, datetime
t=open('tools/template.html',encoding='utf-8').read()
d=open('data.json',encoding='utf-8').read()
open('index.html','w',encoding='utf-8').write(t.replace('__DATA__',d).replace('__DATE__',sys.argv[1] if len(sys.argv)>1 else datetime.date.today().isoformat()))
