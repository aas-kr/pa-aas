# -*- coding: utf-8 -*-
"""PA-SM 행동 허용범위(ActionEnvelope) v0.1 검증 도구.

쓰는 법
  python check_action_envelope.py <인스턴스 .aasx 또는 .json> [--template <템플릿 .aasx 또는 .json>]
  python check_action_envelope.py --selftest        규칙마다 일부러 틀린 합성 자료를 넣어 검증 도구가 잡는지 확인
  템플릿을 따로 주지 않으면 한 단계 위의 ActionEnvelope 폴더(01_ActionEnvelope)에 있는 템플릿 파일을 쓴다.

검사 3단계
  M  AAS 메타모델 적합 (aas-core3.0 이 설치돼 있을 때만)
  T  템플릿 적합: 요소 이름, 종류, 값 종류, semanticId, 필수·개수, 허용 값
  R  프로파일 규칙 AE-R1, R2, R3, R5, R6, R10 (R4, R7, R8, R9는 다음 판 후보 요소의 규칙 번호로 비워 둠)
결과 한 줄 = 수준(오류/경고/정보) | 코드 | 위치 | 내용.  오류가 있으면 종료 코드 1.
"""
import copy, io, json, os, re, sys, zipfile

if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
def find_folder(name):
    """맨 위 폴더에서 이름이 <name> 이거나 '_<name>'으로 끝나는 서브모델 폴더(예: 01_ActionEnvelope)를 찾는다."""
    root = os.path.abspath(os.path.join(HERE, '..'))
    for d in sorted(os.listdir(root)):
        if (d == name or d.endswith('_' + name)) and os.path.isdir(os.path.join(root, d)):
            return os.path.join(root, d)
    return os.path.join(root, name)


PACK = find_folder('ActionEnvelope')
SM_SEM = 'https://aas.tta.or.kr/ids/sm/ActionEnvelope/0/1'
DEFAULT_TEMPLATE = os.path.join(PACK, 'PA-SM_ActionEnvelope_템플릿_v0.1.aasx')
DEFAULT_EXAMPLE = os.path.join(PACK, 'PA-SM_ActionEnvelope_예시_RB10_A3_v0.1.aasx')
ERR, WARN, INFO = '오류', '경고', '정보'


def load(path):
    if path.lower().endswith('.aasx'):
        return json.loads(zipfile.ZipFile(path).read('aasx/data.json').decode('utf-8-sig'))
    return json.load(open(path, encoding='utf-8-sig'))


def sid(e):
    k = (e.get('semanticId') or {}).get('keys') or [{}]
    return k[0].get('value')


def card(e):
    for q in e.get('qualifiers', []) or []:
        if q.get('type') == 'SMT/Cardinality':
            return q.get('value')
    return 'ZeroToOne'


def allowed(e):
    for q in e.get('qualifiers', []) or []:
        if q.get('type') == 'SMT/AllowedValue':
            return q.get('value')
    return None


def kids(e):
    v = e.get('submodelElements') if e.get('modelType') == 'Submodel' else e.get('value')
    return [x for x in (v or []) if isinstance(x, dict) and 'modelType' in x]


def child(e, name):
    for x in kids(e):
        if x.get('idShort') == name:
            return x
    return None


def is_provisional(e):
    return any(q.get('type') == 'Provisional' and str(q.get('value')).lower() == 'true' for q in e.get('qualifiers', []) or [])


class Checker:
    def __init__(self, env, template_env):
        self.env, self.out = env, []
        self.tsm = [s for s in template_env['submodels'] if sid(s) == SM_SEM][0]
        self.cds = {c['id']: c for c in env.get('conceptDescriptions', [])}
        self.sms = {s['id']: s for s in env.get('submodels', [])}

    def add(self, level, code, path, msg):
        self.out.append((level, code, path, msg))

    # ------------------------------------------------------------ M 메타모델
    def metamodel(self):
        try:
            import aas_core3.jsonization as j, aas_core3.verification as v
        except ImportError:
            self.add(INFO, 'M', '-', 'aas-core3.0 미설치: 메타모델 검사를 건너뜀')
            return
        try:
            errs = list(v.verify(j.environment_from_jsonable(copy.deepcopy(self.env))))
        except Exception as ex:  # 역직렬화 실패도 메타모델 오류
            self.add(ERR, 'M', '-', f'AAS JSON으로 읽을 수 없음: {ex}')
            return
        for e in errs:
            self.add(ERR, 'M', str(e.path), e.cause)
        if not errs:
            self.add(INFO, 'M', '-', 'AAS 메타모델 위반 0건(aas-core3.0)')

    # ------------------------------------------------------------ T 템플릿 적합
    def conform(self, t, i, path):
        if t['modelType'] != 'Submodel':
            if i['modelType'] != t['modelType']:
                self.add(ERR, 'T-종류', path, f"{t['modelType']}이어야 하는데 {i['modelType']}")
                return
            if sid(i) != sid(t):
                self.add(ERR, 'T-의미', path, f'semanticId가 템플릿과 다름: {sid(i)}')
            if t.get('valueType') and i.get('valueType') != t['valueType']:
                self.add(ERR, 'T-값종류', path, f"valueType {t['valueType']}이어야 하는데 {i.get('valueType')}")
            a = allowed(t)
            if a and i['modelType'] == 'Property' and i.get('value') is not None and not re.fullmatch(a, str(i['value'])):
                self.add(ERR, 'T-허용값', path, f"값 '{i['value']}'은 허용 값({a})이 아님")
        if t['modelType'] == 'SubmodelElementList':
            item_t = kids(t)[0]
            items = kids(i)
            if card(item_t) in ('One', 'OneToMany') and not items:
                self.add(ERR, 'T-개수', path, '목록이 비어 있음(1건 이상 필요)')
            for n, it in enumerate(items):
                self.conform(item_t, it, f'{path}[{n}]')
            return
        if t['modelType'] not in ('Submodel', 'SubmodelElementCollection'):
            return
        tk = {x['idShort']: x for x in kids(t)}
        seen = {}
        for x in kids(i):
            seen.setdefault(x.get('idShort'), []).append(x)
        for name, xs in seen.items():
            if name not in tk:
                self.add(WARN, 'T-미정의', f'{path}/{name}', '템플릿에 없는 요소')
        for name, tx in tk.items():
            xs = seen.get(name, [])
            c = card(tx)
            if c in ('One', 'OneToMany') and not xs:
                self.add(ERR, 'T-필수', f'{path}/{name}', f'필수 요소 없음({c})')
            if c in ('One', 'ZeroToOne') and len(xs) > 1:
                self.add(ERR, 'T-개수', f'{path}/{name}', f'{len(xs)}개 있음({c})')
            for x in xs:
                self.conform(tx, x, f'{path}/{name}')

    # ------------------------------------------------------------ 참조 풀기
    def resolve(self, ref):
        """ModelReference를 파일 안에서 풀어 요소를 돌려준다. 못 풀면 None."""
        keys = (ref or {}).get('keys') or []
        if not keys or (ref or {}).get('type') != 'ModelReference' or keys[0].get('type') != 'Submodel':
            return None
        cur = self.sms.get(keys[0]['value'])
        for k in keys[1:]:
            if cur is None:
                return None
            ks = kids(cur)
            if cur.get('modelType') == 'SubmodelElementList':
                cur = ks[int(k['value'])] if k['value'].isdigit() and int(k['value']) < len(ks) else None
            else:
                cur = child(cur, k['value'])
        return cur

    # ------------------------------------------------------------ R 규칙
    def rules(self, sm, path):
        status = (child(sm, 'EnvelopeStatus') or {}).get('value')
        ids = {}
        provisional = []

        def scan(e, p):
            if is_provisional(e):
                provisional.append(p)
            for n, x in enumerate(kids(e)):
                scan(x, f"{p}/{x.get('idShort') or n}")
        scan(sm, path)

        for lst, kind in (('ActionLimits', 'ActionLimit'), ('OddConditions', 'OddCondition')):
            for n, c in enumerate(kids(child(sm, lst) or {})):
                p = f'{path}/{lst}[{n}]'
                cid = (child(c, 'ConstraintId') or {}).get('value')
                if cid is not None:
                    if cid in ids:
                        self.add(ERR, 'AE-R5', p, f"ConstraintId '{cid}' 중복({ids[cid]})")
                    ids[cid] = p
                rng, vals = child(c, 'PermittedRange'), child(c, 'PermittedValues')
                if (rng is None) == (vals is None):
                    self.add(ERR, 'AE-R1', p, 'PermittedRange와 PermittedValues 중 정확히 하나여야 함')
                lo = hi = None
                if rng is not None:
                    try:
                        lo = float(rng['min']) if rng.get('min') not in (None, '') else None
                        hi = float(rng['max']) if rng.get('max') not in (None, '') else None
                    except ValueError:
                        self.add(ERR, 'AE-R6', p, f"min/max가 수가 아님: {rng.get('min')}, {rng.get('max')}")
                        continue
                    if lo is None and hi is None:
                        self.add(ERR, 'AE-R6', p, 'min과 max가 둘 다 비어 있음')
                    elif lo is not None and hi is not None and lo > hi:
                        self.add(ERR, 'AE-R6', p, f'min {lo} > max {hi}')
                    q = child(c, 'ConstrainedQuantity')
                    qid = ((q or {}).get('value') or {}).get('keys', [{}])[0].get('value')
                    qcd = self.cds.get(qid)
                    if qcd is None:
                        self.add(WARN, 'AE-R2', p, f'제약 대상 양의 개념설명을 파일에서 찾을 수 없어 단위를 확인하지 못함: {qid}')
                    else:
                        content = (qcd.get('embeddedDataSpecifications') or [{}])[0].get('dataSpecificationContent', {})
                        if not content.get('unit') and not content.get('unitId'):
                            self.add(ERR, 'AE-R2', p, f'제약 대상 양의 개념설명에 단위가 없음: {qid}')
                    caps = []
                    for m, r in enumerate(kids(child(c, 'CapabilityRefs') or {})):
                        tgt = self.resolve(r.get('value'))
                        if tgt is None:
                            self.add(INFO, 'AE-R3', f'{p}/CapabilityRefs[{m}]', '사양 한계 참조를 파일 안에서 풀 수 없음(외부 서브모델)')
                            continue
                        try:
                            caps.append(float(tgt.get('value')))
                        except (TypeError, ValueError):
                            self.add(INFO, 'AE-R3', f'{p}/CapabilityRefs[{m}]', f"사양 한계가 수가 아님: {tgt.get('value')}")
                    if len(caps) == 1:      # 사양 한계 1개는 상한으로 본다
                        if hi is None or hi > caps[0]:
                            self.add(ERR, 'AE-R3', p, f'허용 상한 {hi}이 사양 한계 {caps[0]}를 넘음(상한 없음 포함)')
                    elif len(caps) >= 2:    # 2개 이상이면 그 최솟값~최댓값이 사양 구간
                        cl, ch = min(caps), max(caps)
                        if lo is None or lo < cl or hi is None or hi > ch:
                            self.add(ERR, 'AE-R3', p, f'허용 구간 [{lo}, {hi}]이 사양 구간 [{cl}, {ch}]을 벗어남')
        if status == 'Approved':
            if provisional:
                self.add(ERR, 'AE-R10', path, f'Approved인데 Provisional=true인 값이 {len(provisional)}곳: ' + ', '.join(provisional[:3]))
        elif provisional:
            self.add(INFO, 'AE-R10', path, f'Provisional=true인 값 {len(provisional)}곳(승인 전 확정 필요)')

    def run(self, metamodel=True):
        if metamodel:
            self.metamodel()
        found = [s for s in self.env.get('submodels', []) if sid(s) == SM_SEM and s.get('kind', 'Instance') != 'Template']
        if not found:
            self.add(ERR, 'T-없음', '-', f'semanticId가 {SM_SEM}인 인스턴스 서브모델이 없음')
        for s in found:
            p = s.get('idShort', 'ActionEnvelope')
            self.conform(self.tsm, s, p)
            self.rules(s, p)
        return self.out


def report(out):
    for level, code, path, msg in out:
        print(f'{level} | {code} | {path} | {msg}')
    e = sum(1 for o in out if o[0] == ERR)
    w = sum(1 for o in out if o[0] == WARN)
    print(f'--- 오류 {e} · 경고 {w} · 정보 {sum(1 for o in out if o[0] == INFO)}')
    return e


# ---------------------------------------------------------------- 자체 시험: 합성 자료(실제 값 아님, 저장하지 않음)
def selftest(template_env):
    base = load(DEFAULT_EXAMPLE)
    ae = [s for s in base['submodels'] if sid(s) == SM_SEM][0]
    S = SM_SEM

    def ext(v):
        return {'type': 'ExternalReference', 'keys': [{'type': 'GlobalReference', 'value': v}]}

    def strip_prov(e):
        if 'qualifiers' in e:
            e['qualifiers'] = [q for q in e['qualifiers'] if q.get('type') != 'Provisional']
            if not e['qualifiers']:
                del e['qualifiers']
        for x in kids(e):
            strip_prov(x)
    # 승인 상태의 완전한 합성 인스턴스(검증기 시험 전용 값)
    strip_prov(ae)
    child(ae, 'EnvelopeStatus')['value'] = 'Approved'
    def lim(env, n=0, lst='ActionLimits'):
        return kids(child([s for s in env['submodels'] if sid(s) == S][0], lst))[n]

    def sm(env):
        return [s for s in env['submodels'] if sid(s) == S][0]

    def m_r1(e): lim(e)['value'].append({'modelType': 'SubmodelElementList', 'idShort': 'PermittedValues', 'semanticId': ext(f'{S}/PermittedValues'),
                                         'orderRelevant': False, 'typeValueListElement': 'Property', 'valueTypeListElement': 'xs:string',
                                         'semanticIdListElement': ext(f'{S}/PermittedValue'),
                                         'value': [{'modelType': 'Property', 'semanticId': ext(f'{S}/PermittedValue'), 'valueType': 'xs:string', 'value': 'x'}]})
    def m_r2(e): child(lim(e), 'ConstrainedQuantity')['value'] = ext(f'{S}/ConstraintId')
    def m_r3(e): child(lim(e), 'PermittedRange')['max'] = '11'
    def m_r3b(e): child(lim(e, 0, 'OddConditions'), 'PermittedRange')['min'] = '-5'
    def m_r5(e): child(lim(e, 1), 'ConstraintId')['value'] = 'AL-001'
    def m_r6(e): child(lim(e, 0, 'OddConditions'), 'PermittedRange').update(min='40', max='10')
    def m_r10(e): child(lim(e), 'PermittedRange')['qualifiers'] = [{'kind': 'ValueQualifier', 'type': 'Provisional', 'valueType': 'xs:string', 'value': 'true'}]
    def m_t1(e): sm(e)['submodelElements'] = [x for x in sm(e)['submodelElements'] if x['idShort'] != 'EnvelopeVersion']
    def m_t2(e): child(sm(e), 'EnvelopeStatus')['value'] = 'Active'
    def m_t3(e): child(sm(e), 'EnvelopeVersion')['semanticId'] = ext('urn:wrong')
    def m_t4(e): child(lim(e), 'PermittedRange')['valueType'] = 'xs:string'

    cases = [('정상(승인 상태 합성)', None, None), ('AE-R1', m_r1, 'AE-R1'), ('AE-R2', m_r2, 'AE-R2'), ('AE-R3 상한', m_r3, 'AE-R3'),
             ('AE-R3 구간', m_r3b, 'AE-R3'), ('AE-R5', m_r5, 'AE-R5'), ('AE-R6', m_r6, 'AE-R6'),
             ('AE-R10', m_r10, 'AE-R10'),
             ('필수 요소 누락', m_t1, 'T-필수'), ('허용 값 위반', m_t2, 'T-허용값'), ('semanticId 변조', m_t3, 'T-의미'), ('값 종류 변조', m_t4, 'T-값종류')]
    ok = True
    for name, mut, expect in cases:
        env = copy.deepcopy(base)
        if mut:
            mut(env)
        out = Checker(env, template_env).run(metamodel=False)
        bad = [o for o in out if o[0] in (ERR, WARN)]
        codes = sorted({o[1] for o in bad})
        passed = (not bad) if expect is None else (expect in codes)
        ok &= passed
        print(f"{'통과' if passed else '실패'} | {name} | 기대 {expect or '오류·경고 없음'} | 실제 {codes or '없음'}")
    print('--- 자체 시험', '모두 통과' if ok else '실패 있음', f'({len(cases)}건)')
    return 0 if ok else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    tpath = DEFAULT_TEMPLATE
    if '--template' in args:
        tpath = args[args.index('--template') + 1]
        args = [a for n, a in enumerate(args) if a != '--template' and (n == 0 or args[n - 1] != '--template')]
    tenv = load(tpath)
    if '--selftest' in args:
        sys.exit(selftest(tenv))
    if not args:
        print(__doc__)
        sys.exit(2)
    sys.exit(1 if report(Checker(load(args[0]), tenv).run()) else 0)
