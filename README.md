# PA-AAS Template Pack(템플릿 팩) v0.1 — Draft(초안)

작성자: 한국정보통신기술협회(TTA)

전북 Physical AI project(피지컬AI 과제)에서 제조 설비의 AAS(Asset Administration Shell, 자산관리셸)를 같은 방식으로 쓰기 위해 만드는 **Template pack(템플릿 팩)** 이다.
이미 발표된 Submodel template(서브모델 서식)과 Identifier(식별자)를 먼저 쓰고, 거기에 없는 것만 Data dictionary(데이터 사전)로 채운다.

Version(판) `v0.1` · Generated(생성일) 2026-12-07. 
Status(상태): **Draft(초안) — 합의 전. 구성 · 식별자 · Definition(뜻풀이)이 바뀔 수 있다.**

> **TTA identifier namespace(식별자 네임스페이스) `https://aas.tta.or.kr/` — Confirmed(확정, 2026-12-07).** 판 표기는 초안 기간 동안 모두 `0/1`이다. 내용(이름 · 뜻풀이 · 요소)은 초안이라 합의 과정에서 바뀔 수 있다.

## Contents(들어 있는 것)

| Folder · File(폴더 · 파일) | Content(내용) | Basis(근거) |
|---|---|---|
| [`common-sm/`](common-sm/README.md) | IDTA Submodel template(서브모델 서식) 6종의 원본 JSON. 고치지 않았다 — 출처 · 판 · sha256을 적어 두었다 | IDTA 발표본 (CC BY 4.0) |
| [`dictionary/`](dictionary/README.md) | PA-AAS Data Dictionary(데이터 사전) v0.1 — 사전 283줄 · Concept Description(CD, 개념설명) 305건 · Mapping table(대응표) 544줄 | IDTA-01003-a (Part 3a) · IDTA-01002 (Part 2) |
| [`pa-sm/`](pa-sm/README.md) | PA-specific submodel(PA 특화 서브모델) 6종의 초안 — 서브모델마다 가이드 · 템플릿 · 예시, 그리고 검증 도구 | 신규 제안 (기반이 되는 IDTA 서식 없음) |
| [`manifest.yaml`](manifest.yaml) | 목차 — 무엇이 어느 판으로 들어 있는지, 서식의 식별자와 sha256 | — |
| [`NOTICE.md`](NOTICE.md) | Third-party material(제3자 저작물) 표시와 License(라이선스) | — |

## Common submodels(공통 서브모델) — 7종

| Submodel(서브모델) | Origin(출처) · Version(판) | 팩에 든 것 |
|---|---|---|
| DigitalNameplate | IDTA 02006 · 3.0 | 서식 원본 `common-sm/IDTA-02006_DigitalNameplate_3.0.json` |
| TechnicalData | IDTA 02003 · 2.0 | 서식 원본 `common-sm/IDTA-02003_TechnicalData_2.0.json` |
| AssetLocation | IDTA 02045 · 1.0 | 서식 원본 `common-sm/IDTA-02045_AssetLocation_1.0.json` |
| HierarchicalStructures | IDTA 02011 · 1.1 | 서식 원본 `common-sm/IDTA-02011_HierarchicalStructures_1.1.json` |
| AssetInterfacesDescription | IDTA 02017 · 1.1 | 서식 원본 `common-sm/IDTA-02017_AssetInterfacesDescription_1.1.json` |
| AssetInterfacesMappingConfiguration | IDTA 02027 · 2.0 | 서식 원본 `common-sm/IDTA-02027_AssetInterfacesMappingConfiguration_2.0.json` |
| OperationalData | KOSMO Reference model(참조모델) · 1.0 | 식별자만 (사본 없음) |

서식에 정해진 요소는 서식의 식별자를 그대로 쓴다. 서식에 없는 값(설비별 운영 데이터 · 신호 등)의 뜻 · 단위 · Data type(값 종류)은 `dictionary/`에 있다.

## PA-specific submodels(PA 특화 서브모델) — 6종 (Draft)

Physical AI(피지컬AI)가 자산을 움직일 때 필요한 정보 가운데 IDTA 서식에 없는 것을 새로 정의한 초안이다. 모두 협의 전이며 이름 · 요소 · 식별자가 바뀔 수 있다.

| Submodel(서브모델) | Version(판) | 폴더 |
|---|---|---|
| ActionEnvelope — 행동 허용범위 | v0.1 | [`pa-sm/01_ActionEnvelope/`](pa-sm/README.md) |
| AutonomyProfile — 자율성 프로파일 | v0.1 | [`pa-sm/02_AutonomyProfile/`](pa-sm/README.md) |
| InferenceContext — 학습·추론 컨텍스트 | v0.1 | [`pa-sm/03_InferenceContext/`](pa-sm/README.md) |
| CollaborationProtocol — 협업 프로토콜 | v0.1 | [`pa-sm/04_CollaborationProtocol/`](pa-sm/README.md) |
| TaskInstruction — 자연어 작업지시 | v0.1 | [`pa-sm/05_TaskInstruction/`](pa-sm/README.md) |
| ContinualLearning — 연속 학습 | v0.1 | [`pa-sm/06_ContinualLearning/`](pa-sm/README.md) |

서브모델마다 Guide(가이드, docx) · Template(템플릿, AASX) · Example(예시, AASX)가 있고, 검증 도구는 `pa-sm/tools/`에 있다. 예시에는 근거 자료가 있는 값만 넣었고 정해지지 않은 값은 임시값이나 자리표시다. 자세한 것은 [`pa-sm/README.md`](pa-sm/README.md).

## Where to start(어디부터 볼까)

| 하려는 일 | 볼 파일 |
|---|---|
| 어떤 값이 사전에 있는지 찾는다 | `dictionary/dictionary.csv` (사람이 읽는 표) |
| 개념설명을 AAS 도구에 싣는다 | `dictionary/environment.json` |
| 지금 쓰는 식별자가 사전의 어느 줄인지 찾는다 | `dictionary/mapping.csv` · `dictionary/index.json`의 `aliases` |
| 국제 · 외부 식별자를 그대로 쓰는 항목을 본다 | `dictionary/external_refs.csv` |
| 서브모델 서식의 원본과 판을 확인한다 | `common-sm/README.md` · `manifest.yaml` |
| PA 특화 서브모델의 값을 쓰거나 읽는다 | `pa-sm/README.md` → 서브모델 폴더의 가이드, `pa-sm/tools/` |

## Identifier principles(식별자 원칙)

1. **이미 있는 식별자를 먼저 쓴다.** IDTA 서식 · ECLASS · IEC CDD · W3C 등의 식별자는 그대로 쓴다.
2. TTA 식별자는 맞는 식별자가 없을 때, 정의가 다를 때, 여러 원천을 한 줄로 묶을 때만 낸다.
3. 같은 판에서는 내용을 바꾸지 않는다. 자세한 것은 `dictionary/README.md`.

## Not included yet(아직 넣지 않은 것)

Profile rule(프로파일 규칙) · Checker(검사기) · Example(예시) · Authoring guide(작성 가이드)는 관련 기관과 합의한 뒤 넣는다.
사전의 AASX package(패키지, IDTA-01005 Part 5)는 AASX Package Explorer 점검을 마친 뒤 넣는다.

## License(라이선스)

- `common-sm/`의 IDTA 서식: CC BY 4.0 — 출처 Industrial Digital Twin Association (IDTA). 내용 변경 없이 다시 배포한다.
- 그 밖의 파일(TTA 작성): **To be decided(미정)**. 자세한 것은 `NOTICE.md`.

## Changes(변경 이력)

| Version(판) | 내용 |
|---|---|
| v0.1 | 저장소 이름을 `pa-aas-dictionary`에서 `pa-aas`로 바꾸고, 사전 파일을 저장소 맨 위에서 `dictionary/` 폴더로 옮겼다(파일 주소가 바뀐다). IDTA 서식 6종을 더했다 |
| v0.1 (2026-12-07 추가) | PA 특화 서브모델 6종의 초안을 `pa-sm/`에 더했다. 서식 폴더의 이름을 `templates`에서 `common-sm`으로 바꿨다(파일 주소가 바뀐다) — 저장소가 `dictionary/` · `common-sm/` · `pa-sm/` 세 갈래가 됐다 |
| v0.1 (2026-12-07 식별자) | **사전의 TTA 식별자 끝을 `/1/0`에서 `/0/1`로 바꿨다(식별자가 바뀐다)** — 초안 기간의 판 표기를 사전 · PA 특화 서브모델 · 온톨로지 모두 `0/1`(= v0.1)로 맞췄다. 이름과 뜻은 그대로다. 규칙은 `dictionary/README.md`의 식별자 원칙 5 |
