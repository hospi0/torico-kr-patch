# -*- coding: utf-8 -*-
"""make_dist.py 다음에 실행: 트랙이 나뉜 원본(Track 1 = 데이터, Track 2 = 음악)용 패치를 같은 묶음 dist/Torico_KR_<VER>/ 에 합친다 — 내용은 make_dist.py 와 같은 빌드(work/{A,B}_kr.bin)의 앞부분"""
import os, sys, hashlib, shutil, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_dist as M
NAME = M.NAME; D = os.path.join(M.ROOT, 'dist', NAME)
FULL = {'A': '146F0F77ACDBA645DF44C551B2DDBEEE', 'B': 'C67D130568C8D4AC44DE319B4A3BB16F'}   # 공개한 v0.9 결과


def one(k):
    r = M.ROM[k]; p = os.path.join(M.ROMS, 'gekka', r, r, r + ' (Track %d).bin'); src = p % 1
    b = open(os.path.join(M.ROOT, 'work', k + '_kr.bin'), 'rb').read(); assert hashlib.md5(b).hexdigest().upper() == FULL[k], k
    n = os.path.getsize(src); assert b[n:] == open(p % 2, 'rb').read(), '음악 트랙이 다르다'
    out, chk = (os.path.join(M.ROOT, 'work', '_t1_%s%s.bin' % (x, k)) for x in ('kr', 'chk')); open(out, 'wb').write(b[:n])
    patch = '%s_Disc%s_Track1.xdelta' % (NAME, k); pp = os.path.join(D, patch)
    subprocess.run([M.XDELTA, '-e', '-A', '-9', '-f', '-s', src, out, pp], check=True); subprocess.run([M.XDELTA, '-d', '-f', '-s', src, pp, chk], check=True)
    want, got = M.md5(out), M.md5(chk); os.remove(out); os.remove(chk); assert want == got
    return k, r + ' (Track 1)', patch, M.md5(src), want


HOW = """

[ 적용 방법 ]

  1) 갖고 계신 원본 bin 파일을 이 폴더에 복사 (두 장 모두 또는 한 장만)
     · 디스크마다 bin 이 하나인 덤프   → 그 bin
     · 디스크마다 bin 이 둘인 덤프     → 이름 끝이 (Track 1).bin 인 것만
  2) 한글패치_적용.bat 실행 → 이름 끝에 [KR] 이 붙은 파일이 만들어집니다 (덤프 종류는 알아서 고릅니다)
  3) 만든 파일 이름을 원본 bin 이름으로 바꿔 넣고, cue 와 트랙 2번은 그대로 쓰세요
     (파일 크기는 원본과 같습니다. 두 장 모두 패치해 주세요)

  직접 적용:
    xdelta.exe -d -s "원본 bin" "패치 파일" "결과 파일"
    bin 이 하나인 덤프 = {n}_DiscA.xdelta / {n}_DiscB.xdelta
    트랙이 나뉜 덤프   = {n}_DiscA_Track1.xdelta / {n}_DiscB_Track1.xdelta
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)
"""

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); heads, blocks = [], []
    T1 = {x[0]: x for x in ThreadPoolExecutor(2).map(one, 'AB')}
    for k in 'AB':
        r = M.ROM[k]; o = M.md5(os.path.join(M.ROMS, r, r + '.bin')); _, r1, p1, o1, w1 = T1[k]; p0 = '%s_Disc%s.xdelta' % (NAME, k); assert os.path.exists(os.path.join(D, p0))
        heads.append('[ 디스크 %s - %s ]\n\n%s.bin 에 패치하시면 됩니다. (bin 이 하나인 덤프)\n원본md5 : %s\n패치md5 : %s\n\n%s.bin 에 패치하시면 됩니다. (트랙이 2개로 나뉜 덤프 - 트랙 1번에만)\n원본md5 : %s\n패치md5 : %s\n' % (k, {'A': '흉조편', 'B': '붕괴편'}[k], r, o, FULL[k], r1, o1, w1))
        for rr, pp in ((r, p0), (r1, p1)): blocks.append(M.BLOCK.format(bin=rr + '.bin', patch=pp, kbin=rr + ' [KR].bin', t=k))
    readme = M.TITLE + '\n' + '=' * 60 + '\n\n' + '\n\n'.join(heads) + HOW.format(n=NAME) + '\n\n' + M.BODY[M.BODY.index('[ 바뀌는 것 ]'):]
    open(os.path.join(D, 'readme.txt'), 'wb').write(readme.replace('\n', '\r\n').encode('cp949'))
    open(os.path.join(D, '한글패치_적용.bat'), 'wb').write(M.BAT.format(blocks=''.join(blocks)).replace('\n', '\r\n').encode('cp949'))
    z = D + '.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f: [f.write(os.path.join(D, x), NAME + '/' + x) for x in sorted(os.listdir(D))]
    print('zip', os.path.getsize(z), M.md5(z), os.listdir(D))
