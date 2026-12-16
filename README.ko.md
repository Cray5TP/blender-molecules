<p align="center"><img src="assets/hero.ko.png" alt="블렌더 안의 분자와 결정, 결합 검증 완료. 결합 256개 중 256개를 찾았고 전부 실측이에요." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/Blender-5.2.4_LTS_%7C_5.3.0-e76624?style=flat-square" alt="Blender 5.2.4 LTS, 5.3.0">
  <img src="https://img.shields.io/badge/tests-14_pytest_%2B_8_Blender_checks-00a888?style=flat-square" alt="pytest 14개와 블렌더 자체 점검 8개 통과">
  <img src="https://img.shields.io/badge/bonds_found-256%2F256-338ced?style=flat-square" alt="결합 256개 중 256개">
</p>

<h1 align="center">🧪 PubChem 분자 12개의 결합 256개를 하나도 안 놓치고 찾았고,<br>원자 5,000개가 1.5초 만에 만들어져요.</h1>

<h3 align="center">blender-molecules는 SDF/MOL 파일, ASE 결정, 2D 시트에서 블렌더 5.x 안에 원자·결합·다면체를 만들어 줘요.<br>블렌더 5.3.0과 5.2.4 LTS에서 같은 PC로 직접 쟀어요. 추정값은 없어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 256 / 256</h2><b>결합을 찾았고, 빠진 것도 잘못 찾은 것도 0개</b><br><sub>분자 12개, PubChem 자체 결합표와 비교</sub></td>
<td align="center" width="33%"><h2>⚡ 1.5초</h2><b>원자 5,000개 + 결합 7,399개</b><br><sub>블렌더 5.3.0 (5.2.4는 1.4초), 3번 중앙값, 렌더 제외</sub></td>
<td align="center" width="33%"><h2>🚀 209배</h2><b><code>bmesh.ops</code> 반복보다 빠른 결합 메시</b><br><sub>막대 1,200개: 10.1초 대신 48 ms</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-작동-방식">⚙️ 작동 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="Eevee로 그린 데모 5개: 카페인, 벤젠, NaCl, 그래핀, CaTiO3. 겹치는 구는 0개" width="100%"></p>

<p align="center"><img src="assets/growth.gif" alt="카페인이 원자 하나씩 자라고, 결합이 각 원자에서 뻗은 뒤, 분자가 한 바퀴 돌아요" width="40%"></p>

## 🌱 처음이라면

화학에서는 분자를 공(원자)을 막대(결합)로 이은 모양으로 그려요. 무료 3D 프로그램인 블렌더에서 그 모습을 만들려면 보통 큰 애드온을 쓰거나 몇 시간 손으로 작업해야 해요. 이 저장소는 작은 파이썬 함수 모음이에요. 분자 파일, 결정, 그래핀 같은 납작한 판을 주면 결합을 찾고, 3D 물체를 만들고, 카메라와 조명까지 세팅해 줘요. 깔끔한 분자 그림이나 애니메이션이 필요한 학생·선생님·디자이너를 위한 거예요. 맨 위의 "256 / 256"은 실제 분자 12개에서 찾은 결합을 공개 화학 데이터베이스인 PubChem의 공식 결합 목록과 비교했더니 빠진 것도 남는 것도 없었다는 뜻이에요.

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 원소와 xyz 좌표만 나열된 벤젠 데이터예요. 오른쪽은 같은 원자로 `blender_molecules`가 거리에서 결합 12개를 찾아 만든 볼앤스틱 장면을 Eevee로 렌더한 것이에요. `BLENDER=<blender> python analysis/before_after.py`로 만들었어요.

## 🤔 왜 만들었나요

분자를 블렌더에 넣으려면 보통 큰 애드온이 필요하거나 공-막대 모델을 손으로 만들어야 해요. 이 저장소는 스크립트에서 부르는 작은 함수 모음이에요. 구조를 읽고, 결합을 찾고, 깔끔한 형상을 만들고, 카메라와 조명까지 둘러 줘요. 위 데모는 전부 [`examples/render_demos.py`](examples/render_demos.py)로 그렸고, 결합 검출은 눈대중이 아니라 실제 PubChem 기록과 비교해서 확인했어요.

| 부품 | 하는 일 | 블렌더 필요 |
|---|---|:-:|
| `chem.read_sdf` / `parse_sdf` | V2000 mol/SDF를 `atoms`, `bonds`로 읽어요 | 아니요 |
| `chem.guess_bonds` | 거리 기반 결합(공유 반지름 x 허용치), 원소 쌍 필터, 격자 탐색 | 아니요 |
| `chem.find_overlaps` | 렌더 전에 서로 파고든 구, 자기 원자에 가려진 결합을 찾아요 | 아니요 |
| `chem.from_ase` | `ase.Atoms`를 `atoms`로 바꿔요 | 아니요 |
| `structures` | 물, 벤젠, 암염, 이상적 페로브스카이트, 그래핀을 코드로 생성 | 아니요 |
| `pubchem.fetch` | 이름이나 CID로 3D SDF를 받아 캐시해요 (다운로드 사이 0.25초 대기) | 아니요 |
| `build` | 원자(구 메시 하나 공유) + 결합(메시 하나), `ball_stick`·`spacefill`·`stick`, 이중·삼중 결합은 나란한 막대로 | 예 |
| `bond_objects` | 반쪽 결합마다 오브젝트 하나, 원자에서 결합이 자라나는 애니메이션용 | 예 |
| `polyhedra`, `cell_edges` | 리간드의 볼록 껍질(TiO6 등), 단위 격자 선 | 예 |
| `stage` | Eevee 설정, 분자에 맞춘 카메라, 면광원 3개, 배경 | 예 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="pytest, 블렌더 자체 점검, render_demos.py의 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/blender-molecules
cd blender-molecules
python -m pytest tests -q                                            # 순수 파이썬 부분, 오프라인
blender -b --factory-startup --python selftest.py                     # 블렌더 부분, Eevee용 GPU 필요
blender -b --factory-startup -P examples/render_demos.py -- --out out # 데모 5개 (카페인·벤젠은 PubChem에서 받아요)
```

설치할 패키지는 없어요. 블렌더 안에서 폴더를 `sys.path`에 넣으면 돼요.

```python
import sys; sys.path.insert(0, "/path/to/blender-molecules")
import blender_molecules as bm
from blender_molecules import chem, pubchem

atoms, bonds = chem.read_sdf(pubchem.fetch("caffeine"))      # 처음 한 번만 받고 이후엔 캐시
print(chem.find_overlaps(atoms, bonds))                      # {'spheres': [], 'hidden_bonds': []}
bm.build(atoms, bonds, style="ball_stick")
bm.stage(atoms, size=(960, 960))                              # 카메라 + 조명 + Eevee
```

ASE 결정은 이렇게 써요. ASE는 LGPL이라 포함하지 않았고 블렌더에도 들어 있지 않아요. 블렌더의 numpy를 덮어쓰지 않도록 `pip install ase --no-deps --target <폴더>`로 설치하고 그 폴더를 `sys.path`에 추가하세요. 두 블렌더 버전에서 import와 `from_ase`가 되는 것까지 확인했고, `ase.build`는 scipy도 필요해요.

```python
from ase import Atoms
cu = Atoms("Cu4", scaled_positions=[(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)], cell=[3.61] * 3, pbc=True) * (3, 3, 3)
atoms = chem.from_ase(cu); bm.build(atoms, chem.guess_bonds(atoms))
```

이온 결정과 다면체는 결합을 원하는 쌍으로만 제한해요(`only={("Ti", "O")}`). 그 다음 `bm.polyhedra(atoms, "Ti", "O", 2.3, bm.mat_glass("poly"))`를 부르면 돼요. 색은 이름으로 찾는 재질에 들어 있어서 `build` 전에 `bm.mat_atom("Ti", color=(...))`를 부르면 그 원소 색이 바뀌어요.

## 📊 결과

**숫자 읽는 법:** 결합 찾기는 빠진 것(안 그려진 막대)도 남는 것(가짜 막대)도 없는 게 목표라서, 256 / 256에 0과 0이면 가장 좋은 결과예요. 허용 오차 그래프는 안전한 구간을 보여 줘요. 1.05~1.30에서는 가짜 결합이 없고 기본값 1.15가 그 안에 있어요. 1.70이면 전체 결합의 3분의 1이 가짜로 생겨요. 시간은 낮을수록 좋아요. 원자 5,000개에 1.5초면 거의 즉시 같은 느낌이고, 209배는 같은 일이 10초 걸리던 것이 약 48 ms로 줄었다는 뜻이에요. 이 숫자는 작은 유기 분자에서만 잰 것이라(한계 참고) 금속이나 결정에서도 같다고 생각하면 안 돼요.

<table>
<tr>
<td width="50%"><img src="assets/fig2-bonds.ko.png" alt="분자 12개의 결합 256개 중 256개를 찾음"><br><sub><b>그림 1</b> 물부터 콜레스테롤(원자 74개)까지 PubChem 분자 12개에서 결합 256개 중 256개를 찾았고, 빠진 것과 잘못 찾은 것은 0개예요.</sub></td>
<td width="50%"><img src="assets/fig4-tolerance.ko.png" alt="허용치별 결합 검출 정밀도"><br><sub><b>그림 2</b> 허용치 1.05~1.30에서는 잘못된 결합이 0개, 1.50에서 3개, 1.70에서 137개(전체의 3분의 1)예요. 기본값은 1.15예요.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/fig1-build.ko.png" alt="원자 수에 따른 빌드 시간"><br><sub><b>그림 3</b> 원자 5,000개 + 결합 7,399개가 5.3.0에서 1,469 ms, 5.2.4에서 1,362 ms 걸려요. 결합 없는 공간 채움 모델은 341 ms예요.</sub></td>
<td width="50%"><img src="assets/fig3-render.ko.png" alt="데모별 Eevee 렌더 시간"><br><sub><b>그림 4</b> 960 px Eevee 스틸 한 장은 10번 중 9번이 0.18~0.49초, 한 번이 1.08초였어요.</sub></td>
</tr>
</table>

**측정 환경** (Windows 11, Ryzen 9 7950X3D, RTX 4070 SUPER, 순수 부분은 Python 3.12.8, 블렌더 안은 블렌더 자체 Python 3.13, 2026-12-14):

| 숫자 | 명령 | 원본 결과 |
|---|---|---|
| PubChem 대비 결합, 허용치 스윕 | `python analysis/bench_bonds.py analysis/bonds.json` | [`analysis/bonds.json`](analysis/bonds.json) |
| 원자 수별 빌드 시간 (20~5,000) | `blender -b --factory-startup -P analysis/bench_build.py -- analysis/build-5.3.0.json` | [`build-5.3.0.json`](analysis/build-5.3.0.json), [`build-5.2.4.json`](analysis/build-5.2.4.json) |
| 막대 메시 209배 | `blender -b --factory-startup -P analysis/bench_cyl.py -- analysis/cyl-5.3.0.json` | [`cyl-5.3.0.json`](analysis/cyl-5.3.0.json), [`cyl-5.2.4.json`](analysis/cyl-5.2.4.json) |
| 데모별 렌더 시간·겹침 | `blender -b --factory-startup -P examples/render_demos.py -- --out out` | [`render-5.3.0.json`](analysis/render-5.3.0.json), [`render-5.2.4.json`](analysis/render-5.2.4.json) |
| 자체 점검 | `blender -b --factory-startup --python selftest.py` | [`selftest-5.3.0.log`](analysis/selftest-5.3.0.log), [`selftest-5.2.4.log`](analysis/selftest-5.2.4.log) |

209배는 5.3.0에서 막대 1,200개일 때 값이에요(10,064.7 ms 대 48.1 ms). 5.2.4에서는 12,363 ms 대 40.9 ms예요. 두 방법이 만든 면은 28,800개로 똑같아요.

## ⚙️ 작동 방식

- **결합**은 균일 격자로 찾아요(칸 크기 = 가능한 가장 큰 결합 컷오프). 그래서 원자 5,000개짜리 시트도 순수 파이썬으로 약 100 ms예요. `거리 < (공유반지름_i + 공유반지름_j) x 1.15`이면 결합으로 봐요. 0.4 A보다 가까운 쌍(겹친 원자)은 무시해요.
- **형상**: 모든 원자가 UV 구 메시 하나를 공유하고 재질은 오브젝트에 달아요. 결합은 메시 하나에 원소마다 재질 슬롯 하나를 두어서 반쪽 결합이 각 원자 색을 받아요. 막대는 면을 직접 만들어요. `bmesh.ops.create_cone`을 반복하면 메시에 막대가 쌓일수록 느려지기 때문이에요(위 표의 209배 행).
- **모양**: 클리어코트가 있는 Principled BSDF("표지 아트 플라스틱")예요. 다면체는 알파 블렌딩이라 Eevee와 Cycles 둘 다 돼요.
- **겹침 점검**: `find_overlaps`는 가까운 모든 쌍의 실제 구 반지름을 비교해요. 데모 5개에서 서로 파고든 구 0개, 자기 원자에 가려진 결합 0개로 나왔고, 렌더도 전부 눈으로 확인했어요.
- **테스트**: 순수 부분은 pytest 14개(SDF 왕복, 결합 수, 무작위 원자 300개에서 격자 탐색과 전수 비교, 겹침, 다운로드를 흉내 낸 PubChem 캐시), 블렌더 부분은 자체 점검 8개(형상 개수, 스타일별 반지름, 결합 차수, `bond_objects` 방향, 팔면체, 재질 재사용, 실제 Eevee 렌더 3장)예요.

## ⚠️ 한계

- **거리 기반 결합뿐이에요.** 추정한 결합은 모두 차수 1이고 방향족·원자가 판단은 없어요. 차수는 SDF가 있으면 거기서 가져와요(PubChem 기록에는 있어서 벤젠·카페인 데모에 이중 결합이 보여요).
- **256/256은 작은 유기 분자 12개**(C, H, N, O)에서 나온 값이에요. 금속, 초원자가 화합물, 수소 결합, 이온, 무질서 구조에 대해서는 말해 주는 게 적어요. 결정은 `only=`를 쓰고 `find_overlaps`로 확인하세요.
- **유한한 덩어리만 다뤄요.** 주기 이미지는 접지 않아요. 셀 경계를 넘는 결합은 두 원자가 모두 목록에 있을 때만 나와요.
- **V2000 mol/SDF만** 읽어요(첫 레코드). V3000은 `ValueError`예요.
- **원자 하나가 오브젝트 하나예요.** 원자 5,000개면 오브젝트 5,000개예요. 빌드 시간은 쟀지만 뷰포트 프레임 속도는 재지 않았어요.
- **`find_overlaps`는 기하 검사지 시각 검사가 아니에요.** 카페인 스틸에서는 이 카메라 각도에서 수소가 탄소 앞에 놓여 보이지만 구가 서로 파고들지는 않아요.
- **CaTiO3 데모는 이상적인 정육면체 셀**(a = 3.9 A)이에요. 실제 광물은 기울어진 사방정계예요.
- **렌더 시간은 한 번씩 잰 값**이고 한 대의 PC에서 예열 렌더 뒤에 쟀어요. 몇 십분의 일 초쯤 흔들릴 수 있어요. Eevee만 확인했고 Cycles, 5.2보다 낮은 블렌더, 리눅스, macOS는 시험하지 않았어요.
- **자체 점검의 렌더 확인은 "그림이 비어 있지 않다"만 봐요.** 화질은 데모 5장을 눈으로 보고 판단했어요.
- **색과 반지름**은 원소 35개만 있어요. 그 밖의 원소는 보라색과 공유 반지름 1.5 A, 반데르발스 1.8 A로 처리돼요.
- **독립적으로 쓴 코드예요.** Molecular Nodes나 다른 애드온의 코드는 들어 있지 않아요. 데이터 출처는 [CREDITS.md](CREDITS.md)를 보세요(PubChem은 퍼블릭 도메인이고, PubChem 데이터는 하나도 포함하지 않았어요).

## 📖 용어 풀이

- **블렌더:** 모델링과 렌더링을 하는 무료 3D 프로그램이에요.
- **원자 / 결합 / 분자:** 원자는 탄소 같은 낱개 입자, 결합은 두 원자를 잇는 연결, 분자는 결합한 원자 묶음이에요(예: 카페인).
- **볼앤스틱 / 공간 채움 / 스틱:** 그리는 방식 세 가지예요. 볼앤스틱은 작은 공과 가는 막대, 공간 채움은 서로 닿는 큰 공, 스틱은 막대만 그려요.
- **이중 / 삼중 결합:** 두 원자 사이의 더 강한 연결로, 여기서는 평행한 막대 두세 개로 그려요.
- **공유 반지름 / 반데르발스 반지름:** 원자 크기를 재는 두 방법이에요. 앞의 것은 두 원자가 결합할 만큼 가까운지 판단할 때, 뒤의 것은 공간 채움 그림에서 원자 "구름" 크기로 써요.
- **허용 오차(tolerance):** 교과서 거리보다 얼마나 더 멀어도 결합으로 칠지예요. 1.15는 15% 더 봐준다는 뜻이에요.
- **Å(옹스트롬, A):** 아주 작은 길이로 1미터의 100억 분의 1이에요. 보통 결합 길이는 1~2 Å예요.
- **PubChem / CID:** 분자를 모아 둔 무료 공개 데이터베이스이고, 분자마다 CID라는 번호가 있어요.
- **SDF / MOL / V2000:** 분자의 원자와 결합을 적는 글자 파일 형식이에요. V2000은 두 버전 중 옛것이에요.
- **ASE / 결정 / 단위 격자 / 페로브스카이트 / 암염 / 그래핀:** ASE는 원자를 다루는 파이썬 도구 모음이에요. 결정은 작은 덩어리(단위 격자)를 사방으로 반복한 거예요. 암염(NaCl)과 페로브스카이트(CaTiO3)는 결정 배열 두 가지이고, 그래핀은 원자 한 겹 두께의 탄소판이에요.
- **다면체 / 볼록 껍질 / 리간드 / 팔면체:** 가운데 원자와 이웃(리간드)을 둘러싼 입체 모양이에요. 팔면체는 TiO6처럼 면이 8개예요.
- **메시 / 지오메트리:** 블렌더가 그리는, 점과 면으로 이어진 3D 표면이에요.
- **Eevee / Cycles / 렌더 / 스틸:** 블렌더의 빠른 렌더러와 사실적인 렌더러예요. 렌더는 3D 장면으로 그림을 만드는 일이고, 스틸은 그림 한 장이에요.
- **UV 구 / BSDF / 클리어코트 / 알파 블렌딩:** 고리로 만든 공, 실제 표면처럼 행동하는 재질 종류, 플라스틱 같은 윤기 코팅층, 투명하게 섞는 방식이에요.
- **`bmesh.ops`:** 코드로 메시를 고치는 블렌더 내장 도구예요. 반복문에서 부르면 여기서는 느렸어요.
- **`sys.path`:** `import`할 때 파이썬이 찾아보는 폴더 목록이에요.
- **정밀도 / 가짜 결합:** 정밀도는 도구가 말한 결합 중 진짜인 비율이고, 가짜 결합은 진짜가 아닌 것이에요.
- **중앙값:** 여러 번 돌린 결과의 가운데 값이에요.
- **pytest / 셀프테스트:** pytest는 파이썬만으로 자동 점검을 돌리고, 셀프테스트는 블렌더 안에서 점검을 돌려요.
- **순수 파이썬 / 격자 탐색 / 전수 비교:** 추가 라이브러리 없는 코드, 가까운 원자끼리만 비교하는 요령, 가능한 모든 짝을 확인하는 느리지만 단순한 방법이에요.
- **방향족성 / 원자가:** 고리 모양의 안정한 결합과 원자가 가질 수 있는 결합 수에 관한 화학 규칙인데, 이 도구는 쓰지 않아요.
- **ms / s:** 밀리초(1초의 1000분의 1)와 초예요.
- **MIT / GPL / LGPL / 퍼블릭 도메인:** 라이선스예요. MIT는 아주 자유롭게 쓰고, GPL·LGPL은 코드 변경을 나누는 규칙이고, 퍼블릭 도메인은 소유자 제한이 없어요.

## ⭐ 도움이 됐다면

별을 눌러 주시면 다른 분들이 찾기 쉬워져요. 결과가 이상하게 나오는 분자가 있다면 SDF를 붙여 이슈를 남겨 주세요. 그게 가장 도움이 돼요.

## 📄 라이선스

MIT예요. [LICENSE](LICENSE)를 보세요. 블렌더는 GPL-3.0-or-later이고 포함하지 않았어요. `ase`는 LGPL이고 선택 사항이에요.
