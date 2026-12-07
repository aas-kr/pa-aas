# PA-SM 서브모델 초안

작성: 한국정보통신기술협회(TTA)

전북 피지컬AI 과제에서 만드는 PA 특화 서브모델(PA-SM) 6종의 초안을 모아 두는 저장소다.

- 상태: 협의 전 초안 v0.1. 서브모델 이름, 요소 이름, 식별자, 필수 여부가 바뀔 수 있다.
- 6종의 분할, 통합, 이름은 확정 전이다.
- `.aasx` 파일은 AASX Package Explorer로 연다.

## 서브모델

| 폴더 | 서브모델 | 대응 요구사항 | 요소 | 규칙 |
|---|---|---|---|---|
| `01_ActionEnvelope/` | 행동 허용범위 | PA-REQ-002 물리 행동 허용범위, PA-REQ-003 운용 설계 영역 | 22 | 6 |
| `02_AutonomyProfile/` | 자율성 프로파일 | PA-REQ-001 자율 실행 수준 | 14 | 7 |
| `03_InferenceContext/` | 학습·추론 컨텍스트 | PA-REQ-005 AI → 구동기 연결, PA-REQ-009 추론 유효성의 물리적 전제 | 24 | 6 |
| `04_CollaborationProtocol/` | 협업 프로토콜 | PA-REQ-004 물리 협업 제약 | 24 | 7 |
| `05_TaskInstruction/` | 자연어 작업지시 | PA-REQ-006 인간 의도 접지 | 17 | 4 |
| `06_ContinualLearning/` | 연속 학습 | PA-REQ-007 학습 이력 추적, PA-REQ-008 승급·롤백 이력 | 21 | 6 |

폴더마다 파일이 세 개 있다.

| 파일 | 내용 |
|---|---|
| `PA-SM_<이름>_가이드_v0.1.docx` | 가이드. 서브모델 구조, 작성 방법, 검증 |
| `PA-SM_<이름>_템플릿_v0.1.aasx` | 서브모델 템플릿 |
| `PA-SM_<이름>_예시_RB10_A3_v0.1.aasx` | 예시. 협동로봇 RB10-1300의 AAS에 붙인 것 |

행동 허용범위가 먼저 만든 초안이고, 나머지 5종은 같은 틀(판·상태, 임시값 표시, 값은 복사하지 않고 참조)로 만든 초안이다. 5종은 요구사항 단위의 갭 분석 판정을 바탕으로 요소를 구성하였으며 IDTA 발행 템플릿과의 요소 단위 대조는 하지 않았다.

## 예시 파일의 값

근거 자료가 있는 값만 넣었다. 정해지지 않은 값은 임시값(Provisional = true)으로 표시하거나 『 』 자리표시와 빈 값으로 두었다.

| 서브모델 | 예시에 넣은 값 |
|---|---|
| 행동 허용범위 | 기술 데이터의 제조사 사양 값(하중, 도달 거리, 사용 온도)을 상한으로 옮긴 것. 현장이 정한 값이 아님 |
| 자율성 프로파일 | 과제 1차년도의 경계(모든 실행이 운영자 승인을 거침)를 옮긴 ApprovalRequired |
| 학습·추론 컨텍스트 | 검증된 구현체로 같은 파일의 기술 데이터를 가리킴. 캘리브레이션 상태는 Unknown. 모델과 구동 대상은 비워 둠 |
| 협업 프로토콜 | 근거 자료가 없어 값이 미정인 양식 |
| 자연어 작업지시 | 근거 자료가 없어 값이 미정인 양식 |
| 연속 학습 | 상태 기록으로 이 로봇의 운영 데이터를 가리킴. 모델 전환 이력은 없음 |

## 도구

`tools/`의 파이썬 도구는 저장소의 맨 위 폴더에서 실행한다.

| 파일 | 내용 |
|---|---|
| `tools/check_action_envelope.py` | 행동 허용범위 검증 도구 |
| `tools/read_action_envelope.py` | 행동 허용범위 읽기 예제(제약 목록 출력, 허용 여부 판정) |
| `tools/check_pasm.py` | 나머지 5종 공용 검증 도구 |
| `tools/pasm_rules.json` | `check_pasm.py`가 읽는 프로파일 규칙 |

```
python tools/check_action_envelope.py 01_ActionEnvelope/PA-SM_ActionEnvelope_예시_RB10_A3_v0.1.aasx
python tools/check_pasm.py 02_AutonomyProfile/PA-SM_AutonomyProfile_예시_RB10_A3_v0.1.aasx
python tools/check_pasm.py --selftest
```

- 템플릿과 예시 12개 파일은 AAS 메타모델 검사(aas-core3.0)에서 위반이 없다.
- IDTA 시험 도구(aas_test_engines 1.0.3)에서는 개념설명의 범주(category)와 관련한 제약 검사에서 실패로 표시된다.

## 출처와 라이선스

- 6종은 새로 만든 서브모델이다. 다른 서브모델의 값은 복사하지 않고 참조만 한다.
- 행동 허용범위와 학습·추론 컨텍스트의 예시 파일에는 참조 대상을 보이기 위해 IDTA 02003-2-0 Technical Data 템플릿의 구조를 따른 기술 데이터가 함께 들어 있다. IDTA 템플릿 원본은 <https://github.com/admin-shell-io/submodel-templates> 에 CC BY 4.0(Creative Commons Attribution 4.0 International)으로 공개되어 있다.
- 이 저장소 자체의 라이선스는 아직 정하지 않았다.
