# -*- coding: utf-8 -*-
"""토리코 배포 묶음 dist/Torico_KR_<VER>/ : 디스크별 xdelta + readme(CP949) + bat. 적용 결과 md5 = 빌드 md5 검증"""
import hashlib, os, shutil, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

VER = 'v0.9'
XDELTA = r'C:\claude\utils\xdelta.exe'
ROMS = r'D:\hospi\My Documents\한글패치\SS\ss'
NAME = 'Torico_KR_' + VER
TITLE = '월화무환담 토리코 (세가 새턴 일본판 2장) 한글 패치 ' + VER
ROM = {'A': 'Gekka Mugentan Torico (Japan) (Disc A) (Kyouchou-hen) (2M)', 'B': 'Gekka Mugentan Torico (Japan) (Disc B) (Houkai-hen) (2M)'}


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest().upper()


HEAD = """[ {disc} ]
{rom}.bin 에 패치하시면 됩니다. (파일이 하나뿐인 덤프)

원본md5 : {o}
패치md5 : {d}
"""

BODY = """

[ 적용 방법 ]

  1) 원본 bin 파일을 이 폴더에 복사 (두 장 모두 또는 한 장만)
{bins}
  2) 한글패치_적용.bat 실행 → 이름 끝에 [KR] 이 붙은 파일이 만들어집니다
  3) 만든 파일 이름을 원본 bin 이름으로 바꿔 넣고, cue 는 그대로 쓰세요
     (파일 크기는 원본과 같습니다. 두 장 모두 패치해 주세요)

  직접 적용:
    xdelta.exe -d -s "원본 bin" "패치 파일" "결과 파일"
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)


[ 바뀌는 것 ]

  - 자막이 없던 게임에 한글 자막을 넣었습니다 (동영상·이동 중 독백·대화·엔딩 대사)
  - 제목 그림(월화무환담), 흉조편/붕괴편, 디스크 교체 화면
  - 저장·불러오기 화면과 백업 RAM 안내문


[ 알려진 점 ]

  - 비명·감탄 같은 뜻 없는 소리에는 자막이 없습니다.
  - 제작진 명단은 원문 그대로입니다.
  - 이상한 곳이 있으면 알려 주세요.
"""

BAT = r"""@echo off
chcp 949 >nul
set "XD=%~dp0xdelta.exe"
set DONE=0
{blocks}
if "%DONE%"=="0" (
  echo   [오류] 원본 bin 파일을 이 폴더에 넣어 주세요 - readme 참고.
  pause & exit /b 1
)
echo   완료
pause
"""

BLOCK = r"""if exist "%~dp0{bin}" (
  "%XD%" -d -f -s "%~dp0{bin}" "%~dp0{patch}" "%~dp0{kbin}"
  if errorlevel 1 (
    echo   [오류] 디스크 {t} 패치 실패 - 원본이 다를 수 있습니다 - readme 의 원본md5 확인.
    pause & exit /b 1
  )
  echo   디스크 {t}: "{kbin}"
  set DONE=1
)
"""


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = os.path.join(ROOT, 'dist', NAME); os.makedirs(d, exist_ok=True); heads, blocks, bins = [], [], []
    def one(k):
        r = ROM[k]; src = os.path.join(ROMS, r, r + '.bin'); out = os.path.join(ROOT, 'work', k + '_kr.bin'); patch = '%s_Disc%s.xdelta' % (NAME, k); pp = os.path.join(d, patch); chk = os.path.join(ROOT, 'work', '_check%s.bin' % k)
        subprocess.run([XDELTA, '-e', '-A', '-9', '-f', '-s', src, out, pp], check=True); subprocess.run([XDELTA, '-d', '-f', '-s', src, pp, chk], check=True)
        o, want, got = md5(src), md5(out), md5(chk); os.remove(chk); assert got == want, (k, got, want); return k, r, patch, o, want, os.path.getsize(pp)
    from concurrent.futures import ThreadPoolExecutor
    for k, r, patch, o, want, z in ThreadPoolExecutor(2).map(one, 'AB'):
        heads.append(HEAD.format(disc='디스크 %s - %s' % (k, {'A': '흉조편', 'B': '붕괴편'}[k]), rom=r, o=o, d=want)); blocks.append(BLOCK.format(bin=r + '.bin', patch=patch, kbin=r + ' [KR].bin', t=k)); bins.append('       "%s.bin"' % r); print(k, '원본md5', o, '패치md5', want, patch, z)
    shutil.copy2(XDELTA, os.path.join(d, 'xdelta.exe'))
    readme = TITLE + '\n' + '=' * 60 + '\n\n' + '\n\n'.join(heads) + BODY.format(bins='\n'.join(bins))
    open(os.path.join(d, 'readme.txt'), 'wb').write(readme.replace('\n', '\r\n').encode('cp949'))
    open(os.path.join(d, '한글패치_적용.bat'), 'wb').write(BAT.format(blocks=''.join(blocks)).replace('\n', '\r\n').encode('cp949'))
    z = os.path.join(ROOT, 'dist', NAME + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(d)):
            zf.write(os.path.join(d, f), NAME + '/' + f)
    print('✅', d)
    for f in sorted(os.listdir(d)):
        print('  %-56s %12d' % (f, os.path.getsize(os.path.join(d, f))))
    print('  zip %s %d B · md5 %s' % (os.path.basename(z), os.path.getsize(z), md5(z)))


if __name__ == '__main__':
    main()
