# Personalized Climbing Route Planning

고급 알고리즘 개인 프로젝트: 동일한 합성 홀드 그래프에서 BFS, Dijkstra, A* 비교.

## 실행
Python 3.10 이상. 탐색, 실험, 테스트는 표준 라이브러리만 사용한다.

```bash
python -m unittest -v
python planner.py --demo --profile flexible
python planner.py --demo --profile power
python planner.py --size 100 --seed 11 --layout uniform --profile balanced
python benchmark.py
python -m pip install -r requirements.txt
python plot_results.py
```

## 파일
- `planner.py`: 그래프 생성, 개인화 비용 모델, 세 탐색 알고리즘.
- `data/demo.json`: 두 가지 베타를 갖는 합성 예시. 실제 영상 좌표를 측정한 자료가 아니다.
- `benchmark.py`: 4개 규모 × 2개 분포 × 5개 시드 × 3개 프로필 × 3개 탐색 × 20회.
- `results/measurements.csv`: 조건별 중간 실행 시간(µs), 최소/최대, 확장 노드, 모델 비용, 무브 수, 최적 비용 비율.
- `results/demo.csv`, `results/environment.txt`: 데모 결과와 실행 환경.
- `plot_results.py`: 실험 결과를 그래프로 변환한다.
- `test_planner.py`: 최소 비용, 최소 간선 수, 휴리스틱 일관성, 재현성 및 예외 사례 검증.

## 모델
홀드 좌표는 가상 단위이며 실제 cm가 아니다. 그래프는 6×10 영역에 생성하고 시작점과 목표점 사이에 11개 노드의 연결 가능한 기본 사슬을 둔다. 1.9 이하인 양의 거리의 두 노드를 양방향으로 연결한다. 두 분포(균일/군집)에서 동일 규칙을 사용한다. 간선 유형은 거리와 방향에 따른 단순 대리 변수다(동적/하이 스텝/밸런스/일반). 실제 동작 가능성을 판별하는 것은 아니다.

비용 c = d + 2 max(0,d-r) + d·a_m. r은 가상 리치 선호 한계, a_m은 무브 유형별 비음수 계수. 프로필 3개는 모두 실측 인체 모형이 아닌 실험 변수다. 거리 d 이하로 비용이 내려가지 않으므로 A*의 목표 직선거리 휴리스틱이 일관적이다. BFS는 최소 간선 수, Dijkstra와 A*는 같은 비용 함수의 최소값을 목표로 한다. 세 알고리즘 모두 동일 그래프와 비용에 대해 평가되며 BFS는 모델 비용 최적화의 단순 기준선이다.

실행시간은 비용 계산과 그래프 생성 제외, 경로 복원 포함. 조건별 20회 중앙값을 사용하고 그래프 크기별 15개 조건(5 시드 × 3 프로필)의 중앙값 평균을 그린다. 확장 노드는 유효한 큐/힙 추출(목표 포함) 수다. 실행 시간은 환경에 따라 달라진다.

## 제한 및 데이터
모든 실험은 합성 그래프이며 실제 완등 확률, 근력 또는 생체역학을 예측하지 않는다. 영상은 연구 동기를 위한 정성적 자료에 한한다. 원본 영상·개인 신체 정보는 이 공개용 코드에 포함하지 않는다. 고정 면적에서 N이 증가하면 간선 밀도도 증가하므로 시간 차이는 N만의 효과로 해석하면 안 된다.

## 출처 및 AI 이용
- E. F. Moore (1959), The shortest path through a maze.
- E. W. Dijkstra (1959), A note on two problems in connexion with graphs, Numerische Mathematik 1, 269–271. DOI: 10.1007/BF01386390.
- P. E. Hart, N. J. Nilsson, B. Raphael (1968), A Formal Basis for the Heuristic Determination of Minimum Cost Paths, IEEE TSSC 4(2), 100–107. DOI: 10.1109/TSSC.1968.300136.
- 과제 공지: https://lec-algorithm.github.io/lecture/article/project-2026/
- ChatGPT: 사용자와 주제·비교 기준·모델 범위 논의, 영상 대표 사례 선별, Python 구현 및 테스트·실험·그래프 초안 생성. 외부 소스 코드를 복사하지 않았으며 Python 표준 라이브러리와 Matplotlib을 사용했다. 제출 전 학생 본인이 실행 결과와 설명을 검토할 필요가 있다.

## 추가 민감도 실험
`python sensitivity.py`로 리치 선호 한계 6개 × 동적 무브 계수 6개를 독립적으로 변화시킨 36개 조건을 생성한다. 다른 무브 계수는 고정한다.

## 확장: 자세 인식 크럭스 탐색 (posture.py)

실제 사례에서 같은 발 지지 위치를 유지했지만, 골반을 낮추고 오른쪽으로 균형을 옮기는 전략을 통해 이전에는 닿지 않던 목표 홀드에 도달했다는 등반자 회고를 반영한다. 성공(36초)과 실패(33초) 영상은 정성적 사례이며, 공개 저장소에는 영상이나 개인 신체 수치가 들어가지 않는다. 영상에서 힘이나 3D 자세를 측정하지 않았으므로 인과적 검증으로 간주하지 않는다.

`python posture.py` : 고정 자세 / 기하적 자세 탐색 / 역학 부담 추가 모델, 3개 가상 프로필과 3개 알고리즘(27 결과), 팔 길이 7수준 × 최소 무릎 각도 6수준(42 조건)을 실행한다. 결과는 results/posture.csv, results/posture_sensitivity.csv에 저장한다.
`python posture.py --arm 0.65 --thigh 0.43 --shin 0.43 --min-knee 65 --leg-capacity 0.23` : 가상 정규화 프로필을 직접 입력한다. 실제 신체 치수 변환이나 안전 판정 기능이 아니다.
`python plot_posture.py` : 두 그림을 생성한다(선택, matplotlib 필요).

- 자세 상태는 고정 발·앵커 손 접촉과 골반 좌표 (x,y)다. 몸통은 평면에서 직립, 공통 어깨 점과 무게중심 근사를 사용한다. 한 번에 격자 방향으로 0.04 이동하거나 목표 홀드 도달을 선택한다.
- 두 다리의 링크 길이와 무릎 내각은 코사인 법칙 및 원 교차로 계산한다. 앵커 손과 목표 손의 도달 조건은 어깨-홀드 거리 ≤ 가상 팔 길이. 목표 도달은 접촉 가능성의 모델 조건이지 완등 예측이 아니다.
- 수직 발 반력만 가정한 2점 정적 모델에서 R_L+R_R=mg, R_L x_L+R_R x_R=mg x_COM. 반력 비율을 계산하고 무릎에 대한 발 반력의 모멘트 성분을 정규화하여 가상 능력 대비 부담 q를 구한다. 손 반력, 관절 내부력, 마찰, 벽 깊이, 동력학은 미포함. q는 연부조직이나 실제 근육 힘의 측정값이 아니다.
- 자세 전환 비용은 어깨 이동 거리 d+0.02+d*(q_old+q_new)/2, 목표 도달 비용은 어깨-목표 거리+0.02+0.25*q. 기하 모델은 q 항을 제외한다. 계수는 가정이며 모델 간 비용 절대값은 비교하지 않는다. 모든 비용이 어깨 좌표 간 직선거리 이상이므로 동일한 A* 휴리스틱이 일관적이다. 27개 결과는 작은 실험으로, 일반 벤치마크 360개 결과를 대체하지 않는다.
- 민감도 실험에서 팔과 무릎 각도만 독립적으로 바꾼다. 어떤 경우에 기하적으로 해가 존재하지 않는지 확인하는 것이 목적이며 실물 검증은 아니다.

추가 참고: Quaine & Martin (1999), A biomechanical study of equilibrium in sport rock climbing, Gait & Posture 10(3), 233–239, DOI: 10.1016/S0966-6362(99)00024-7. Noé et al. (2001), Influence of steep gradient supporting walls in rock climbing: biomechanical analysis, Gait & Posture 13(2), 86–94, DOI: 10.1016/S0966-6362(00)00098-9. 이 연구는 힘 평형의 동기를 제공하며 본 모형의 수치나 타당성을 검증하지 않는다.
AI를 이용하여 확장 모델과 테스트, 그래프, 보고서 초안을 작성하고 저자의 실제 성공/실패 정정 및 주관적 설명을 반영했다.
