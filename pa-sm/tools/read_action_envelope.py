# -*- coding: utf-8 -*-
"""행동 허용범위(ActionEnvelope, 서브모델 틀 v0.1) 읽기 예제. 표준 라이브러리만 쓴다.

쓰는 법 (<파일>은 .aasx 또는 AAS 환경 JSON)
  python read_action_envelope.py <파일>
        제약을 한 줄씩 펴서 표로 보여 준다.
  python read_action_envelope.py <파일> --csv
        같은 내용을 CSV로 낸다.
  python read_action_envelope.py <파일> --check Payload=12 AmbientTemperature=25
        명령 값(또는 현재 값)이 허용범위 안인지 판정한다. 하나라도 벗어나면 종료 코드 1.
        허용범위 상태가 Approved가 아니면 판정하지 않는다(초안으로 시험하려면 --allow-draft).

이 파일은 "이렇게 읽으면 된다"를 보여 주는 예제다. 실제 안전 게이트나 런타임 감시에 그대로 쓰지 않는다.
식별자 주소(https://aas.tta.or.kr/...)는 2026-12-07에 확정했다. 주소는 아래 SM_SEM 한 곳에 둔다.
"""
import csv, io, json, sys, zipfile

SM_SEM = 'https://aas.tta.or.kr/ids/sm/ActionEnvelope/0/1'   # 서브모델 semanticId (주소 확정 2026-12-07)


def load(path):
    """.aasx이면 그 안의 aasx/data.json을, 아니면 JSON 파일을 읽는다."""
    if path.lower().endswith('.aasx'):
        return json.loads(zipfile.ZipFile(path).read('aasx/data.json').decode('utf-8-sig'))
    return json.load(open(path, encoding='utf-8-sig'))


def first_key(ref):
    """참조(Reference)의 첫 키 값. semanticId나 사전 항목 참조에서 쓴다."""
    keys = (ref or {}).get('keys') or [{}]
    return keys[0].get('value')


def child(elements, id_short):
    for e in elements or []:
        if e.get('idShort') == id_short:
            return e
    return None


def find_envelope(env):
    for sm in env.get('submodels', []):
        if first_key(sm.get('semanticId')) == SM_SEM and sm.get('kind', 'Instance') == 'Instance':
            return sm
    raise SystemExit('이 파일에 행동 허용범위 서브모델(semanticId %s)이 없다' % SM_SEM)


def concept(env, cd_id):
    """사전 항목(개념설명)의 이름과 단위. 파일 안에 없으면 빈 값."""
    for cd in env.get('conceptDescriptions', []):
        if cd.get('id') == cd_id:
            ds = (cd.get('embeddedDataSpecifications') or [{}])[0].get('dataSpecificationContent', {})
            names = {n.get('language'): n.get('text') for n in ds.get('preferredName', [])}
            return {'idShort': cd.get('idShort', ''), 'name': names.get('ko') or names.get('en') or '', 'unit': ds.get('unit', '')}
    return {'idShort': '', 'name': '', 'unit': ''}


def resolve(env, ref):
    """같은 파일 안의 요소를 가리키는 참조(ModelReference)를 따라가 그 요소를 돌려준다. 못 찾으면 None."""
    keys = (ref or {}).get('keys') or []
    if not keys or keys[0].get('type') != 'Submodel':
        return None
    sm = next((s for s in env.get('submodels', []) if s.get('id') == keys[0]['value']), None)
    if sm is None:
        return None
    cur, elems = sm, sm.get('submodelElements', [])
    for k in keys[1:]:
        v = k['value']
        if isinstance(elems, list) and v.isdigit() and cur.get('modelType') == 'SubmodelElementList':
            cur = elems[int(v)] if int(v) < len(elems) else None      # 목록은 순번으로 가리킨다
        else:
            cur = child(elems, v)
        if cur is None:
            return None
        elems = cur.get('value') if isinstance(cur.get('value'), list) else []
    return cur


def path_of(ref):
    """참조를 사람이 읽는 경로로. 예: TechnicalData/TechnicalPropertyAreas/0/MaximumPayload"""
    keys = (ref or {}).get('keys') or []
    if not keys:
        return ''
    head = keys[0]['value'].split('/ids/sm/')[-1].split('/')
    name = head[1] if len(head) > 1 else keys[0]['value']        # .../ids/sm/<자산>/<서브모델 이름>/...
    return '/'.join([name] + [k['value'] for k in keys[1:]])


def num(x):
    return None if x in (None, '') else float(x)


def read(env):
    sm = find_envelope(env)
    top = sm.get('submodelElements', [])
    info = {'version': (child(top, 'EnvelopeVersion') or {}).get('value'),
            'status': (child(top, 'EnvelopeStatus') or {}).get('value'),
            'submodelId': sm.get('id')}
    rows = []
    for list_name, kind in (('ActionLimits', 'ActionLimit'), ('OddConditions', 'OddCondition')):
        lst = child(top, list_name)
        for item in (lst or {}).get('value', []):
            el = item.get('value', [])
            q_id = first_key((child(el, 'ConstrainedQuantity') or {}).get('value'))
            cd = concept(env, q_id)
            rng = child(el, 'PermittedRange')
            vals = child(el, 'PermittedValues')
            mon = child(el, 'MonitoredValueRef')
            caps = child(el, 'CapabilityRefs')
            cap_vals = []
            for c in (caps or {}).get('value', []):
                target = resolve(env, c.get('value'))
                cap_vals.append('%s=%s' % (path_of(c.get('value')).split('/')[-1], (target or {}).get('value', '?')))
            provisional = any(q.get('type') == 'Provisional' and str(q.get('value')).lower() == 'true'
                              for e in el for q in e.get('qualifiers', []) or [])
            rows.append({'kind': kind,
                         'constraintId': (child(el, 'ConstraintId') or {}).get('value'),
                         'quantity': cd['idShort'] or (q_id or '').rstrip('/').split('/')[-3:-2][0] if q_id else '',
                         'quantityName': cd['name'], 'unit': cd['unit'], 'quantityId': q_id,
                         'min': num((rng or {}).get('min')), 'max': num((rng or {}).get('max')),
                         'values': [v.get('value') for v in (vals or {}).get('value', [])],
                         'monitored': path_of((mon or {}).get('value')),
                         'capability': ', '.join(cap_vals), 'provisional': provisional})
    return info, rows


def inside(row, value):
    """값이 제약 한 건 안에 있으면 True. 구간이면 수로, 값 목록이면 글자 그대로 비교한다."""
    if row['values']:
        return str(value) in row['values']
    v = float(value)
    return (row['min'] is None or v >= row['min']) and (row['max'] is None or v <= row['max'])


def fmt(row):
    if row['values']:
        return ' | '.join(row['values'])
    lo = '' if row['min'] is None else '%g' % row['min']
    hi = '' if row['max'] is None else '%g' % row['max']
    return '%s ~ %s' % (lo or '(제한 없음)', hi or '(제한 없음)')


def main(argv):
    if not argv or argv[0].startswith('-'):
        raise SystemExit(__doc__)
    env = load(argv[0])
    info, rows = read(env)
    if '--csv' in argv:
        cols = ['kind', 'constraintId', 'quantity', 'quantityName', 'unit', 'min', 'max', 'values', 'monitored', 'capability', 'provisional', 'quantityId']
        w = csv.writer(sys.stdout)
        w.writerow(cols)
        for r in rows:
            w.writerow(['|'.join(r[c]) if c == 'values' else ('' if r[c] is None else r[c]) for c in cols])
        return 0
    print('허용범위 판 %s, 상태 %s' % (info['version'], info['status']))
    if '--check' not in argv:
        for r in rows:
            print('%-12s %-7s %-22s %-18s %-4s 대조: %-28s 사양: %s%s' % (
                r['kind'], r['constraintId'], r['quantity'], fmt(r), r['unit'], r['monitored'] or '-', r['capability'] or '-',
                '  [임시값]' if r['provisional'] else ''))
        return 0
    if info['status'] != 'Approved' and '--allow-draft' not in argv:
        print('판정하지 않음: 상태가 Approved가 아니다. 승인된 허용범위만 집행의 입력이 된다.')
        return 2
    bad = 0
    for pair in argv[argv.index('--check') + 1:]:
        if pair.startswith('--'):
            continue
        name, value = pair.split('=', 1)
        hits = [r for r in rows if r['quantity'] == name]
        if not hits:
            print('%s=%s  → 이 양에 대한 제약이 없다(허용범위가 말하지 않는 양)' % (name, value))
            continue
        for r in hits:
            ok = inside(r, value)
            bad += (not ok)
            print('%s=%s %s  → %s  (%s %s, 허용 %s)' % (name, value, r['unit'], '허용' if ok else '거부', r['kind'], r['constraintId'], fmt(r)))
    return 1 if bad else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
