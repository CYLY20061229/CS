import subprocess as s,sys,shlex,time,os
cmd=shlex.split(s.check_output(['make','-n','qemu'],text=True).splitlines()[-1])
for i in range(int(sys.argv[2])):
 base='../记录/'+sys.argv[1]+str(i)
 with open(base,'wb') as out,open(base+'.int','wb') as tr:
  p=s.Popen(cmd+['-d','int'],stdin=s.PIPE,stdout=out,stderr=tr)
  time.sleep(.6)
  p.stdin.write(b'hi\n');p.stdin.flush()
  for j in range(120):
   time.sleep(.005)
   if tr.tell()>150000 or open(base,'rb').read().count(b'sh> ')>=2:break
  p.terminate();p.wait()
 print(base,open(base).read()[-155:])
