# Очередь чистового рендера: python film_all.py blender.exe film.blend папка 01 02 … Каждая сцена в своём процессе, при сбое до трёх попыток
import sys,os,subprocess as sp,ctypes,time
B,F,O=sys.argv[1:4]; J=os.path.join(os.path.dirname(os.path.abspath(__file__)),'film_job.py')
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # пока идёт рендер, компьютер не засыпает
L=lambda *a: open(O+'/log.txt','a',encoding='utf8').write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n')
for no in sys.argv[4:]:
    for k in range(3):
        if os.path.exists(O+f'/{no}.ok') or os.path.exists(O+'/stop'): break
        L(no,'старт',k+1); c=sp.run([B,'-b',F,'--python',J,'--',no,O],stdout=open(O+f'/{no}.log','a'),stderr=sp.STDOUT,creationflags=0x08000000|0x4000).returncode; L(no,'конец',c,os.path.exists(O+f'/{no}.ok'))
L('ОЧЕРЕДЬ ЗАКОНЧЕНА')
