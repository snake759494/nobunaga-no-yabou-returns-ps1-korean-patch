# 노부나가의 야망 리턴즈 (PS1) 비공식 한글패치

PS1 일본판 **信長の野望リターンズ (SLPS-00423)** 비공식 한국어 패치입니다. 모든 문장을 직접 번역했습니다. (v1.1, 2026-12-24)

**[패치 다운로드](../../releases/latest)** · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에는 패치 파일 `Nobunaga_no_Yabou_Returns_PS1_KO_v1.1.xdelta` (약 12MB, 무압축) 하나만 있습니다. 게임 원본과 완성 이미지는 제공하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『노부나가의 야망 리턴즈』(信長の野望リターンズ)는 코에이(光栄)의 역사 시뮬레이션 「노부나가의 야망」 시리즈 **첫 작품을 새로 만든 리메이크**입니다. PS1판은 1996년 8월 2일 일본에서 발매되었습니다.

1560년, 오다 노부나가(또는 2인 플레이의 다케다 신겐)가 되어 중부 일본 17개 나라의 통일을 노립니다. 봄·여름·가을·겨울마다 나라별로 한 번씩 명령을 내리는 간결한 규칙에, 육각 칸 전투와 새로 그린 지도·영상을 더했습니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 원본 Track 1 크기 | 57,591,072 바이트 |
| 원본 Track 1 MD5 | `19de6d41dbd8e77c74e6f6b937c0beee` |
| 원본 Track 1 SHA-1 | `7f998cb63c4c8611253606016e5a2f073603ddd6` |
| 원본 Track 1 SHA-256 | `56a246f86d603b64a1341f92ca46852b36545ccd05fcb830ec18a325155ec323` |
| xdelta 크기 | 12,254,772 바이트 |
| xdelta SHA-256 | `6acc29a703f6a14e5fedacb3d18b227e781d194d94e647fd79caff7e473f5486` |
| 결과 Track 1 크기 | 57,591,072 바이트 (원본과 같음) |
| 결과 Track 1 MD5 | `4bee7062599c102ec36bd161ef5b7183` |
| 결과 Track 1 SHA-256 | `9bf99cadb417843f53fc4c0c969f6c647ea862fbdba3896abbb938904456c1d8` |

## 적용 방법
1. 위 해시와 일치하는 **원본 `.bin`/`.cue`** (트랙 8개)를 준비합니다. CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.
   ```powershell
   Get-FileHash -Algorithm MD5 -LiteralPath '.\Nobunaga no Yabou - Returns (Japan) (Track 1).bin'
   ```
2. xdeltaUI 같은 도구로 **Track 1** 에 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 Track 1 BIN, Output File = 새 파일명)
   ```
   xdelta3 -d -s "Nobunaga no Yabou - Returns (Japan) (Track 1).bin" Nobunaga_no_Yabou_Returns_PS1_KO_v1.1.xdelta "Nobunaga no Yabou - Returns (Korean) (Track 1).bin"
   ```
3. Track 2~8(음악)은 원본을 그대로 씁니다. 결과 파일을 원본과 같은 폴더에 두세요.
4. 원본 `.cue` 를 복사해 이름을 바꾸고, 첫 번째 `FILE "..."` 줄만 새 Track 1 파일명으로 고칩니다.
5. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터에서 실행합니다.

원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 이어 하기는 게임 안 메모리 카드 저장을 쓰세요.

## 한글화 범위
- 명령·메뉴·보고·경고·전투·재해·엔딩 문구 전체 직접 번역 (기계 번역 사용하지 않음)
- 메모리 카드 확인·저장·불러오기 화면
- 다이묘 가문과 나라 이름, 전략 지도 위의 지명과 가문 이름표 (원본 위치·크기를 재서 다시 그림)
- 오프닝의 「역사 시뮬레이션 게임」, 패배 영상의 시구, 승리 영상의 글자 한글 자막
- 글꼴: 갈무리. 늘리거나 줄이지 않고 원래 크기로만 사용

### 그대로 둔 것
- 타이틀 로고는 가리지 않고, 위쪽 빈 곳에 작게 「노부나가의 야망 리턴즈」를 넣었습니다.
- 영상 속 붓글씨는 지우지 않고 아래에 자막을 넣었습니다.
- 음악, 영문 표기와 저작권 표기는 원본 그대로입니다.
- 메모리 카드 관리 화면(본체)에 보이는 저장 파일 이름은 본체가 한글을 표시하지 못해 원래 글자로 두었습니다.

## 확인 범위와 알려진 한계
- 원본 → xdelta → 결과가 바이트 단위로 같고, 바뀐 섹터의 오류 검사도 통과했습니다.
- 에뮬레이터에서 치트를 써 가며 모든 명령, 전투, 재해, 저장과 불러오기, 2인 플레이, 통일·사망 결말과 영상을 확인했습니다. 일부 결말·재해·경고 문구는 게임 함수를 직접 불러 화면에 띄워 확인했습니다.
- 새 게임부터 노부나가의 통일, 2인 플레이 신겐의 통일, 두 다이묘의 패망까지 자동 조작으로 이어서 진행했습니다. 병사와 군량 등은 치트로 바꿨으며, 치트 없이 끝까지 플레이하지는 않았습니다.
- 무작위로 명령을 내리는 여러 해 진행, 노부나가의 사망, 저장한 카드로 이어 하기도 확인했습니다.
- 메모리 카드 2개를 함께 꽂은 화면은 실제로 확인했고, 카드 손상·빠짐 같은 드문 오류 문구는 창을 강제로 띄워 확인했습니다.
- 위 해시와 같은 이미지에만 적용하세요.
- **PS1 실기에서는 확인하지 않았습니다.**

문제를 발견하면 Issues에 상황과 화면을 함께 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![시작 메뉴](docs/images/02_menu.png)<br>시작 메뉴 | ![능력치 정하기](docs/images/03_ability.png)<br>능력치 정하기 |
| ![전략 화면](docs/images/04_map.png)<br>전략 화면 | ![군사 명령](docs/images/05_command.png)<br>군사 명령 |
| ![공격할 나라 선택](docs/images/06_war.png)<br>공격할 나라 선택 | ![부전 동맹](docs/images/07_ally.png)<br>부전 동맹 |
| ![나라와 다이묘 정보](docs/images/08_info.png)<br>나라와 다이묘 정보 | ![전국 비교](docs/images/09_compare.png)<br>전국 비교 |
| ![명령 효과 미리 보기](docs/images/10_effect.png)<br>명령 효과 미리 보기 | ![재해](docs/images/11_disaster.png)<br>재해 |
| ![전투](docs/images/12_battle.png)<br>전투 | ![항복 확인](docs/images/13_surrender.png)<br>항복 확인 |
| ![불러오기](docs/images/14_load.png)<br>불러오기 | ![전국 통일](docs/images/15_win.png)<br>전국 통일 |
| ![패배 영상 자막](docs/images/16_movie.png)<br>패배 영상 자막 |  |

## 재빌드
번역문(`text/ko`)과 제작 도구(`tools`)를 공개합니다. 방법은 [docs/BUILD.md](docs/BUILD.md), 글꼴은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요. 게임 원본·일본어 원문·글꼴 파일은 넣지 않았습니다.
