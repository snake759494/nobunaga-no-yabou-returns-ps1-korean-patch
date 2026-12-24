# 직접 빌드하기

## 준비물
- 원본 디스크 이미지(README의 해시와 일치). 원본이 있는 폴더에 이 저장소의 `tools` 를 두고, 모든 명령은 그 폴더에서 실행합니다.
- Python 3.12 이상, `pip install pillow numpy scipy opencv-python capstone keystone-engine`
- 글꼴: `FONT_CREDITS.md` 참고
- xdelta3

## 번역문
`text/ko` 의 `main.txt`, `stack.txt` 를 `work/tr/` 에 둡니다. `main.txt` 는 `파일오프셋|본문`(`|` 는 줄바꿈), `stack.txt` 는 코드가 스택에 직접 만드는 문구로 `함수:스택오프셋|본문` 입니다. `{이름:칸수}` 는 정해진 칸 안에 들어가는 이름표로 그립니다.

## 순서
1. 원본의 파일들을 `work/ex/` 에 추출 (`iso.py` 의 `Disc` 사용)
2. `gfx.py` — 지도 지명과 가문 이름표
3. `moviek.py` — 영상 글자와 자막
4. `build.py` — 실행 파일 (`-w` 는 문장 폭 비교)
5. `disk.py` — 원본을 복사해 한글판 Track 1 작성
6. `chk.py` — 바뀐 섹터의 오류 검사와 바뀐 파일 목록
7. `xdelta3 -e -0 -S none -f -s 원본.bin 결과.bin 패치.xdelta`

## 검수 도구
- `host.py`, `boot.py`, `emu.py`, `s.py`, `p.py`, `par.py` — 에뮬레이터 코어를 화면 없이 띄워 키 입력·메모리 접근·화면 저장. 코어 위치는 환경변수 `CORE` 로 지정
- `monkey.py` — 무작위로 조작하면서 화면에 나온 문구를 기록
- `call.py` — 결말·재해·알림 창을 게임 함수로 직접 띄우기
- `full.py` — 화면을 보고 판단하며 새 게임부터 결말까지 이어서 진행
- `callers.py` — 문구를 쓰는 함수와 호출 위치 찾기

도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요할 수 있습니다.
