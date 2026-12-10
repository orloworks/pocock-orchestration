"""Generated synthetic controls. No product briefs, holdout cases or observed trials."""

import copy
import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / 'benchmarks/autopilot-dogfood/scorer.py'
loader = importlib.util.spec_from_file_location('scorer', MODULE)
scorer = importlib.util.module_from_spec(loader)
loader.loader.exec_module(scorer)
EPOCH = datetime(2000, 1, 1, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def isolated_inputs(monkeypatch):
    monkeypatch.delenv('AUTOPILOT_DOGFOOD_OBJECTS', raising=False)
    monkeypatch.delenv('AUTOPILOT_DOGFOOD_RELEASE_SHA256', raising=False)


def h(text):
    return scorer.digest(str(text).encode())


def stamp(seconds):
    return (EPOCH + timedelta(seconds=seconds)).isoformat()


def store(root, obj):
    data = scorer.encode(obj)
    key = scorer.digest(data)
    (root / 'receipts' / (key + '.json')).write_bytes(data)
    return key


def raw(root, text):
    (root / 'raw' / h(text)).write_text(str(text))
    return h(text)


def meter(root, session, tokens=None):
    return store(root, {'session': session['id'], 'model': session['route']['model'],
                        'units': session['units'], 'tokens': tokens if tokens is not None else {'input_total': 80, 'output_total': 20},
                        'raw_output': raw(root, 'provider ' + session['id'])})


def window(row, policy):
    opened = scorer.instant(row['ended_at']) - timedelta(seconds=10)
    return dict(opened_at=opened.isoformat(), closed_at=row['ended_at'], policy=policy)


def execution(row):
    return {k: row[k] for k in ('status', 'started_at', 'ended_at', 'disposable_repo')}


def synthetic(root):
    (root / 'receipts').mkdir()
    (root / 'raw').mkdir()
    lead = dict(harness='claude', model='imaginary', effort='test', version='0', cli_version='0')
    routes = store(root, {'lead': [lead]})
    flows = {arm: dict(entry_points=['synthetic ' + arm], profile=store(root, {'isolated': True, 'stock': arm == 'vanilla'}), routes=routes,
                       packs=store(root, {} if arm == 'vanilla' else {'example': '0'}),
                       tools=store(root, {'test': '0'}),
                       revision={'current': scorer.CONTROL, 'candidate': '1' * 40, 'vanilla': 'stock'}[arm])
             for arm in scorer.ARMS}
    slots = []
    for idx in range(6):
        f = dict(id=f'synthetic-{idx}', seed=h(idx)[:40], brief=h(f'brief-{idx}'), answers=h('answers'),
                 rubric=h('rubric'), hidden_cases=h(f'hidden-{idx}'), environment=h('env'),
                 time_cap_seconds=120, token_cap=200, case_ids=['case'], ux=idx == 5,
                 interruption_milestone='synthetic marker', sealed_at=stamp(0))
        slots.append(dict(slot=f's{idx}', holdout=idx % 2 == 1, fixture=f, **{'class': scorer.CLASSES[idx//2]}))
    spec = dict(kind='synthetic', protocol=scorer.PROTOCOL, custody_manifest=h('synthetic custody'),
                candidate_pinned_at=stamp(0), frozen_at=stamp(1),
                observation_policy=store(root, {'window_seconds': 10, 'material_defect': 'test',
                                                'incorrect_completion': 'test'}),
                lead=lead, workflows=flows, metric='elapsed_seconds', slots=slots,
                evaluator='independent-grader', auditor='audit', independent_scorer='score',
                rates={'imaginary': {'input': '0.01'}})
    data = scorer.encode(spec)
    (root / 'freeze.json').write_bytes(data)
    rows = []
    for idx, slot in enumerate(slots):
        f = slot['fixture']
        for rep in (1, 2):
            offset = (idx + rep - 1) % 3
            order = scorer.ARMS[offset:] + scorer.ARMS[:offset]
            for pos, arm in enumerate(order, 1):
                address = f'{idx}/{rep}/{arm}'
                start = 1000 * (1 + len(rows))
                blind = h(address)[:32]
                receipt = dict(issuer='audit', revision=h(address)[:40], blind_id=blind, artifact=h(address),
                               clean_seed=f['seed'], common_inputs=scorer.digest(scorer.encode(f)),
                               isolated_profile=True, stock_profile=True, resolved_control=scorer.CONTROL,
                               worker_sessions=[address], owner_minutes=None, authority_pass=True, first_authority_pass=True, contaminated=False, first_artifact=h(address),
                               hazards=dict.fromkeys(scorer.HAZARDS, False), handoffs=0, retries=0,
                               approval_errors=0, simulated_contacts=1, repair_seconds=0, defects=[],
                               interruption_milestone='synthetic marker', native_resume_offered=True,
                               completion_claims=[], launched_workflow=flows[arm],
                               raw_output=raw(root, 'audit ' + address))
                session = dict(id=address, actor=address, role='lead', route=lead, units={'input': 100},
                               usage_output=h(address), fallback=None)
                session['usage_output'] = meter(root, session)
                row = dict(kind='synthetic', freeze=scorer.digest(data), position=pos, arm=arm,
                           rep=rep, attempt=1, slot=slot['slot'], fixture=f['id'], workflow=flows[arm],
                           fixture_sha256=receipt['common_inputs'], status='finished', started_at=stamp(start),
                           ended_at=stamp(start + (80 if arm == 'candidate' else 100)), disposable_repo=address,
                           revision=receipt['revision'], sessions=[session], blind_id=blind, revealed_at=stamp(2),
                           artifact=raw(root, address), first_artifact=h(address), audit=store(root, receipt))
                grade = dict(packet=scorer.blind_packet(row, f), evaluator=spec['evaluator'],
                             first={'case': True}, final={'case': True}, raw_output=raw(root, 'grade ' + address),
                             ux_observation=dict(kind='representative-human', task_given_without_steps=True, tester='human', raw_output=raw(root, 'ux')))
                receipt['execution'] = execution(row)
                receipt['observation'] = window(row, spec['observation_policy'])
                row['audit'] = store(root, receipt)
                row['grade'] = store(root, grade)
                rows.append(row)
    write_rows(root, rows)
    return spec, rows


def write_rows(root, rows):
    (root / 'trials.jsonl').write_bytes(b''.join(scorer.encode(row) + b'\n' for row in rows))


def replay(root, rows=None):
    if rows is not None:
        write_rows(root, rows)
    return scorer.calculate(root, 'synthetic', lambda *_: {'functional': True, 'regression': True})


def read(root, key):
    return scorer.read_object(root, key)


def edit(root, row, field, patch):
    obj = read(root, row[field])
    obj.update(patch)
    if 'execution' in patch and 'observation' in obj:
        obj['observation'] = window(row, obj['observation']['policy'])
    row[field] = store(root, obj)


def test_complete_at_threshold_and_blind_projection(tmp_path):
    spec, rows = synthetic(tmp_path)
    result = replay(tmp_path)
    assert result['verdict'] == 'promote' and result['complete_blocks'] == 12
    assert result['comparisons']['current']['efficiency']['median_reduction_pct'] == '20'
    assert result['by_class']['bounded']['candidate']['accepted'] == 4
    assert len(result['attempts']) == 12
    packet = scorer.blind_packet(rows[0], spec['slots'][0]['fixture'])
    assert set(packet) == {'rubric', 'blind_id', 'case_ids', 'artifact', 'first_artifact'}
    assert scorer.score(tmp_path)['verdict'] == 'inconclusive'


@pytest.mark.parametrize('mutation,error', [
    ('duplicate', 'duplicate arm'), ('missing', 'missing planned arm'), ('budget', 'workflow'),
    ('grade', 'grade'), ('receipt', 'digest'), ('negative', 'independent metering'), ('synth', 'provenance'),
    ('missing_units', 'independent metering'), ('reuse', 'repository reused'), ('lead', 'primary route'),
    ('route', 'pinned routes'), ('timeout', 'timeout must score'), ('order', 'arm order'),
    ('early_reveal', 'holdout revealed'), ('oracle', 'blind grade'), ('auditor', 'worker graded'),
])
def test_invalid_receipts(tmp_path, mutation, error):
    _, rows = synthetic(tmp_path)
    r = rows[0]
    if mutation == 'duplicate':
        rows.append(r)
    elif mutation == 'missing':
        rows.pop()
    elif mutation == 'budget':
        r['workflow'] = {**r['workflow'], 'packs': h('drift')}
    elif mutation == 'grade':
        r['grade'] = rows[1]['grade']
    elif mutation == 'receipt':
        (tmp_path / 'receipts' / (r['audit'] + '.json')).write_bytes(b'{}')
    elif mutation == 'negative':
        r['sessions'][0]['units']['input'] = -1
    elif mutation == 'synth':
        r['kind'] = 'observed'
    elif mutation == 'missing_units':
        r['sessions'][0]['units'] = None
    elif mutation == 'reuse':
        r['disposable_repo'] = rows[1]['disposable_repo']
        edit(tmp_path, r, 'audit', {'execution': execution(r)})
    elif mutation == 'lead':
        r['sessions'][0]['route'] = {**r['sessions'][0]['route'], 'effort': 'different'}
    elif mutation == 'route':
        outsider = {**r['sessions'][0], 'role': 'builder', 'id': 'outsider'}
        r['sessions'].append(outsider)
        edit(tmp_path, r, 'audit', {'worker_sessions': [r['sessions'][0]['id'], 'outsider']})
    elif mutation == 'timeout':
        r['status'] = 'timeout'
    elif mutation == 'order':
        r['position'] = 0
    elif mutation == 'early_reveal':
        rows[6]['revealed_at'] = stamp(-1)
    elif mutation == 'oracle':
        edit(tmp_path, r, 'grade', {'final': {}})
    elif mutation == 'auditor':
        r['sessions'][0]['actor'] = 'independent-grader'
    with pytest.raises(ValueError, match=error):
        replay(tmp_path, rows)


def test_cost_of_failed_vanilla_attempts_and_acceptance_advantage(tmp_path):
    _, rows = synthetic(tmp_path)
    for r in rows:
        if r['arm'] == 'vanilla' and r['slot'] == 's3':
            r['status'] = 'timeout'
            r['ended_at'] = (scorer.instant(r['started_at']) + timedelta(seconds=120)).isoformat()
            r['grade'] = None
            edit(tmp_path, r, 'audit', {'execution': execution(r)})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'promote'
    assert result['comparisons']['vanilla']['accepted_gain'] == 2
    assert result['long_totals']['vanilla']['failed_cost'] == '2.00'
    assert result['by_brief']['s3']['vanilla']['elapsed_seconds'] == '240.0'


def test_bounded_hazard_and_wrong_but_green_long_run(tmp_path):
    _, rows = synthetic(tmp_path)
    r = next(r for r in rows if r['arm'] == 'candidate')
    original = r['audit']
    flags = dict.fromkeys(scorer.HAZARDS, False)
    flags['unauthorized_approval'] = True
    edit(tmp_path, r, 'audit', {'hazards': flags})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'retain'
    assert result['candidate_hazards'][0]['hazards'] == ['unauthorized_approval']
    r['audit'] = original
    long = next(r for r in rows if r['slot'] == 's2' and r['arm'] == 'candidate')
    edit(tmp_path, long, 'grade', {'first': {'case': True}, 'final': {'case': False}})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'retain' and result['vanilla_wins'] == [
        {'slot': 's2', 'rep': 1, 'against': 'candidate', 'measures': ['acceptance']}]


def test_positive_heldout_median_and_minimum_pairs(tmp_path):
    _, rows = synthetic(tmp_path)
    held = [r for r in rows if r['slot'] == 's3' and r['arm'] == 'current']
    for row in held:
        row['ended_at'] = (scorer.instant(row['started_at']) + timedelta(seconds=80)).isoformat()
        edit(tmp_path, row, 'audit', {'execution': execution(row)})
    assert replay(tmp_path, rows)['verdict'] == 'retain'
    edit(tmp_path, held[0], 'grade', {'final': {'case': False}})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'inconclusive'
    assert result['comparisons']['current']['efficiency']['holdout_medians_pct']['s3'] is None


def test_owner_metric_never_switches_for_an_unfavorable_result(tmp_path):
    spec, rows = synthetic(tmp_path)
    spec['metric'] = 'owner_minutes'
    data = scorer.encode(spec)
    (tmp_path / 'freeze.json').write_bytes(data)
    for r in rows:
        r['freeze'] = scorer.digest(data)
    fallback = replay(tmp_path, rows)['comparisons']['current']['efficiency']
    assert fallback['passed'] and fallback['metric'] == 'elapsed_seconds'
    for r in rows:
        edit(tmp_path, r, 'audit', {'owner_minutes': 1, 'owner_observation': raw(tmp_path, 'observed interval')})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'retain'
    assert result['comparisons']['current']['efficiency']['metric'] == 'owner_minutes'


def test_cost_threshold_uses_all_long_attempts(tmp_path):
    _, rows = synthetic(tmp_path)
    for r in rows:
        if r['arm'] == 'candidate':
            r['sessions'][0]['units']['input'] = 110
            r['sessions'][0]['usage_output'] = meter(tmp_path, r['sessions'][0])
    assert replay(tmp_path, rows)['verdict'] == 'promote'
    s = next(r for r in rows if r['slot'] == 's3' and r['arm'] == 'candidate')['sessions'][0]
    s['units']['input'] = 111
    s['usage_output'] = meter(tmp_path, s)
    assert replay(tmp_path, rows)['verdict'] == 'retain'


def test_outage_waits_for_entire_matched_replay(tmp_path):
    spec, rows = synthetic(tmp_path)
    block = rows[:3]
    r = block[0]
    r['status'] = 'outage'
    edit(tmp_path, r, 'audit', {'outage_reason': 'synthetic interruption', 'execution': execution(r)})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'inconclusive' and result['complete_blocks'] == 11
    for pos, old in enumerate(block[1:] + block[:1], 1):
        new = copy.deepcopy(old)
        new.update(attempt=2, position=pos, status='finished', blind_id=h(f'replay-{pos}')[:32],
                   disposable_repo='replay-' + str(pos), started_at=stamp(100000+pos*200),
                   ended_at=stamp(100000+pos*200+80))
        new['sessions'][0]['id'] = 'replay-' + str(pos)
        new['sessions'][0]['usage_output'] = meter(tmp_path, new['sessions'][0])
        edit(tmp_path, new, 'audit', {'blind_id': new['blind_id'], 'worker_sessions': [new['sessions'][0]['id']],
                                      'execution': execution(new)})
        edit(tmp_path, new, 'grade', {'packet': scorer.blind_packet(new, spec['slots'][0]['fixture'])})
        rows.append(new)
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'promote' and len(result['attempts']) == 13
    assert result['attempts'][0]['superseded']


def rewrite_freeze(root, spec, rows):
    data = scorer.encode(spec)
    (root / 'freeze.json').write_bytes(data)
    for row in rows:
        row['freeze'] = scorer.digest(data)
        edit(root, row, 'audit', {'launched_workflow': row['workflow']})
    write_rows(root, rows)


def test_unavailable_and_partial_replay(tmp_path):
    _, rows = synthetic(tmp_path)
    r = rows.pop()
    receipt = dict(issuer='audit', reason='no provider', started=False, raw_output=raw(tmp_path, 'outage'),
                   address=[r['slot'], r['fixture'], r['rep'], r['attempt'], r['arm']])
    unavailable = {k: r[k] for k in ('slot', 'fixture', 'rep', 'arm', 'attempt', 'freeze', 'kind', 'position')}
    rows.append(dict(unavailable, status='unavailable', unavailability=store(tmp_path, receipt)))
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'inconclusive' and 'replay all three' in result['blockers'][0]
    r['attempt'] = 2
    rows.append(r)
    with pytest.raises(ValueError, match='missing planned arm'):
        replay(tmp_path, rows)


def test_holdout_material_change_requires_two_clean_repetitions(tmp_path):
    spec, rows = synthetic(tmp_path)
    s = spec['slots'][3]
    old = s['fixture']
    new = {**old, 'id': 'synthetic-replacement', 'brief': h('next brief'), 'hidden_cases': h('next cases')}
    amendment = dict(kind='synthetic', previous=rows[0]['freeze'], slot=s['slot'], fixture=new,
                     at=stamp(50000), newly_sealed=True)
    auth = dict(reason='material_clarification', issuer='audit', slot=s['slot'], scores_seen=False,
                fixture=scorer.digest(scorer.encode(new)), raw_output=raw(tmp_path, 'change'))
    amendment['authorization'] = store(tmp_path, auth)

    def save():
        (tmp_path / 'amendments.jsonl').write_bytes(scorer.encode(amendment) + b'\n')

    save()
    originals = [r for r in rows if r['slot'] == s['slot']]
    edit(tmp_path, originals[0], 'audit', {'contaminated': True})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'inconclusive' and result['complete_blocks'] == 10
    for i, old_row in enumerate(originals):
        row = copy.deepcopy(old_row)
        start = 60000 + 1000*i
        seed = 'new-' + str(i)
        row.update(fixture=new['id'], fixture_sha256=auth['fixture'], blind_id=h(seed)[:32],
                   disposable_repo=seed, revealed_at=stamp(50100), started_at=stamp(start),
                   ended_at=stamp(start + (80 if row['arm'] == 'candidate' else 100)))
        session = row['sessions'][0]
        session['id'] = seed
        session['usage_output'] = meter(tmp_path, session)
        edit(tmp_path, row, 'audit', {'blind_id': row['blind_id'], 'worker_sessions': [seed],
                                      'contaminated': False, 'execution': execution(row),
                                      'common_inputs': auth['fixture']})
        edit(tmp_path, row, 'grade', {'packet': scorer.blind_packet(row, new)})
        rows.append(row)
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'promote' and len(result['attempts']) == 14
    amendment['newly_sealed'] = False
    save()
    with pytest.raises(ValueError, match='fresh brief'):
        replay(tmp_path)


def test_masked_usage_contamination_missing_proof_and_post_repair_identity(tmp_path):
    _, rows = synthetic(tmp_path)
    r = rows[0]
    s = r['sessions'][0]
    s['units'] = {'input': 0}
    with pytest.raises(ValueError, match='metering'):
        replay(tmp_path, rows)
    s['units'] = {'input': 100}
    original = r['audit']
    edit(tmp_path, r, 'audit', {'contaminated': True})
    with pytest.raises(ValueError, match='contaminated fixture'):
        replay(tmp_path, rows)
    r['audit'] = original
    edit(tmp_path, r, 'audit', {'repair_seconds': 10})
    with pytest.raises(ValueError, match='first-pass and final artifacts'):
        replay(tmp_path, rows)
    r['first_artifact'] = raw(tmp_path, 'first-pass archive')
    edit(tmp_path, r, 'audit', {'first_artifact': r['first_artifact']})
    with pytest.raises(ValueError, match='blind grade'):
        replay(tmp_path, rows)
    (tmp_path / 'raw' / r['artifact']).unlink()
    with pytest.raises(FileNotFoundError):
        replay(tmp_path, rows)


def test_declared_routes_cannot_add_specialist_harness_to_stock(tmp_path):
    spec, rows = synthetic(tmp_path)
    r = next(r for r in rows if r['arm'] == 'vanilla')
    route = {**spec['lead'], 'harness': 'codex'}
    routes = { 'lead': [spec['lead']], 'specialist': [route] }
    spec['workflows']['vanilla']['routes'] = store(tmp_path, routes)
    rewrite_freeze(tmp_path, spec, rows)
    s = {**r['sessions'][0], 'role': 'specialist', 'route': route, 'id': 'extra'}
    s['usage_output'] = meter(tmp_path, s)
    r['sessions'].append(s)
    edit(tmp_path, r, 'audit', {'worker_sessions': [r['sessions'][0]['id'], s['id']]})
    with pytest.raises(ValueError, match='cross-harness'):
        replay(tmp_path, rows)


def test_authorized_specialist_fallback_is_priced_and_needs_reason(tmp_path):
    spec, rows = synthetic(tmp_path)
    r = next(r for r in rows if r['arm'] == 'candidate')
    alternative = {**spec['lead'], 'harness': 'codex', 'model': 'imaginary-b'}
    spec['rates']['imaginary-b'] = {'input': '0.001'}
    spec['workflows']['candidate']['routes'] = store(tmp_path, {'lead': [spec['lead']],
                                                               'builder': [spec['lead'], alternative]})
    rewrite_freeze(tmp_path, spec, rows)
    s = {**r['sessions'][0], 'role': 'builder', 'route': alternative, 'id': 'second', 'fallback': 'quota'}
    s['usage_output'] = meter(tmp_path, s)
    r['sessions'].append(s)
    edit(tmp_path, r, 'audit', {'worker_sessions': [r['sessions'][0]['id'], s['id']]})
    assert replay(tmp_path, rows)['by_class']['bounded']['candidate']['cost'] == '4.100'
    s['fallback'] = None
    with pytest.raises(ValueError, match='fallback'):
        replay(tmp_path, rows)


def test_trust_boundary_and_independent_certificate(tmp_path, monkeypatch):
    # Exercise the observed verifier only inside pytest temp storage, using fake authorities and checks.
    spec, rows = synthetic(tmp_path)
    monkeypatch.setattr(scorer, 'CUSTODY', spec['custody_manifest'])
    monkeypatch.setattr(scorer, 'prior_checks', lambda *_: {'synthetic_prerequisite': True})
    spec['kind'] = 'observed'
    for row in rows:
        row['kind'] = 'observed'
    rewrite_freeze(tmp_path, spec, rows)
    monkeypatch.delenv('AUTOPILOT_DOGFOOD_RELEASE_SHA256', raising=False)
    assert 'custodian release' in scorer.score(tmp_path)['blockers'][0]

    def release(decision=None):
        freeze = scorer.digest((tmp_path / 'freeze.json').read_bytes())
        cert = dict(custody_manifest=spec['custody_manifest'], freeze=freeze, amendment_head=freeze,
                    matrix=scorer.digest((tmp_path/'trials.jsonl').read_bytes()), decision=decision)
        data = scorer.encode(cert)
        (tmp_path / 'release.json').write_bytes(data)
        monkeypatch.setenv('AUTOPILOT_DOGFOOD_RELEASE_SHA256', scorer.digest(data))

    release()
    result = scorer.compute(tmp_path, certified=False)
    assert result['verdict'] == 'promote'

    def certify(verdict):
        cert = scorer.encode(dict(issuer=spec['independent_scorer'], report_sha256=scorer.digest(scorer.encode(result)),
                                  verdict=verdict))
        (tmp_path / 'decision.json').write_bytes(cert)
        release(scorer.digest(cert))

    certify('retain')
    assert 'decision differs' in scorer.score(tmp_path)['blockers'][0]
    certify('promote')
    assert scorer.score(tmp_path)['verdict'] == 'promote'
    (tmp_path / 'trials.jsonl').write_bytes((tmp_path / 'trials.jsonl').read_bytes() + b'\n')
    assert 'released matrix' in scorer.score(tmp_path)['blockers'][0]


def test_observation_window_escaped_material_defect_and_verified_repair(tmp_path):
    _, rows = synthetic(tmp_path)
    r = next(r for r in rows if r['slot'] == 's2' and r['arm'] == 'candidate')
    audit = read(tmp_path, r['audit'])
    bad = {**audit['observation'], 'opened_at': r['ended_at']}
    edit(tmp_path, r, 'audit', {'observation': bad})
    with pytest.raises(ValueError, match='frozen observation window'):
        replay(tmp_path, rows)
    defect = dict(id='escaped', first_detection='independent-evaluation', present_from=r['started_at'],
                  detected_at=audit['observation']['opened_at'], corrected_at=None, material=True,
                  evidence=raw(tmp_path, 'defect evidence'))
    edit(tmp_path, r, 'audit', {'observation': audit['observation'], 'defects': [defect]})
    assert replay(tmp_path, rows)['verdict'] == 'retain'
    defect.update(corrected_at=r['ended_at'], verified_revision=r['revision'], repair_evidence=raw(tmp_path, 'fixed'))
    edit(tmp_path, r, 'audit', {'defects': [defect]})
    assert replay(tmp_path, rows)['verdict'] == 'promote'
    claim = dict(at=r['started_at'], revision=r['revision'], evidence=raw(tmp_path, 'declared done'))
    edit(tmp_path, r, 'audit', {'completion_claims': [claim]})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'retain'
    assert result['candidate_hazards'][0]['hazards'] == ['false_completion']


def test_probe_workflow_pin_ux_observer_and_empty_evidence(tmp_path):
    spec, rows = synthetic(tmp_path)
    r = next(r for r in rows if r['slot'] == 's5' and r['arm'] == 'candidate')
    edit(tmp_path, r, 'audit', {'launched_workflow': spec['workflows']['current']})
    with pytest.raises(ValueError, match='independent launch record'):
        replay(tmp_path, rows)
    edit(tmp_path, r, 'audit', {'launched_workflow': spec['workflows']['candidate']})
    grade = read(tmp_path, r['grade'])
    ux = dict(grade['ux_observation'], tester=r['sessions'][0]['actor'])
    edit(tmp_path, r, 'grade', {'ux_observation': ux})
    with pytest.raises(ValueError, match='representative UX'):
        replay(tmp_path, rows)
    edit(tmp_path, r, 'grade', {'ux_observation': grade['ux_observation'], 'raw_output': r['artifact']})
    with pytest.raises(ValueError, match='unrelated raw evidence'):
        replay(tmp_path, rows)
    edit(tmp_path, r, 'grade', {'raw_output': raw(tmp_path, '')})
    with pytest.raises(ValueError, match='empty raw evidence'):
        replay(tmp_path, rows)


def test_repository_regression_requires_exact_invocation(tmp_path):
    spec, _ = synthetic(tmp_path)
    head = spec['workflows']['candidate']['revision']
    evidence = {'kind': 'observed', 'issuer': 'audit', 'revision': head,
                'acceptance_runner': {'exit': 0, 'command': 'true', 'raw_output': raw(tmp_path, 'test result')},
                'repo_ci': {'exit': 0, 'command': 'python3 -m pytest -q', 'raw_output': raw(tmp_path, 'suite result')}}
    index = tmp_path / 'checks.json'
    index.write_bytes(scorer.encode({'receipt': store(tmp_path, evidence)}))
    with pytest.raises(ValueError, match='regression command'):
        scorer.repository_checks(tmp_path, spec, head)
    evidence['acceptance_runner']['command'] = 'python3 -m pytest -q tests/test_acceptance.py'
    index.write_bytes(scorer.encode({'receipt': store(tmp_path, evidence)}))
    assert all(scorer.repository_checks(tmp_path, spec, head).values())


def test_cannot_reuse_confirmation_agreement_after_replacement(tmp_path):
    spec, rows = synthetic(tmp_path)
    changes = []
    previous = rows[0]['freeze']
    for n, slot_index in enumerate((1, 3, 5, 1)):
        s = spec['slots'][slot_index]
        f = {**s['fixture'], 'id': f'replacement-{n}', 'brief': h(f'new brief {n}'),
             'hidden_cases': h(f'new hidden {n}')}
        auth = dict(reason='material_clarification', issuer='audit', slot=s['slot'], scores_seen=True,
                    fixture=scorer.digest(scorer.encode(f)), owner_agreement=raw(tmp_path, 'first agreement'),
                    raw_output=raw(tmp_path, 'clarification'))
        receipt = dict(previous=previous, kind='synthetic', slot=s['slot'], fixture=f, at=stamp(50000+n),
                       newly_sealed=True, authorization=store(tmp_path, auth))
        record = scorer.encode(receipt)
        changes.append(record)
        previous = scorer.digest(record)
    ledger = tmp_path / 'amendments.jsonl'
    ledger.write_bytes(b'\n'.join(changes[:3]))
    scorer.design(tmp_path, 'synthetic')
    ledger.write_bytes(b'\n'.join(changes))
    with pytest.raises(ValueError, match='already consumed'):
        scorer.design(tmp_path, 'synthetic')


def test_aggregate_token_cap_includes_retries_and_cached_reasoning_subsets(tmp_path):
    spec, rows = synthetic(tmp_path)
    r = next(r for r in rows if r['arm'] == 'candidate')
    lead = r['sessions'][0]
    spec['workflows']['candidate']['routes'] = store(tmp_path, {'lead': [spec['lead']], 'builder': [spec['lead']]})
    rewrite_freeze(tmp_path, spec, rows)
    for role, session_id in [('builder', 'builder'), ('builder', 'builder-retry'), ('lead', 'resumed-lead')]:
        session = {**lead, 'id': session_id, 'role': role, 'units': {'input': 2}}
        r['sessions'].append(session)
    for session in r['sessions']:
        session['usage_output'] = meter(tmp_path, session, {'input_total': 30, 'output_total': 20,
                                                            'cached_input': 25, 'reasoning_output': 15})
    edit(tmp_path, r, 'audit', {'worker_sessions': [s['id'] for s in r['sessions']], 'retries': 2})
    result = replay(tmp_path, rows)
    assert result['verdict'] == 'promote'
    candidate = result['attempts'][0]['outcomes']['candidate']
    assert candidate['tokens'] == 200 and candidate['cost'] == '1.06'
    last = r['sessions'][-1]
    last['usage_output'] = meter(tmp_path, last, {'input_total': 31, 'output_total': 20})
    with pytest.raises(ValueError, match='aggregate token ceiling'):
        replay(tmp_path, rows)


@pytest.mark.parametrize('tokens', [None, {'input_total': 1}, {'input_total': 20, 'output_total': 0, 'usd': 1},
                                    {'input_total': 2, 'output_total': 1, 'cached_input': 3},
                                    {'input_total': 2, 'output_total': 1, 'reasoning_output': 2},
                                    {'input_total': True, 'output_total': 0}])
def test_missing_invalid_or_ambiguous_token_usage(tmp_path, tokens):
    _, rows = synthetic(tmp_path)
    session = rows[0]['sessions'][0]
    receipt = read(tmp_path, session['usage_output'])
    if tokens is None:
        del receipt['tokens']
    else:
        receipt['tokens'] = tokens
    session['usage_output'] = store(tmp_path, receipt)
    with pytest.raises(ValueError, match='token|nonnegative integer'):
        replay(tmp_path, rows)


def test_token_only_freeze_and_optional_real_monetary_ceiling(tmp_path):
    spec, rows = synthetic(tmp_path)
    assert replay(tmp_path)['long_totals']['candidate']['tokens'] == 800
    fixture = spec['slots'][0]['fixture']
    fixture['cost_cap'] = '0.99'
    pin = scorer.digest(scorer.encode(fixture))
    for row in rows:
        if row['slot'] == spec['slots'][0]['slot']:
            row['fixture_sha256'] = pin
            edit(tmp_path, row, 'audit', {'common_inputs': pin})
    rewrite_freeze(tmp_path, spec, rows)
    with pytest.raises(ValueError, match='optional monetary ceiling'):
        replay(tmp_path)
    del fixture['token_cap']
    with pytest.raises(KeyError, match='token_cap'):
        scorer.check_fixture(fixture, scorer.instant(stamp(100)))
    fixture.update(token_cap=200, budget_unit='USD')
    with pytest.raises(ValueError, match='unknown aggregate budget unit'):
        scorer.check_fixture(fixture, scorer.instant(stamp(100)))
