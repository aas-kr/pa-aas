# -*- coding: utf-8 -*-
"""PA-SM 초안 v0.1 공용 검증 도구 (자율성 프로파일, 학습·추론 컨텍스트, 협업 프로토콜, 자연어 작업지시, 연속 학습).

쓰는 법
  python check_pasm.py <인스턴스 .aasx 또는 .json> [--template <템플릿 .aasx 또는 .json>]
  python check_pasm.py --selftest        규칙마다 일부러 틀린 합성 자료를 넣어 검증 도구가 잡는지 확인
  어느 서브모델인지는 semanticId로 알아낸다. 템플릿을 따로 주지 않으면 한 단계 위의 서브모델 폴더(<이름> 또는 NN_<이름>)에 있는 템플릿 파일을 쓴다.
  규칙은 옆의 pasm_rules.json에서 읽는다.

검사 3단계
  M  AAS 메타모델 적합 (aas-core3.0 이 설치돼 있을 때만)
  T  템플릿 적합: 요소 이름, 종류, 값 종류, semanticId, 필수·개수, 허용 값
  R  프로파일 규칙 (pasm_rules.json)
결과 한 줄 = 수준(오류/경고/정보) | 코드 | 위치 | 내용.  오류가 있으면 종료 코드 1.
정해지지 않은 값: 글자 값의 『 』 자리표시와 비워 둔 값은 Approved가 아니면 정보로만 알린다.
"""
import copy, io, json, os, re, sys, zipfile

if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
RULES = json.load(open(os.path.join(HERE, 'pasm_rules.json'), encoding='utf-8'))
BY_SEM = {v['semanticId']: k for k, v in RULES.items()}
ERR, WARN, INFO = '오류', '경고', '정보'
LEVEL = {'error': ERR, 'warning': WARN}


def load(path):
    if path.lower().endswith('.aasx'):
        return json.loads(zipfile.ZipFile(path).read('aasx/data.json').decode('utf-8-sig'))
    return json.load(open(path, encoding='utf-8-sig'))


def find_folder(name):
    """맨 위 폴더에서 이름이 <name> 이거나 '_<name>'으로 끝나는 서브모델 폴더(예: 01_ActionEnvelope)를 찾는다."""
    root = os.path.abspath(os.path.join(HERE, '..'))
    for d in sorted(os.listdir(root)):
        if (d == name or d.endswith('_' + name)) and os.path.isdir(os.path.join(root, d)):
            return os.path.join(root, d)
    return os.path.join(root, name)


def default_template(name):
    return os.path.join(find_folder(name), 'PA-SM_%s_템플릿_v0.1.aasx' % name)


def sid(e):
    k = (e.get('semanticId') or {}).get('keys') or [{}]
    return k[0].get('value')


def qual(e, type_):
    for q in e.get('qualifiers', []) or []:
        if q.get('type') == type_:
            return q.get('value')
    return None


def kids(e):
    v = e.get('submodelElements') if e.get('modelType') == 'Submodel' else e.get('value')
    return [x for x in (v or []) if isinstance(x, dict) and 'modelType' in x]


def child(e, name):
    for x in kids(e or {}):
        if x.get('idShort') == name:
            return x
    return None


def placeholder(v):
    return isinstance(v, str) and '『' in v


def has_content(e):
    """요소에 내용이 있는가. 자리표시도 '있음'으로 본다."""
    if e is None:
        return False
    t = e.get('modelType')
    if t == 'Property':
        return e.get('value') not in (None, '')
    if t == 'MultiLanguageProperty':
        return bool(e.get('value'))
    if t == 'ReferenceElement':
        return bool((e.get('value') or {}).get('keys'))
    if t == 'SubmodelElementList':
        return bool(kids(e))
    return True


def known(e):
    """정해진 값(자리표시가 아닌 Property 값). 없으면 None."""
    if e is None or e.get('modelType') != 'Property':
        return None
    v = e.get('value')
    return None if v in (None, '') or placeholder(v) else v


def is_prov(e):
    return any(q.get('type') == 'Provisional' and str(q.get('value')).lower() == 'true' for q in e.get('qualifiers', []) or [])


class Checker:
    def __init__(self, env, name, template_env):
        self.env, self.name, self.out = env, name, []
        self.spec = RULES[name]
        self.sem = self.spec['semanticId']
        self.tsm = [s for s in template_env['submodels'] if sid(s) == self.sem][0]
        self.cds = {c['id']: c for c in env.get('conceptDescriptions', [])}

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
        except Exception as ex:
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
            a = qual(t, 'SMT/AllowedValue')
            v = i.get('value')
            if a and i['modelType'] == 'Property' and v not in (None, '') and not placeholder(v) and not re.fullmatch(a, str(v)):
                self.add(ERR, 'T-허용값', path, f"값 '{v}'은 허용 값({a})이 아님")
        if t['modelType'] == 'SubmodelElementList':
            item_t = kids(t)[0]
            items = kids(i)
            if (qual(item_t, 'SMT/Cardinality') or 'One') in ('One', 'OneToMany') and not items:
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
        for name in seen:
            if name not in tk:
                self.add(WARN, 'T-미정의', f'{path}/{name}', '템플릿에 없는 요소')
        for name, tx in tk.items():
            xs = seen.get(name, [])
            c = qual(tx, 'SMT/Cardinality') or 'ZeroToOne'
            if c in ('One', 'OneToMany') and not xs:
                self.add(ERR, 'T-필수', f'{path}/{name}', f'필수 요소 없음({c})')
            if c in ('One', 'ZeroToOne') and len(xs) > 1:
                self.add(ERR, 'T-개수', f'{path}/{name}', f'{len(xs)}개 있음({c})')
            for x in xs:
                self.conform(tx, x, f'{path}/{name}')

    # ------------------------------------------------------------ R 규칙
    def containers(self, sm, root, path):
        cur = [(root, sm)]
        for seg in path.split('/'):
            nxt = []
            for p, e in cur:
                if seg == '*':
                    nxt += [(f'{p}[{n}]', x) for n, x in enumerate(kids(e))]
                else:
                    c = child(e, seg)
                    if c is not None:
                        nxt.append((f'{p}/{seg}', c))
            cur = nxt
        return cur

    @staticmethod
    def items(p, c):
        if c.get('modelType') == 'SubmodelElementList':
            return [(f'{p}[{n}]', x) for n, x in enumerate(kids(c))]
        return [(p, c)]

    def rules(self, sm, root):
        for r in self.spec['rules']:
            lv, code, kind = LEVEL[r['level']], r['code'], r['kind']
            if kind == 'approved_complete':
                self.approved(sm, root, r)
                continue
            for cp, c in self.containers(sm, root, r['path']):
                seen = {}
                for p, it in self.items(cp, c):
                    if kind == 'unique':
                        f = r.get('field')
                        v = known(child(it, f)) if f else known(it)
                        if v is None:
                            continue
                        if v in seen:
                            self.add(lv, code, p, f"{f or '값'} '{v}' 중복({seen[v]})")
                        seen[v] = p
                    elif kind == 'require_any':
                        if not any(has_content(child(it, f)) for f in r['fields']):
                            self.add(lv, code, p, ', '.join(r['fields']) + ' 중 하나도 없음')
                    elif kind == 'require_if':
                        v = known(child(it, r['field']))
                        if v is not None and str(v) in r['values']:
                            for need in r['require']:
                                if not has_content(child(it, need)):
                                    self.add(lv, code, p, f"{r['field']}가 {v}인데 {need}이(가) 없음")
                    elif kind == 'order_le':
                        a, b = known(child(it, r['a'])), known(child(it, r['b']))
                        if a in r['order'] and b in r['order'] and r['order'].index(b) > r['order'].index(a):
                            self.add(lv, code, p, f"{r['b']} {b}가 {r['a']} {a}보다 높음")
                    elif kind == 'within':
                        v, rng = known(child(it, r['value'])), child(it, r['range'])
                        if v is None or rng is None:
                            continue
                        try:
                            x = float(v)
                            lo = float(rng['min']) if rng.get('min') not in (None, '') else None
                            hi = float(rng['max']) if rng.get('max') not in (None, '') else None
                        except ValueError:
                            self.add(lv, code, p, f"수가 아님: {v}, {rng.get('min')}, {rng.get('max')}")
                            continue
                        if (lo is not None and x < lo) or (hi is not None and x > hi):
                            self.add(lv, code, p, f"{r['value']} {x}이 {r['range']} [{lo}, {hi}]을 벗어남")
                    elif kind == 'cd_unit':
                        ref = child(it, r['ref'])
                        if not has_content(ref):
                            continue
                        qid = ref['value']['keys'][0].get('value')
                        cd = self.cds.get(qid)
                        if cd is None:
                            self.add(WARN, code, p, f'개념설명을 파일에서 찾을 수 없어 단위를 확인하지 못함: {qid}')
                            continue
                        content = (cd.get('embeddedDataSpecifications') or [{}])[0].get('dataSpecificationContent', {})
                        if not content.get('unit') and not content.get('unitId'):
                            self.add(lv, code, p, f'개념설명에 단위가 없음: {qid}')

    def approved(self, sm, root, r):
        prov, hold, empty = [], [], []

        def scan(e, p):
            if is_prov(e):
                prov.append(p)
            t = e.get('modelType')
            if t == 'Property' and placeholder(e.get('value')):
                hold.append(p)
            if t == 'MultiLanguageProperty' and any(placeholder(x.get('text')) for x in e.get('value') or []):
                hold.append(p)
            if t in ('Property', 'ReferenceElement') and not has_content(e):
                empty.append(p)
            for n, x in enumerate(kids(e)):
                scan(x, f"{p}/{x.get('idShort') or n}")
        scan(sm, root)
        status = known(child(sm, r['status']))
        msg = f'임시값 {len(prov)}곳, 자리표시 {len(hold)}곳, 빈 값 {len(empty)}곳'
        if status == 'Approved':
            if prov or hold or empty:
                self.add(LEVEL[r['level']], r['code'], root, 'Approved인데 ' + msg + ': ' + ', '.join((prov + hold + empty)[:3]))
        elif prov or hold or empty:
            self.add(INFO, r['code'], root, msg + '(승인 전 확정 필요)')

    def run(self, metamodel=True):
        if metamodel:
            self.metamodel()
        found = [s for s in self.env.get('submodels', []) if sid(s) == self.sem and s.get('kind', 'Instance') != 'Template']
        if not found:
            self.add(ERR, 'T-없음', '-', f'semanticId가 {self.sem}인 인스턴스 서브모델이 없음')
        for s in found:
            p = s.get('idShort', self.name)
            self.conform(self.tsm, s, p)
            self.rules(s, p)
        return self.out


def report(out):
    for level, code, path, msg in out:
        print(f'{level} | {code} | {path} | {msg}')
    e = sum(1 for o in out if o[0] == ERR)
    print(f'--- 오류 {e} · 경고 {sum(1 for o in out if o[0] == WARN)} · 정보 {sum(1 for o in out if o[0] == INFO)}')
    return e


# ---------------------------------------------------------------- 자체 시험: 템플릿에서 합성 자료를 만든다(실제 값 아님, 저장하지 않음)
Q_OK, Q_NOUNIT = 'urn:selftest:quantity-with-unit', 'urn:selftest:quantity-without-unit'


def ext(v):
    return {'type': 'ExternalReference', 'keys': [{'type': 'GlobalReference', 'value': v}]}


def synth(t, counter, in_list=False):
    e = {'modelType': t['modelType'], 'semanticId': copy.deepcopy(t['semanticId'])}
    if not in_list:
        e['idShort'] = t['idShort']
    mt = t['modelType']
    if mt == 'Property':
        e['valueType'] = t['valueType']
        a = qual(t, 'SMT/AllowedValue')
        if a:
            e['value'] = 'Approved' if 'Approved' in a.split('|') else a.split('|')[0]
        elif t['valueType'] == 'xs:string':
            counter[0] += 1
            e['value'] = f'x{counter[0]}'
        else:
            e['value'] = {'xs:boolean': 'true', 'xs:duration': 'PT10S', 'xs:dateTime': '2026-01-01T00:00:00Z', 'xs:double': '5'}[t['valueType']]
    elif mt == 'MultiLanguageProperty':
        e['value'] = [{'language': 'ko', 'text': 'x'}]
    elif mt == 'ReferenceElement':
        e['value'] = ext(Q_OK)
    elif mt == 'Range':
        e['valueType'] = t['valueType']; e['min'] = '0'; e['max'] = '10'
    elif mt == 'SubmodelElementCollection':
        e['value'] = [synth(c, counter) for c in kids(t)]
    elif mt == 'SubmodelElementList':
        for k in ('orderRelevant', 'typeValueListElement', 'semanticIdListElement', 'valueTypeListElement'):
            if k in t:
                e[k] = copy.deepcopy(t[k])
        e['value'] = [synth(kids(t)[0], counter, True), synth(kids(t)[0], counter, True)]
    return e


def synth_env(name, tsm):
    def cd(cid, unit):
        c = {'preferredName': [{'language': 'en', 'text': 'Selftest quantity'}], 'dataType': 'REAL_MEASURE' if unit else 'REAL_COUNT',
             'definition': [{'language': 'en', 'text': 'Synthetic quantity used only by the self-test.'}], 'modelType': 'DataSpecificationIec61360'}
        if unit:
            c['unit'] = 'mm'
        return {'category': 'PROPERTY', 'idShort': 'SelftestQuantity' + ('' if unit else 'NoUnit'), 'id': cid, 'modelType': 'ConceptDescription',
                'embeddedDataSpecifications': [{'dataSpecification': ext('https://admin-shell.io/DataSpecificationTemplates/DataSpecificationIEC61360/3/0'), 'dataSpecificationContent': c}]}
    counter = [0]
    sm = {'idShort': name, 'id': 'urn:selftest:sm:' + name, 'kind': 'Instance', 'semanticId': copy.deepcopy(tsm['semanticId']),
          'submodelElements': [synth(c, counter) for c in kids(tsm)], 'modelType': 'Submodel'}
    return {'submodels': [sm], 'conceptDescriptions': [cd(Q_OK, True), cd(Q_NOUNIT, False)]}


def selftest():
    ok_all, n = True, 0
    for name in RULES:
        tenv = load(default_template(name))
        tsm = [s for s in tenv['submodels'] if sid(s) == RULES[name]['semanticId']][0]
        base = synth_env(name, tsm)

        def first_item(env, path):
            c = Checker(env, name, tenv)
            sm = env['submodels'][0]
            cp, cont = c.containers(sm, name, path)[0]
            return cont, [x for _, x in c.items(cp, cont)]

        cases = [('정상(합성)', None, None)]
        for r in RULES[name]['rules']:
            k = r['kind']

            def mut(env, r=r, k=k):
                sm = env['submodels'][0]
                if k == 'approved_complete':
                    leaf = [x for x in kids(sm) if x['modelType'] == 'Property' and x['idShort'] != r['status']]
                    target = leaf[0] if leaf else kids(kids(kids(sm)[0])[0])[0]
                    target['qualifiers'] = [{'kind': 'ValueQualifier', 'type': 'Provisional', 'valueType': 'xs:string', 'value': 'true'}]
                    return
                cont, its = first_item(env, r['path'])
                if k == 'unique':
                    f = r.get('field')
                    if f:
                        child(its[1], f)['value'] = child(its[0], f)['value']
                    else:
                        its[1]['value'] = its[0]['value']
                elif k == 'require_any':
                    its[0]['value'] = [x for x in its[0]['value'] if x.get('idShort') not in r['fields']]
                elif k == 'require_if':
                    child(its[0], r['field'])['value'] = r['values'][0]
                    its[0]['value'] = [x for x in its[0]['value'] if x.get('idShort') != r['require'][0]]
                elif k == 'order_le':
                    child(its[0], r['a'])['value'] = r['order'][0]
                    child(its[0], r['b'])['value'] = r['order'][-1]
                elif k == 'within':
                    child(its[0], r['value'])['value'] = '11'
                elif k == 'cd_unit':
                    child(its[0], r['ref'])['value'] = ext(Q_NOUNIT)
            cases.append((r['code'], mut, r['code']))

        def m_req(env):
            def walk(e, t):          # 필수 요소를 처음 만나는 곳에서 하나 지운다(최상위에 없으면 목록의 항목 안에서)
                key = 'submodelElements' if e['modelType'] == 'Submodel' else 'value'
                if t['modelType'] != 'SubmodelElementList':
                    need = [x['idShort'] for x in kids(t) if qual(x, 'SMT/Cardinality') in ('One', 'OneToMany')]
                    if need:
                        e[key] = [x for x in e[key] if x.get('idShort') != need[0]]
                        return True
                for x in kids(e):
                    tx = kids(t)[0] if t['modelType'] == 'SubmodelElementList' else child(t, x.get('idShort'))
                    if x['modelType'] in ('SubmodelElementCollection', 'SubmodelElementList') and walk(x, tx):
                        return True
                return False
            walk(env['submodels'][0], tsm)

        def m_enum(env):
            def walk(e, t):
                for x in kids(e):
                    tx = kids(t)[0] if t['modelType'] == 'SubmodelElementList' else child(t, x.get('idShort'))
                    if x['modelType'] == 'Property' and qual(tx, 'SMT/AllowedValue'):
                        x['value'] = 'Zzz'
                        return True
                    if walk(x, tx):
                        return True
                return False
            walk(env['submodels'][0], tsm)

        def m_sem(env):
            kids(env['submodels'][0])[0]['semanticId'] = ext('urn:wrong')
        cases += [('필수 요소 누락', m_req, 'T-필수'), ('허용 값 위반', m_enum, 'T-허용값'), ('semanticId 변조', m_sem, 'T-의미')]
        for label, mut, expect in cases:
            env = copy.deepcopy(base)
            if mut:
                mut(env)
            out = Checker(env, name, tenv).run(metamodel=(mut is None))
            bad = [o for o in out if o[0] in (ERR, WARN)]
            codes = sorted({o[1] for o in bad})
            passed = (not bad) if expect is None else (expect in codes)
            ok_all &= passed; n += 1
            print(f"{'통과' if passed else '실패'} | {name} | {label} | 기대 {expect or '오류·경고 없음'} | 실제 {codes or '없음'}")
    print('--- 자체 시험', '모두 통과' if ok_all else '실패 있음', f'({n}건)')
    return 0 if ok_all else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--selftest' in args:
        sys.exit(selftest())
    tpath = None
    if '--template' in args:
        tpath = args[args.index('--template') + 1]
        args = [a for n, a in enumerate(args) if a != '--template' and (n == 0 or args[n - 1] != '--template')]
    if not args:
        print(__doc__)
        sys.exit(2)
    env = load(args[0])
    names = [BY_SEM[sid(s)] for s in env.get('submodels', []) if sid(s) in BY_SEM and s.get('kind', 'Instance') != 'Template']
    if not names:
        print('오류 | T-없음 | - | 이 파일에 PA-SM 5종의 인스턴스 서브모델이 없음')
        sys.exit(1)
    total = 0
    for i, name in enumerate(names):
        print(f"[{RULES[name]['ko']} {name}]")
        total += report(Checker(env, name, load(tpath or default_template(name))).run(metamodel=(i == 0)))
    sys.exit(1 if total else 0)
