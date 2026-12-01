# PA-AAS 공통 데이터 사전 v0.1 (초안)

작성: 한국정보통신기술협회(TTA)

전북 피지컬AI 과제의 PA-AAS 서브모델 팩에서 쓰는 공통 데이터 사전이다. 사전의 한 줄은 값의 종류 하나이고, 그 한 줄이 AAS(Asset Administration Shell, 자산관리셸)의 Concept Description(CD, 개념설명) 하나에 해당한다.

어느 공정, 어느 위치, 어느 채널의 값인지는 사전에 적지 않는다. 그 정보는 AAS 안에서의 자리(상위 SubmodelElementCollection과 SubmodelElement의 이름)와 AIMC(Asset Interfaces Mapping Configuration, 매핑 구성), 채널 프로파일이 맡는다.

- 생성일: 2026-11-23
- 상태: 초안. 아직 합의 전이라 식별자와 뜻풀이가 바뀔 수 있다.
- 원천: 전북대 P존 AASX 2026-09-29 전체본 86개. 여기에 쓰인 원천 식별자 535종(전북대 자체, KOSMO 주소)을 값의 종류 기준으로 283줄로 정리했다.

> **주의:** TTA 식별자 네임스페이스 `https://aas.tta.or.kr/`는 가안이다. 확정되면 식별자가 바뀔 수 있으니 시스템에 고정해서 넣지 말 것.

이 문서에서 값은 Property, 묶음은 SubmodelElementCollection(SMC), 요소는 SubmodelElement, 한정자는 Qualifier를 가리킨다.

## 들어 있는 파일

| 파일 | 내용 | 대응하는 규격 |
|---|---|---|
| `dictionary.csv` | 데이터 사전 표(283줄) | IDTA-01003-a (Part 3a). 한 줄이 IEC 61360 데이터 사양을 쓰는 Concept Description 하나다 |
| `values.csv` | 값 목록(29줄, 항목 11개). 코드형 항목의 값과 뜻을 적었고 값마다 식별자가 있다 | Part 3a §6.2의 `valueList` (값과 `valueId`의 짝) |
| `units.csv` | 단위 표(15종). 단위 기호마다 ECLASS, IEC 62720, QUDT, UCUM을 적었다 | Part 3a §6.2의 `unit`, `unitId`. 제약 AASc-3a-009에 따라 측정형이면 단위가 있어야 한다 |
| `mapping.csv` | 대응표(544줄). 원천 식별자(전북대, KOSMO 535종)가 사전의 어느 식별자로 갔는지 적었다 | 규격 파일은 아니다. IDTA-01001 (Part 1)의 `isCaseOf`(같은 뜻의 다른 정의를 가리키는 칸)에 해당하는 정보를 표로 편 것이다 |
| `external_refs.csv` | 외부 참조(89종). 새로 만들지 않고 그대로 쓰는 국제·외부 식별자 | IDTA-01001 (Part 1)의 `semanticId` 외부 참조. IDTA 서브모델 서식(Submodel template), ECLASS, IEC CDD(IEC 61360), W3C WoT |
| `concept-descriptions.json` | Concept Description 전체(305건) | IDTA-01002 (Part 2) §7.4 CD 저장소(CD Repository). GetAllConceptDescriptions, `GET /concept-descriptions`의 응답 모양 |
| `concept-descriptions/<base64url>.json` | Concept Description 한 건. 파일 이름은 식별자의 base64url이다 | Part 2 §7.4. GetConceptDescriptionById, `GET /concept-descriptions/{cdIdentifier}`의 응답 모양 |
| `environment.json` | Concept Description 전체를 담은 AAS Environment | IDTA-01001 (Part 1)의 Environment, JSON 직렬화. CD 저장소 서버나 AASX Package Explorer에 그대로 실을 수 있다 |
| `index.json` | 색인. 식별자별로 이름, 단위, 값, 상태, 파일을 적었다. `aliases`에는 별칭(원천 식별자 → 사전 식별자) **535개**가 들어 있다 | 규격 파일은 아니다. Part 2 §7.4의 조건 조회(…ByIdShort, …ByIsCaseOf)를 정적 파일로 대신한 것이다 |

Concept Description의 내용은 IDTA-01003-a(Part 3a, IEC 61360 데이터 사양)를 따랐고, aas-core3.0으로 검증한 결과 위반은 0건이었다.

이 폴더에 있는 것은 모두 정적 파일이다. 다만 Part 2 조회 API의 경로와 응답 모양을 그대로 따랐기 때문에, CD 저장소 서버를 세우면 `environment.json`을 올려 같은 경로로 제공할 수 있다.

`index.json`의 `aliases`에는 원천 식별자 535개가 각각 사전의 어느 식별자로 갔는지가 들어 있다. 같은 원천이 묶음과 값으로 따로 쓰인 경우가 있어서 대응은 모두 544건이다.

## 수량

원천 식별자를 값의 종류별로 묶어 사전을 만들고, 사전의 줄을 Concept Description 파일로 냈다. 흐름은 **원천 535 → 사전 283 → Concept Description 305**다.

| 단계 | 수 | 관계 |
|---|---:|---|
| 원천 식별자 | 535종 | 전북대 자체 483 + KOSMO 주소 52 (KOSMO 공개본에 있는 것 22, 없는 것 30). 붙은 곳으로 나누면 요소 531 + 한정자 4 |
| 대응표 | 544줄 | 원천 535 + 묶음과 값으로 두 번 쓰인 원천 9 |
| 사전 식별자 (데이터 사전 표의 줄) | 283 | 원천에서 온 280 + 원천 없이 TTA가 더한 3 |
| Concept Description | 305건 | 사전 283 − 정의 대기 7 + 값 목록의 값 29 |
| 색인 | 항목 283, 별칭 535 | 항목은 사전의 줄(그중 파일이 있는 것 276), 별칭은 원천 식별자 |

- 원천에서 온 사전 280줄 가운데 216줄은 원천 1종이 그대로 온 것이고, 64줄은 원천 여러 종을 묶은 것이다. 가장 많이 묶인 줄에는 원천 30종이 들어 있다.
- 사전 283줄을 구분으로 나누면 값 228, 묶음 51, 한정자 4다. 상태로 나누면 초안 276, 정의 대기 7이다.
- 분류별로는 구조 묶음 51, 구성·사양 49, 이산 I/O 신호 37, 장치 기능 신호 34, 측정값 31, 생산·작업 정보 21, 물류·적재 21, 설비 상태·이벤트 14, 제어 지령 9, 연결·식별 9, 한정자 4, 시계열 레코드 3이다.
- Concept Description 파일은 305건이다(항목 276 + 값 29).
- 그 밖에 대응표 544줄(원천 식별자 535종), 값 목록 29줄, 단위 15종, 외부 식별자 89종(요소 81 + 서브모델 자체 8)이 있다.

## 식별자 원칙

1. **IDTA 서식, ECLASS, IEC CDD, W3C 등 국제 식별자는 그대로 쓴다.** 이 사전에는 다시 싣지 않는다(`external_refs.csv` 참고).
2. **전북대 자체 식별자와 KOSMO 주소의 식별자는 모두 TTA 사전 항목으로 정리한다.** 형식은 `https://aas.tta.or.kr/ids/cd/<이름>/<판>/<개정>`이다. 판은 version, 개정은 revision이다.
   - 여러 원천이 같은 값의 종류이면 한 줄로 묶는다. 어느 원천이 어느 줄로 갔는지는 `mapping.csv`에 있다.
   - KOSMO 공개본에 같은 뜻의 식별자가 있으면 Concept Description의 `isCaseOf`에 적는다. KOSMO 식별자를 재사용할지는 과제 총괄이 결정할 사항이고, 결정에 따라 바뀔 수 있다.
3. **같은 판에서는 내용을 바꾸지 않는다.** 뜻, 단위, 값 종류(data type)가 바뀌면 판을 올려 새 식별자로 낸다. 오타 수정이나 번역 보강은 개정만 올린다. 폐기(deprecated)한 항목도 지우지 않는다.
4. 값 목록의 값은 `<항목 식별자>/value/<값>`으로 식별한다.

## dictionary.csv의 열

| 열 | 뜻 | Concept Description의 칸 |
|---|---|---|
| semanticId | 식별자 | `id` |
| idShort · name_en · name_ko | 이름 | `idShort` · `preferredName` |
| definition_en · definition_ko | 뜻풀이 | `definition` |
| kind | 구분: 값 / 묶음 / 한정자 | `category` (PROPERTY / COLLECTION / QUALIFIER_TYPE) |
| group | 분류. 11가지와 시계열 레코드 | 표에만 있다 |
| dataType | 값 종류 (IEC 61360) | `dataType` |
| unit | 단위 기호 | `unit` |
| unitId · unit_ucum · unit_qudt | 단위의 ECLASS 식별자, UCUM, QUDT (`units.csv`에서 붙인 것) | `unitId` (ECLASS) |
| valueList | 허용 값. 식별자는 `values.csv`에 있다 | `valueList` |
| sourceOfDefinition | 정의의 출처 | `sourceOfDefinition` |
| isCaseOf | 같은 뜻의 외부 식별자 (KOSMO 공개본) | `isCaseOf` |
| version | 판.개정 | `administration` |
| status | 초안 / 정의 대기 / 확정 / 폐기 | 표에만 있다 |

`정의 대기`는 뜻, 값 종류, 단위 가운데 정하지 못한 것이 있어서 Concept Description 파일로 내지 않은 항목이다.

단위의 ECLASS 식별자는 근거를 확인한 것만 채웠다(`units.csv`의 `basis` 열).
