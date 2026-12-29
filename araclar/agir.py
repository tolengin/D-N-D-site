# -*- coding: utf-8 -*-
"""Ağır işlerin sıra kapısı (2026-12-28): ajanlar aynı anda çalışırken bilgisayar kasılmasın.
Bütün Blender ve görünmez tarayıcı işleri buradan başlar. Bu işler 8 iş parçacığının 6'sını kullanır; kalan ikisi sana ve ajanların
küçük betiklerine kalır, toplam %85–90'ı geçmesin (kullanıcının kuralı, 2026-12-29). Aynı anda en çok 2 Blender ve 1 tarayıcı çalışır, bellek ya da işlemci doluysa yer açılana kadar bekler.

  python araclar/agir.py blender araclar/x.py -- fighter          (Blender'ı görünmez, 3 iş parçacığıyla açar)
  python araclar/agir.py tarayici araclar/test/sahne_test.ps1     (ekran kartı isteyen deneme; betik .ps1)
Kapı dolunca iş hata vermez, sırasını bekler (en çok 20 dk)."""
import ctypes, ctypes.wintypes as W, msvcrt, os, pathlib, subprocess, sys, tempfile, time

BLENDER = r'C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
YER = {'blender': 2, 'tarayici': 1}          # aynı anda en çok kaç tane
EN_COK_CPU, EN_AZ_RAM = 80, 3.0              # yeni iş ancak işlemci bunun altındayken ve bu kadar GB boşken başlar
K32 = ctypes.WinDLL('kernel32', use_last_error=True)

def ram():
    class M(ctypes.Structure): _fields_ = [('n', W.DWORD), ('yuk', W.DWORD)] + [(f'a{i}', ctypes.c_ulonglong) for i in range(7)]
    m = M(); m.n = ctypes.sizeof(M); K32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.a1 / 2 ** 30

def cpu(sn=1.5):
    def oku():
        t = [W.FILETIME() for _ in range(3)]; K32.GetSystemTimes(*map(ctypes.byref, t)); return [(x.dwHighDateTime << 32) + x.dwLowDateTime for x in t]
    a = oku(); time.sleep(sn); b = oku(); bos, cek, kul = (y - x for x, y in zip(a, b)); return 100 * (1 - bos / max(1, cek + kul))

def kapi(tur):
    """Boş bir yer kapar; dosya kilidi iş bitince (ya da çökünce) kendiliğinden açılır."""
    d = pathlib.Path(tempfile.gettempdir()) / 'dnd-agir'; d.mkdir(exist_ok=True); bas, dedi = time.time(), False
    while time.time() - bas < 1200:
        for i in range(YER[tur]):
            f = open(d / f'{tur}-{i}', 'w')
            try: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError: f.close(); continue
            if ram() > EN_AZ_RAM and cpu() < EN_COK_CPU: return f
            f.close(); break
        if not dedi: print('agir: sirada bekliyor', flush=True); dedi = True
        time.sleep(3)
    sys.exit('agir: 20 dakikada yer acilmadi')

if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in YER: sys.exit(__doc__)
    tur, is_, ek = sys.argv[1], sys.argv[2], sys.argv[3:]
    if tur == 'blender': komut = [BLENDER, '--background', '--factory-startup', '-t', '3', '--python-exit-code', '1', '--python', is_, *ek]
    else: komut = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', is_, *ek]
    kilit = kapi(tur); n = os.cpu_count()
    K32.GetCurrentProcess.restype = W.HANDLE; K32.SetProcessAffinityMask.argtypes = (W.HANDLE, ctypes.c_size_t)
    K32.SetProcessAffinityMask(K32.GetCurrentProcess(), (1 << n) - 4)      # ilk iki iş parçacığı boş kalır; açılan programlar bunu devralır
    p = subprocess.run(komut, creationflags=0x4000)                         # 0x4000: normalin altında öncelik
    sys.exit(p.returncode)
