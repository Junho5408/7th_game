# 새 캐릭터 만드는 순서

레퍼런스(턴어라운드 시트 + 영상)를 받으면 이 순서대로 만듭니다. 목표는 언제나 하나, **레퍼런스와 똑같아 보이는 것**입니다.
기준 수준은 이미 만든 두 캐릭터(`rabbit`, `lady`)이고, 새 캐릭터는 `lady` 폴더를 복사해서 시작합니다.

## 한눈에 보기

| 순서 | 하는 일 | 파일 |
|---|---|---|
| 1 | 시트에서 치수 재기 | `view/versus.py` 맨 위의 `PX`, `CHIN`, `C` |
| 2 | 뼈대와 색 정하기 | `<이름>/build.py` |
| 3 | 무늬 그리기 | `<이름>/paint.py` |
| 4 | 머리 → 몸 → 치마 순서로 모양 만들기 | `head.py`, `body.py`, `skirt.py` |
| 5 | 시트와 나란히 놓고 비교, 고치기 | `view/versus.py` |
| 6 | 영상 보고 동작 만들기 | `moves.py` |
| 7 | **품질 체크 에이전트**가 채점 → 고치기 → 다시 채점 | `.claude/agents/quality-check.md` |
| 8 | 게임에 넣기: 조작, 이펙트, 필살기 | `game/js/<이름>/` |
| 9 | 자동 검사 | `check/run.sh` |

5단계와 7단계는 통과할 때까지 반복합니다. 합격선은 "7점 미만인 항목 없음, 평균 8점 이상"입니다.

## 준비물

```bash
python3 -m venv /tmp/work/v && /tmp/work/v/bin/pip install bpy numpy pillow
```

```bash
mkdir -p /tmp/work/web && cd /tmp/work/web && npm init -y && npm install three@0.180.0
```

```bash
export THREE_DIR=/tmp/work/web/node_modules/three
```

레퍼런스 그림과 영상은 저작권이 있으니 저장소에 넣지 않습니다.

## 1. 시트에서 치수 재기

- 정면·측면·후면의 몸 중심선(px), 키(px)를 재고 1단위가 몇 px인지 정합니다. 사람 키가 약 30~34단위입니다.
- 턱, 어깨, 허리, 골반, 무릎, 발목 높이를 먼저 적고 그 숫자로만 만듭니다. 눈대중으로 만들면 대각선과 측면에서 틀어집니다.
- 시트에 안 보이는 곳(대각선, 등, 손)은 영상에서 잘라 옵니다.

## 2~4. 모양 만들기

```bash
cd pipeline/lady && OUT=/tmp/work/out /tmp/work/v/bin/python build.py --still
```

- `--still`은 동작을 빼고 빠르게(약 10초), 빼면 동작까지(약 17초), `--blend`는 Blender 파일도 저장합니다.
- `kit.py`에 있는 것: 뼈대(`rig.chain`), 관(`C.tube`), 공, 가중치, 그림판(`Paint`), 외곽선, GLB 저장.
- 좌표는 x = 캐릭터의 왼쪽, -y = 앞, z = 위. 모든 뼈는 기본 자세에서 회전이 0입니다.

## 5. 나란히 비교

```bash
/tmp/work/v/bin/python pipeline/view/versus.py /tmp/work/out/lady.glb sheet.jpg cmp.png F:0,.3,6 S:0,-17,30 B:0,-17,28
```

```bash
node pipeline/view/shoot.cjs /tmp/work/out/lady.glb look.png 480 640 "az=45,z=0,h=8" "az=90,z=-14,h=40,pose=Run@.2"
```

위가 레퍼런스, 아래가 우리 모델이고 축척이 같습니다. **정면만 보지 말고 45도와 90도를 매번 같이 봅니다.**

## 6. 동작

- 영상에서 한 동작을 초당 8~15장으로 잘라 시작, 정점, 끝 자세를 고릅니다.

```bash
ffmpeg -ss 95.8 -t 5.8 -i ref.mp4 -vf "fps=4.4,scale=480:-1,tile=5x5" -frames:v 1 frames.png
```

- 동작은 손과 발의 위치로 적습니다(`moves.py`). 걷기와 달리기는 속도와 보폭을 넣으면 발이 미끄러지지 않게 만들어집니다.
- 머리카락, 치마, 꼬리는 동작에 넣지 않습니다. 게임 안에서 `game/js/sway.js`가 실시간으로 흔듭니다. 무게감은 `build.py`의 `sway` 값으로 바꿉니다.

## 7. 품질 체크

만든 쪽이 스스로 채점하면 점수가 후해집니다. 반드시 **따로 띄운 에이전트**에게 맡깁니다.

1. 모델 사본, 시트, 영상, 기준 캐릭터 사진의 위치만 알려 줍니다. 내 의견이나 고친 내용은 말하지 않습니다.
2. 항목별 점수와 "가장 점수를 올릴 수정 5가지"를 받습니다.
3. 고치고 새 에이전트에게 다시 맡깁니다.

## 8. 게임에 넣기

- 모델은 `game/model/<이름>.glb`, 불러오기는 `game/js/model.js`(공용)입니다.
- `game/js/lady/`를 본보기로 `player.js`(조작과 판정), `magic.js`(이펙트), `ult.js`(필살기 컷)를 만듭니다.
- `game/js/main.js`에서 `WHO`로 갈라지는 줄과 `game/index.html`의 선택 화면에 한 줄씩 추가합니다.
- 선택 화면 사진은 이렇게 만듭니다.

```bash
WHO=lady node pipeline/check/portrait.cjs
```

- 필살기와 스킬은 영상 프레임과 같은 순간을 뽑아 컷마다 비교합니다.

```bash
WHO=lady node pipeline/check/film.cjs ult 0.5,1.2,1.8,2.9,3.5,4.2,4.8
```

## 9. 자동 검사

```bash
pipeline/check/run.sh
```

발 미끄러짐, 공격 적중, 스킬과 필살기가 끝난 뒤 정상 자세로 돌아오는지, 건너뛰기, 휴대폰 버튼, 콘솔 오류를 봅니다.
이 환경처럼 그래픽카드가 없는 곳에서는 `g4a`의 이동·질주·정지 세 항목이 느린 화면 때문에 실패로 나옵니다. 같은 내용을 `sprint`가 다시 확인합니다.

## 겪은 함정

| 증상 | 원인과 해결 |
|---|---|
| 정면은 닮았는데 대각선이 다름 | 얼굴 앞뒤 깊이를 안 쟀음. 볼, 눈두덩, 코의 측면 윤곽부터 맞추기 |
| 치마와 머리가 옆으로 날아감 | 물리의 기준축이 모델 축과 다름. 뼈 뿌리의 부모 좌표를 쓸 것 |
| 옷에 계단 모양 얼룩 | 텍스처의 얇은 선을 크게 늘려 씀. 빈 부분을 쓰도록 UV를 옮기기 |
| 오목한 천 조각에 구멍이나 겹침 | 중심점이 아니라 가운데 선을 향해 면을 만들기 |
| 볼빵빵이 풍선처럼 보임 | 부풀리는 게 아니라 **유리에 눌린 볼**. 앞면은 평평하게, 살은 옆으로 밀려나게 |
| 필살기 뒤에 자세가 안 돌아옴 | 컷에서 바꾼 뼈 값을 끝날 때 되돌리기. `neck`, `ret` 검사로 확인 |
| 물체 이름이 `Hair`, `Face` | 첫 캐릭터 전용 처리가 켜짐. `model.js`가 이름을 바꿔 막고 있음 |

## 첫 캐릭터(마술사 토끼)의 원본 스크립트

`rabbit/` 폴더에 있습니다. `/tmp/work`에 복사해서 돌리도록 경로가 적혀 있고, 순서는 다음과 같습니다.
`head/face_tex.py` → `head/build.py` → `body/tex.py`, `body/build_body.py` → `rig/rig.py` → `rig/go3.sh`(동작 굽기, 압축).
새 캐릭터는 이 방식 대신 `kit.py`를 씁니다. 더 짧고 빠릅니다.
