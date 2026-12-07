# common-sm — Common submodels(공통 서브모델)의 서식

설비의 AAS에 공통으로 들어가는 서브모델의 서식이다. 새로 만들지 않고 이미 발표된 서식을 그대로 쓴다. PA 특화 서브모델은 `../pa-sm/`에 따로 있다.

IDTA(Industrial Digital Twin Association)가 발표한 Submodel template(서브모델 서식) 6종의 **원본 그대로**다. 내용을 고치지 않았고 File name(파일 이름)만 짧게 바꿨다. 아래 sha256으로 원본과 같은지 확인할 수 있다.

| No.(번호) | Submodel(서브모델) | Version(판) | File(파일) | Source file(원본 파일) | sha256 |
|---|---|---|---|---|---|
| IDTA 02006 | DigitalNameplate | 3.0 | `IDTA-02006_DigitalNameplate_3.0.json` | `published/Digital nameplate/3/0/1/IDTA 02006-3-0-1_Template_Digital Nameplate.json` | `c2358c18c1d908f943aba76575aec19bb010454d78389ca6bd43f0e5dbae025c` |
| IDTA 02003 | TechnicalData | 2.0 | `IDTA-02003_TechnicalData_2.0.json` | `published/Technical_Data/2/0/1/IDTA 02003_2-0-1_Template_TechnicalData.json` | `97aac6192b2657e4a03a2204ecd167494252129b03e58838453e3f1d0abefb6a` |
| IDTA 02045 | AssetLocation | 1.0 | `IDTA-02045_AssetLocation_1.0.json` | `published/Data Model for Asset Location/1/0/1/IDTA 02045-1-0-1_Template_DataModelForAssetLocation.json` | `824a0f5193d03717f2998b04003fcb3a15251dcc9e38eef3da4c6bcf3bde321f` |
| IDTA 02011 | HierarchicalStructures | 1.1 | `IDTA-02011_HierarchicalStructures_1.1.json` | `published/Hierarchical Structures enabling Bills of Material/1/1/1/IDTA 02011-1-1-1_Template_HSEBoM.json` | `a0f7e772983c430ba8bf9d7b062015d7ff4f90e5551fec1e5a2617d8993de1de` |
| IDTA 02017 | AssetInterfacesDescription | 1.1 | `IDTA-02017_AssetInterfacesDescription_1.1.json` | `published/Asset Interfaces Description/1/1/IDTA 02017-1-1_Template_Asset Interfaces Description.json` | `62ff4811904551d4f0b7611c9c0068371f11ec5955e0110bef94f24dce2df4c5` |
| IDTA 02027 | AssetInterfacesMappingConfiguration | 2.0 | `IDTA-02027_AssetInterfacesMappingConfiguration_2.0.json` | `published/Asset Interfaces Mapping Configuration/2/0/1/IDTA 02027_Template_AIMC.json` | `2d6699e52f002ed98eee26a9313e43d57bddff62d30263e944d636912a711c8b` |
| KOSMO | OperationalData | 1.0 | (사본 없음) | — | — |

- **Source(출처)**: IDTA 공식 저장소 `admin-shell-io/submodel-templates`의 `published/` 폴더 — https://github.com/admin-shell-io/submodel-templates
- **License(라이선스)**: CC BY 4.0 (Creative Commons Attribution 4.0 International). 다시 배포할 때 출처(Industrial Digital Twin Association)를 밝힌다 — `../NOTICE.md`
- **Semantic identifier(서브모델 식별자)** 와 판은 `../manifest.yaml`에 있다
- **OperationalData(운영 데이터)**: IDTA에 해당 서식이 없어 KOSMO Reference model(참조모델)의 식별자를 쓴다. 재사용 조건을 확인하지 못해 **사본을 넣지 않았다** — 식별자만 `../manifest.yaml`에 적었다
- AID(Asset Interfaces Description)는 서식 파일이 서브모델 1/1, 안쪽 요소 1/0으로 섞여 있다(원본 그대로). 원본 저장소에는 1/1 폴더 말고 1/1/1 · 1/1/2 폴더도 있으며, 이 팩의 파일은 1/1 폴더의 것이다
- 국내에서 더 요구하는 것은 서식을 고치지 않고 Profile rule(프로파일 규칙)로 얹는다 — 규칙은 이 판에 들어 있지 않다
- 지금 들어 있는 것은 전북대 P존의 설비 AAS가 쓰는 서브모델 7종이다. 과제가 정한 공통 서브모델 8종(자산식별 · 공정능력 · 운영 데이터 · 수명주기 · 품질 · 예지보전 · 에너지 · 안전규제)을 모두 덮지는 않는다 — 수명주기 · 예지보전 등은 이 판에 없다
