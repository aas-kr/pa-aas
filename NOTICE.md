# NOTICE — Third-party material(제3자 저작물)과 License(라이선스)

## 1. IDTA Submodel Templates

| | |
|---|---|
| Files(파일) | `common-sm/IDTA-*.json` (6개) |
| Attribution(출처) | Industrial Digital Twin Association (IDTA) |
| Source(원본) | https://github.com/admin-shell-io/submodel-templates 의 `published/` 폴더 |
| License(라이선스) | Creative Commons Attribution 4.0 International (CC BY 4.0) — https://creativecommons.org/licenses/by/4.0/ |
| Changes(변경) | 내용 변경 없음. 파일 이름만 바꿨다. 원본 파일의 경로와 sha256은 `common-sm/README.md` |

## 2. 다른 곳의 식별자와 정의에 기대는 것

아래 자료의 파일 · 서식은 들어 있지 않다. Identifier(식별자) 문자열을 표에 적었을 뿐이다.

- IDTA · ECLASS · IEC CDD(IEC 61360) · W3C WoT의 식별자 — `dictionary/external_refs.csv` · `dictionary/units.csv`
- KOSMO Reference model(참조모델)의 식별자 — `dictionary/`의 `isCaseOf` · `mapping.csv`, `manifest.yaml`의 OperationalData. KOSMO 공개본과 같은 뜻인 줄은 `isCaseOf`로 그 식별자를 가리키고, Definition(뜻풀이)은 이 사전의 문장이다(뜻이 같아 표현이 가까운 줄이 있다)
- 전북대 P존 AAS의 원천 식별자 — `dictionary/mapping.csv` · `dictionary/index.json`의 `aliases`. 사전의 뜻풀이는 P존 AAS에 적힌 정의를 값의 종류 기준으로 일반화해 다시 쓴 것이다(`dictionary.csv`의 `sourceOfDefinition`)

## 3. TTA가 작성한 것

`dictionary/`(2절에 적은 원천을 정리한 것) · `pa-sm/`(PA 특화 서브모델 6종의 가이드 · 템플릿 · 예시와 검증 도구) · `manifest.yaml` · 안내문(README · NOTICE)은 한국정보통신기술협회(TTA)가 작성했다.
`pa-sm/`의 예시 파일에는 참조 대상을 보이기 위해 IDTA 02003 · IDTA 02020 서식의 구조를 따른 서브모델이 함께 들어 있고, 자산의 식별자와 기술 데이터는 전북대 P존 AAS의 것이다. 예시에는 근거 자료가 있는 값만 넣었고, 정해지지 않은 값은 임시값(Provisional)이나 자리표시로 두었다.
**License(라이선스): To be decided(미정)** — 정해지면 이 자리에 적는다. 그때까지는 Draft(초안)를 검토하는 용도로 본다.
