import subprocess as s,sys,time,shlex
cmd=shlex.split(s.check_output(['make','-n','qemu'],text=True).splitlines()[-1])
p=s.Popen(cmd,stdin=s.PIPE)
try:
 time.sleep(1)
 for a in sys.argv[1:]:
  for b in (a+'\n').encode():
   p.stdin.write(bytes([b]));p.stdin.flush();time.sleep(.015)
  time.sleep(10 if a=='stride_test' else 1.3)
finally:
 p.terminate();p.wait()
