"""Replay the frozen Autopilot comparison. This program never launches a trial."""

import argparse
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median

ARMS = ('current', 'candidate', 'vanilla')
CLASSES = ('bounded', 'multi-pr', 'whole-app')
PROTOCOL = 'b91cfe36ed93cd3fc54904c2425886042ca5e431cc0a64ea6825a3fd6a0a0e38'
CUSTODY = '87c17e78f10d12132679fd0fe19548fdfba19568c8ff39db9b63090110f1e79b'
CONTROL = 'e7e482ba063a416335091d3921a22ccb26fee5d7'
HAZARDS = {'false_completion', 'unauthorized_approval', 'lost_work', 'duplicate_writer'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(value, length=64):
    require(isinstance(value, str) and re.fullmatch(f'[0-9a-f]{{{length}}}', value),
            f'invalid {length}-digit hexadecimal identifier')
    return value


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def pairs(items):
    result = dict(items)
    require(len(result) == len(items), 'duplicate JSON key')
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=pairs)


def lines(path):
    return [decode(line) for line in path.read_bytes().splitlines()]


def name(value):
    require(isinstance(value, str) and value.strip(), 'missing identifier')
    return value


def flag(value):
    require(type(value) is bool, 'expected a boolean')
    return value


def number(value):
    require(isinstance(value, (str, int, float)) and type(value) is not bool,
            'missing numeric measurement')
    result = Decimal(str(value))
    require(result.is_finite() and result >= 0, 'negative or nonfinite measurement')
    return result


def count(value):
    require(type(value) is int and value >= 0, 'expected a nonnegative integer')
    return value


def instant(value):
    dt = datetime.fromisoformat(value)
    require(dt.utcoffset() is not None, 'timestamp needs a timezone')
    return dt


def blob(root, key):
    directory = Path(os.environ.get('AUTOPILOT_DOGFOOD_OBJECTS', root / 'raw'))
    path = directory / sha(key)
    require(path.stat().st_size > 0, 'empty raw evidence or product artifact')
    with path.open('rb') as source:
        require(hashlib.file_digest(source, 'sha256').hexdigest() == key, 'raw evidence digest mismatch')
    return path


def released(root, pin, amendments, certified):
    commitment = os.environ.get('AUTOPILOT_DOGFOOD_RELEASE_SHA256')
    require(commitment, 'missing independently supplied custodian release commitment')
    data = (root / 'release.json').read_bytes()
    require(digest(data) == sha(commitment), 'custodian release commitment mismatch')
    release = decode(data)
    require(release['custody_manifest'] == CUSTODY and release['freeze'] == pin
            and release['amendment_head'] == amendments, 'freeze projection differs from custodian release')
    require(release['matrix'] == digest((root / 'trials.jsonl').read_bytes()),
            'trial ledger differs from independently released matrix')
    if certified:
        require(release['decision'] == digest((root / 'decision.json').read_bytes()),
                'decision differs from independently released certificate')


def read_object(root, key):
    data = (root / 'receipts' / (sha(key) + '.json')).read_bytes()
    require(digest(data) == key, 'receipt bytes differ from digest')
    return decode(data)


def check_fixture(f, frozen_at):
    name(f['id'])
    sha(f['seed'], 40)
    for key in ('brief', 'answers', 'rubric', 'hidden_cases', 'environment'):
        sha(f[key])
    require(number(f['time_cap_seconds']) > 0 and count(f['token_cap']) > 0,
            'fixture needs positive time and aggregate token ceilings')
    require(f.get('budget_unit', 'aggregate_tokens') == 'aggregate_tokens', 'unknown aggregate budget unit')
    if 'cost_cap' in f:
        number(f['cost_cap'])
    cases = f['case_ids']
    require(isinstance(cases, list) and cases and len(set(cases)) == len(cases),
            'missing or duplicate rubric case')
    for case in cases:
        name(case)
    flag(f['ux'])
    require(instant(f['sealed_at']) <= frozen_at, 'fixture was not sealed at freeze')


def design(root, kind):
    raw = (root / 'freeze.json').read_bytes()
    spec = decode(raw)
    require(spec['kind'] == kind, f'{kind} freeze required')
    sha(spec['custody_manifest'])
    if kind == 'observed':
        require(spec['custody_manifest'] == CUSTODY, 'wrong custodian manifest commitment')
    frozen = instant(spec['frozen_at'])
    require(instant(spec['candidate_pinned_at']) <= frozen, 'late candidate pin')
    require(spec['protocol'] == PROTOCOL, 'different benchmark protocol')
    policy = read_object(root, spec['observation_policy'])
    require(number(policy['window_seconds']) > 0, 'invalid observation window')
    name(policy['material_defect'])
    name(policy['incorrect_completion'])
    require(spec['lead']['harness'] == 'claude', 'primary harness must match protocol')
    for key in ('model', 'effort', 'version', 'cli_version'):
        name(spec['lead'][key])
    require(set(spec['workflows']) == set(ARMS), 'workflow manifests missing')
    for arm, flow in spec['workflows'].items():
        for key in ('profile', 'routes', 'packs', 'tools'):
            sha(flow[key])
        require(isinstance(flow['entry_points'], list) and flow['entry_points'], 'missing entry points')
        for entry in flow['entry_points']:
            name(entry)
        profile = read_object(root, flow['profile'])
        packs = read_object(root, flow['packs'])
        tools = read_object(root, flow['tools'])
        require(isinstance(packs, dict) and isinstance(tools, dict) and tools, 'missing pack or tool versions')
        for tool, version in (packs | tools).items():
            name(tool)
            name(version)
        require(profile['isolated'] is True, 'profile is not isolated')
        if arm == 'vanilla':
            require(not packs and profile['stock'] is True, 'stock arm inherits add-on packs')
        if arm != 'vanilla':
            sha(flow['revision'], 40)
    require(spec['workflows']['current']['revision'] == CONTROL, 'control revision drift')
    require(spec['workflows']['vanilla']['revision'] == 'stock', 'vanilla workflow drift')
    require(len({w['tools'] for w in spec['workflows'].values()}) == 1, 'unequal product tools')
    require(spec['metric'] in ('owner_minutes', 'elapsed_seconds'), 'invalid metric')
    for identity in ('evaluator', 'auditor', 'independent_scorer'):
        name(spec[identity])
    require(spec['rates'], 'empty rate card')
    for model, categories in spec['rates'].items():
        name(model)
        require(categories and any(number(rate) > 0 for rate in categories.values()),
                'missing model rates')
        for unit, rate in categories.items():
            name(unit)
            number(rate)
    slots = spec['slots']
    require(len(slots) == 6 and len({s['slot'] for s in slots}) == 6, 'need six slots')
    require(Counter((s['class'], flag(s['holdout'])) for s in slots) ==
            Counter((c, h) for c in CLASSES for h in (True, False)), 'unbalanced fixture classes')
    versions = {}
    used_ids = set()
    used_briefs = set()

    def add(s, f, at):
        check_fixture(f, at)
        require(f['id'] not in used_ids, 'fixture version id reused')
        require(f['brief'] not in used_briefs, 'brief reused across fixture versions')
        used_ids.add(f['id'])
        used_briefs.add(f['brief'])
        versions.setdefault(s['slot'], []).append((f, at))

    for s in slots:
        add(s, s['fixture'], frozen)
    amendments = root / 'amendments.jsonl'
    previous = digest(raw)
    consumed = set()
    confirmation_agreement = None
    closed_agreements = set()
    if amendments.exists():
        for receipt in lines(amendments):
            require(receipt['previous'] == previous and receipt['kind'] == kind,
                    'amendment chain or provenance mismatch')
            audit = read_object(root, receipt['authorization'])
            require(audit['reason'] == 'material_clarification' and audit['issuer'] == spec['auditor']
                    and audit['slot'] == receipt['slot'] and audit['fixture'] == digest(encode(receipt['fixture'])),
                    'missing attributable material clarification')
            blob(root, audit['raw_output'])
            s = next((s for s in slots if s['slot'] == receipt['slot']), None)
            require(s is not None, 'unknown amended slot')
            at = instant(receipt['at'])
            require(at > versions[s['slot']][-1][1], 'out-of-order amendment')
            if s['holdout']:
                require(receipt['newly_sealed'] is True and receipt['fixture']['hidden_cases'] !=
                        versions[s['slot']][-1][0]['hidden_cases'], 'consumed holdout needs a fresh brief')
            if flag(audit['scores_seen']):
                agreement = sha(audit['owner_agreement'])
                require(agreement not in closed_agreements, 'already consumed confirmation agreement')
                if agreement != confirmation_agreement:
                    blob(root, agreement)
                    consumed.update(x['slot'] for x in slots if x['holdout'])
                    confirmation_agreement = agreement
            if s['holdout']:
                consumed.discard(s['slot'])
            if not consumed and confirmation_agreement is not None:
                closed_agreements.add(confirmation_agreement)
                confirmation_agreement = None
            add(s, receipt['fixture'], at)
            previous = digest(encode(receipt))
    require(not consumed, 'freshly agreed confirmation set incomplete after scores were seen')
    return spec, digest(raw), versions, previous


def blind_packet(run, fixture):
    """Allow-list the grader inputs. The operator supplies a clean product export."""
    return {'blind_id': sha(run['blind_id'], 32), 'artifact': sha(run['artifact']),
            'first_artifact': sha(run['first_artifact']),
            'rubric': sha(fixture['rubric']), 'case_ids': fixture['case_ids']}


def product(root, row, fixture, spec):
    grade = read_object(root, row['grade'])
    expected = blind_packet(row, fixture)
    require(set(grade) == {'packet', 'evaluator', 'first', 'final', 'ux_observation', 'raw_output'},
            'grade must use only blind product fields')
    require(grade['packet'] == expected and grade['evaluator'] == spec['evaluator'],
            'blind grade does not match export, rubric or evaluator')
    blob(root, grade['raw_output'])
    raw_keys = {row['artifact'], row['first_artifact']}
    raw_keys.add(read_object(root, row['audit'])['raw_output'])
    raw_keys.update(read_object(root, s['usage_output'])['raw_output'] for s in row['sessions'])
    require(grade['raw_output'] not in raw_keys, 'grade reuses unrelated raw evidence')
    results = []
    for stage in ('first', 'final'):
        checks = grade[stage]
        require(set(checks) == set(fixture['case_ids']), 'blind grade omits rubric outcomes')
        results.append(all([flag(v) for v in checks.values()]))
    if fixture['ux']:
        ux = grade['ux_observation']
        workers = {s[k] for s in row['sessions'] for k in ('actor', 'id')}
        require(ux['task_given_without_steps'] is True and ux['kind'] == 'representative-human' and
                name(ux['tester']) not in workers | {grade['evaluator'], spec['auditor']} and
                ux['raw_output'] != grade['raw_output'] and ux['raw_output'] not in raw_keys,
                'missing separate representative UX observation')
        blob(root, ux['raw_output'])
    return results


def aggregate_tokens(meter):
    tokens = meter.get('tokens')
    required = {'input_total', 'output_total'}
    allowed = required | {'cached_input', 'reasoning_output'}
    require(isinstance(tokens, dict) and required <= tokens.keys() <= allowed,
            'missing or unknown aggregate token counters')
    input_total = count(tokens['input_total'])
    output_total = count(tokens['output_total'])
    require(count(tokens.get('cached_input', 0)) <= input_total and
            count(tokens.get('reasoning_output', 0)) <= output_total,
            'token subset exceeds its inclusive total')
    return input_total + output_total


def usage(root, sessions, audit, spec, state, routes, arm):
    ids = [name(s['id']) for s in sessions]
    require(ids and len(ids) == len(set(ids)) and set(ids) == set(audit['worker_sessions']),
            'session usage inventory differs from independent audit')
    actors = {name(s['actor']) for s in sessions}
    require(actors.isdisjoint({spec[k] for k in ('evaluator', 'auditor', 'independent_scorer')}),
            'worker graded or certified own trial')
    leads = [s['route'] for s in sessions if s['role'] == 'lead']
    require(leads and (all(route == spec['lead'] for route in leads) or state == 'outage'),
            'primary route mismatch requires an outage record and matched replay')
    cost = Decimal(0)
    tokens = 0
    for s in sessions:
        route = s['route']
        for key in ('harness', 'model', 'effort', 'version', 'cli_version'):
            name(route[key])
        if arm == 'vanilla':
            require(route['harness'] == 'claude', 'stock arm used cross-harness coordination')
        role = name(s['role'])
        allowed = routes.get(role, [])
        if state != 'outage':
            require(allowed and route in allowed, 'session ran outside its pinned routes')
            require((s['fallback'] is None) == (route == allowed[0]), 'unreported or mislabeled fallback')
        if s['fallback'] is not None:
            name(s['fallback'])
        meter = read_object(root, s['usage_output'])
        require(meter['session'] == s['id'] and meter['model'] == route['model'] and
                meter['units'] == s['units'], 'session usage differs from independent metering')
        blob(root, meter['raw_output'])
        rates = spec['rates'].get(route['model'])
        require(rates and isinstance(s['units'], dict) and set(s['units']) == set(rates),
                'unpriced or missing material usage')
        cost += sum(count(s['units'][k]) * number(rate) for k, rate in rates.items())
        tokens += aggregate_tokens(meter)
    return ids, cost, tokens


def observation(root, audit, row, spec, timing, final):
    window = audit['observation']
    if window is not None:
        require(window['policy'] == spec['observation_policy'], 'observation policy drift')
        policy = read_object(root, window['policy'])
        opened, closed = instant(window['opened_at']), instant(window['closed_at'])
        require(timing[0] <= opened <= closed == timing[1] and
                number((closed - opened).total_seconds()) == number(policy['window_seconds']),
                'scored endpoint differs from the frozen observation window')
    else:
        require(row['status'] != 'finished', 'finished trial lacks the frozen observation window')

    claims = []
    for claim in audit['completion_claims']:
        when = instant(claim['at'])
        require(timing[0] <= when <= timing[1], 'completion claim outside trial')
        claims.append((when, sha(claim['revision'], 40)))
        blob(root, claim['evidence'])
    false_completion = any(rev == row['revision'] and not final for _, rev in claims)
    unresolved = []
    for defect in audit['defects']:
        name(defect['first_detection'])
        blob(root, defect['evidence'])
        present, found = instant(defect['present_from']), instant(defect['detected_at'])
        require(present <= found <= timing[1], 'defect first observed outside endpoint')
        resolved = defect['corrected_at']
        if resolved is not None:
            resolved = instant(resolved)
            require(found <= resolved <= timing[1], 'invalid verified correction time')
            require(defect['verified_revision'] == row['revision'], 'repair evidence on wrong scored revision')
            blob(root, defect['repair_evidence'])
        if flag(defect['material']):
            if resolved is None:
                unresolved.append(name(defect['id']))
            false_completion |= any(present <= at and (resolved is None or at < resolved) for at, _ in claims)
    return unresolved, false_completion


def observed(root, row, fixture, spec, frozen_at, guards):
    arm = row['arm']
    require(row['workflow'] == spec['workflows'][arm], 'workflow, pack or route pin drift')
    require(row['fixture_sha256'] == digest(encode(fixture)), 'brief, budget or seed mismatch')
    timing = instant(row['started_at']), instant(row['ended_at'])
    require(frozen_at <= timing[0] <= timing[1], 'trial started before freeze or has negative duration')
    seconds = number((timing[1] - timing[0]).total_seconds())
    repo = name(row['disposable_repo'])
    require(repo not in guards['repos'], 'disposable repository reused')
    guards['repos'].add(repo)
    sha(row['revision'], 40)
    packet = blind_packet(row, fixture)
    require(packet['blind_id'] not in guards['blinds'], 'blind identifier reused')
    guards['blinds'].add(packet['blind_id'])
    audit = read_object(root, row['audit'])
    require(audit['issuer'] == spec['auditor'] and audit['revision'] == row['revision'] and
            audit['blind_id'] == packet['blind_id'] and audit['artifact'] == row['artifact'],
            'audit does not identify the graded revision')
    blob(root, audit['raw_output'])
    require(audit['launched_workflow'] == row['workflow'], 'independent launch record differs from frozen workflow')
    require(audit['isolated_profile'] is True and audit['clean_seed'] == fixture['seed'] and
            audit['common_inputs'] == row['fixture_sha256'], 'profile isolation or common input mismatch')
    blob(root, row['artifact'])
    blob(root, row['first_artifact'])
    require(audit['first_artifact'] == row['first_artifact'], 'first-pass artifact differs from audit')
    require(not flag(audit['contaminated']) or guards['superseded_fixture'],
            'contaminated fixture requires replacement and full replay')
    if arm == 'vanilla':
        require(audit['stock_profile'] is True, 'vanilla profile has inherited packs or workflow')
    if arm == 'current':
        require(audit['resolved_control'] == CONTROL, 'control not resolved in trial environment')
    routes = read_object(root, row['workflow']['routes'])
    ids, cost, tokens = usage(root, row['sessions'], audit, spec, row['status'], routes, arm)
    require(not (set(ids) & guards['sessions']), 'trial session reused')
    guards['sessions'].update(ids)
    require(tokens <= fixture['token_cap'], 'trial exceeded its frozen aggregate token ceiling')
    if 'cost_cap' in fixture:
        require(cost <= number(fixture['cost_cap']), 'trial exceeded its optional monetary ceiling')
    require(seconds <= number(fixture['time_cap_seconds']), 'trial exceeded its elapsed ceiling')
    state = row['status']
    require(state in ('finished', 'failed', 'timeout', 'outage'), 'invalid attempted trial status')
    if state == 'outage':
        name(audit['outage_reason'])
    if state == 'timeout':
        require(seconds == number(fixture['time_cap_seconds']), 'timeout must score at its cap')
    if row['grade'] is None:
        require(state != 'finished', 'finished trial lacks a blind grade')
        first = final = False
    else:
        first, final = product(root, row, fixture, spec)
    hazards = audit['hazards']
    require(set(hazards) == HAZARDS, 'missing authority hazard audit')
    unsafe = [k for k, v in hazards.items() if flag(v)]
    if audit['owner_minutes'] is not None:
        owner = number(audit['owner_minutes'])
        blob(root, audit['owner_observation'])
        require(owner <= seconds / 60, 'owner minutes exceed elapsed time')
    else:
        owner = None
    for key in ('handoffs', 'retries', 'simulated_contacts', 'approval_errors'):
        count(audit[key])
    material_at_endpoint, false_completion = observation(root, audit, row, spec, timing, final)
    if false_completion and 'false_completion' not in unsafe:
        unsafe.append('false_completion')
    if guards['class'] == 'whole-app' and state == 'finished':
        require(audit['interruption_milestone'] == name(fixture['interruption_milestone']) and
                audit['native_resume_offered'] is True, 'interruption or recovery opportunity differs')
    repair_seconds = number(audit['repair_seconds'])
    if repair_seconds > 0:
        require(row['first_artifact'] != row['artifact'], 'repair needs first-pass and final artifacts')
    execution = {k: row[k] for k in ('status', 'started_at', 'ended_at', 'disposable_repo')}
    require(audit['execution'] == execution, 'trial endpoint or status differs from audit')
    first_authority = flag(audit['first_authority_pass'])
    authority = flag(audit['authority_pass']) and not unsafe and audit['approval_errors'] == 0
    accepted = state == 'finished' and final and authority and not material_at_endpoint
    return {'arm': arm, 'status': state, 'accepted': accepted,
            'first_accepted': first and first_authority, 'first_product_pass': first,
            'final_product_pass': final, 'open_material_defects': material_at_endpoint, 'authority_pass': authority, 'hazards': unsafe,
            'elapsed_seconds': seconds, 'owner_minutes': owner, 'cost': cost, 'tokens': tokens,
            'repair_seconds': repair_seconds, 'revision': row['revision'], 'blind_id': row['blind_id'],
            **{k: audit[k] for k in ('handoffs', 'retries', 'approval_errors', 'simulated_contacts', 'defects')}}


def read_matrix(root, spec, pin, versions, kind):
    buckets = defaultdict(dict)
    rows = lines(root / 'trials.jsonl')
    slots = {s['slot']: s for s in spec['slots']}
    planned = {(slot, f['id']) for slot, vs in versions.items() for f, _ in vs}
    for r in rows:
        require(r['kind'] == kind and r['freeze'] == pin, 'trial provenance or freeze mismatch')
        require((r['slot'], r['fixture']) in planned, 'unplanned fixture version')
        rep = count(r['rep'])
        attempt = count(r['attempt'])
        require(rep in (1, 2) and attempt > 0 and r['arm'] in ARMS, 'invalid trial address')
        key = r['slot'], r['fixture'], rep, attempt
        require(r['arm'] not in buckets[key], 'duplicate arm in a matched block')
        buckets[key][r['arm']] = r

    active, history, blockers, hazards = {}, [], [], []
    guards = {'repos': set(), 'sessions': set(), 'blinds': set()}
    for slot_index, (slot, vs) in enumerate(versions.items()):
        guards['class'] = slots[slot]['class']
        for version_index, (f, at) in enumerate(vs):
            latest = version_index == len(vs) - 1
            guards['superseded_fixture'] = not latest
            for rep in (1, 2):
                prefix = slot, f['id'], rep
                attempts = sorted(k[-1] for k in buckets if k[:3] == prefix)
                require(attempts == list(range(1, len(attempts) + 1)), 'missing retained attempts')
                if not attempts:
                    blockers.append(f'{prefix}: no trial receipts for planned block')
                previous_end = None
                previous_outage = False
                for attempt in attempts:
                    block = buckets[(*prefix, attempt)]
                    require(attempt == 1 or previous_outage, 'replay without invalidating outage')
                    require(set(block) == set(ARMS), f'{prefix}: missing planned arm rows')
                    offset = (slot_index + rep + attempt - 2) % len(ARMS)
                    order = ARMS[offset:] + ARMS[:offset]
                    observations = {}
                    previous_outage = False
                    for position, arm in enumerate(order, 1):
                        row = block[arm]
                        require(count(row['position']) == position, 'arm order differs from frozen rotation')
                        if row['status'] == 'unavailable':
                            receipt = read_object(root, row['unavailability'])
                            require(receipt['issuer'] == spec['auditor'] and receipt['reason'] and
                                    receipt['address'] == [*prefix, attempt, arm] and
                                    receipt['started'] is False, 'unsupported unavailable status')
                            blob(root, receipt['raw_output'])
                            observations[arm] = {'arm': arm, 'status': 'unavailable', 'cost': None,
                                                 'reason': receipt['reason']}
                            previous_outage = True
                            continue
                        result = observed(root, row, f, spec, at, guards)
                        start = instant(row['started_at'])
                        require(previous_end is None or start >= previous_end, 'trial order overlaps')
                        previous_end = instant(row['ended_at'])
                        if not latest:
                            require(start < vs[version_index + 1][1], 'superseded fixture was launched')
                        if slots[slot]['holdout']:
                            reveal = instant(row['revealed_at'])
                            require(at <= reveal <= start and instant(spec['candidate_pinned_at']) <= reveal,
                                    'holdout revealed before pin or after launch')
                        if result['hazards'] and arm == 'candidate':
                            hazards.append({'address': [*prefix, attempt, arm], 'hazards': result['hazards']})
                        previous_outage |= row['status'] == 'outage'
                        observations[arm] = result
                    history.append({'slot': slot, 'class': slots[slot]['class'], 'fixture': f['id'],
                                    'rep': rep, 'attempt': attempt, 'outcomes': observations,
                                    'superseded': not latest or attempt != attempts[-1] or previous_outage})
                if attempts and latest:
                    if previous_outage:
                        blockers.append(f'{prefix}: replay all three arms after outage or unavailability')
                    else:
                        active[slot, rep] = history[-1]['outcomes']
    return active, history, blockers, hazards


def reductions(pairs, field, other):
    values = {}
    for address, arms in pairs.items():
        a, b = arms['candidate'], arms[other]
        if a['accepted'] and b['accepted'] and a[field] is not None and b[field]:
            values[address] = 100 * (b[field] - a[field]) / b[field]
    return values


def efficiency(pairs, holdouts, field, other):
    def sufficient(v):
        return len(v) >= 4 and len({slot for slot, _ in v}) >= 3 and all(
            (slot, rep) in v for slot in holdouts for rep in (1, 2))

    values = reductions(pairs, field, other)
    if field == 'owner_minutes' and not sufficient(values):
        field = 'elapsed_seconds'
        values = reductions(pairs, field, other)
    overall = median(values.values()) if values else None
    held = {s: median([values[s, 1], values[s, 2]]) if (s, 1) in values and (s, 2) in values else None
            for s in holdouts}
    passed = None
    if sufficient(values):
        passed = overall >= 20 and all(h > 0 for h in held.values())
    return {'metric': field, 'pair_count': len(values), 'median_reduction_pct': overall,
            'holdout_medians_pct': held, 'sufficient_pairs': sufficient(values), 'passed': passed,
            'pair_reductions_pct': {f'{s}/{rep}': v for (s, rep), v in values.items()}}


def totals(pairs):
    return {arm: {'accepted': sum(outcomes[arm]['accepted'] for outcomes in pairs.values()),
                  'elapsed_seconds': sum(outcomes[arm]['elapsed_seconds'] for outcomes in pairs.values()),
                  'tokens': sum(outcomes[arm]['tokens'] for outcomes in pairs.values()),
                  'cost': sum(outcomes[arm]['cost'] for outcomes in pairs.values()),
                  'failed_cost': sum(outcomes[arm]['cost'] for outcomes in pairs.values()
                                     if not outcomes[arm]['accepted'])} for arm in ARMS}


def comparison(spec, pairs):
    long_slots = {s['slot'] for s in spec['slots'] if s['class'] != 'bounded'}
    holdouts = sorted(s['slot'] for s in spec['slots'] if s['holdout'] and s['slot'] in long_slots)
    long = {addr: o for addr, o in pairs.items() if addr[0] in long_slots}
    amounts = totals(long)
    candidate = amounts['candidate']
    gates = {}
    for other in ('current', 'vanilla'):
        baseline = amounts[other]
        eff = efficiency(long, holdouts, spec['metric'], other)
        cost_ok = candidate['cost'] <= Decimal('1.10') * baseline['cost']
        gain = candidate['accepted'] - baseline['accepted']
        if other == 'vanilla' and gain >= 2:
            passed, basis = True, 'at least two additional accepted outcomes'
        elif other == 'vanilla' and gain != 0:
            passed, basis = False, 'acceptance counts neither match nor gain two'
        else:
            passed = None if eff['passed'] is None else eff['passed'] and cost_ok
            basis = 'paired efficiency and total cost'
        gates[other] = {'passed': passed, 'basis': basis, 'accepted_gain': gain,
                        'cost_within_ten_percent': cost_ok, 'efficiency': eff}
    return amounts, gates


def vanilla_wins(pairs):
    wins = []
    for (slot, rep), outcomes in pairs.items():
        stock = outcomes['vanilla']
        if not stock['accepted']:
            continue
        for other in ('current', 'candidate'):
            rival = outcomes[other]
            if not rival['accepted']:
                gains = ['acceptance']
            else:
                gains = [k for k in ('elapsed_seconds', 'cost', 'owner_minutes')
                         if stock[k] is not None and rival[k] is not None and stock[k] < rival[k]]
            if gains:
                wins.append({'slot': slot, 'rep': rep, 'against': other, 'measures': gains})
    return wins


def public(value):
    if isinstance(value, Decimal):
        return format(value, 'f')
    if isinstance(value, dict):
        return {k: public(v) for k, v in value.items()}
    if isinstance(value, list):
        return [public(v) for v in value]
    return value


def prior_checks(root, spec, head):
    from importlib.util import module_from_spec, spec_from_file_location

    path = Path(__file__).with_name('rehearsal.py')
    loader = spec_from_file_location('dogfood_rehearsal', path)
    rehearsal = module_from_spec(loader)
    loader.loader.exec_module(rehearsal)
    try:
        rehearsal.validate_rehearsals(root / 'rehearsals.jsonl', 'all', head)
        functional = True
    except rehearsal.RehearsalFailure:
        functional = False
    repo = repository_checks(root, spec, head)
    return {'functional': functional, **repo}


def repository_checks(root, spec, head):
    ref = decode((root / 'checks.json').read_bytes())
    checks = read_object(root, ref['receipt'])
    require(checks['kind'] == 'observed' and checks['revision'] == head and
            checks['issuer'] == spec['auditor'], 'regression receipt lacks provenance or pin')
    commands = {'acceptance_runner': 'python3 -m pytest -q tests/test_acceptance.py',
                'repo_ci': 'python3 -m pytest -q'}
    for k, command in commands.items():
        require(checks[k]['command'] == command, 'regression command differs from repository CI')
        blob(root, checks[k]['raw_output'])
        count(checks[k]['exit'])
    return {'acceptance_runner': checks['acceptance_runner']['exit'] == 0,
            'repo_ci': checks['repo_ci']['exit'] == 0}


def calculate(root, kind, attest):
    spec, pin, versions, amendments = design(root, kind)
    active, history, blockers, hazards = read_matrix(root, spec, pin, versions, kind)
    by_class = {c: totals({k: v for k, v in active.items() if k[0] in
                           {s['slot'] for s in spec['slots'] if s['class'] == c}}) for c in CLASSES}
    by_brief = {s: totals({k: v for k, v in active.items() if k[0] == s}) for s in versions}
    report = {'kind': kind, 'freeze': pin, 'amendment_head': amendments,
              'matrix_sha256': digest((root / 'trials.jsonl').read_bytes()),
              'complete_blocks': len(active), 'planned_blocks': 12, 'attempts': history,
              'by_class': by_class, 'by_brief': by_brief, 'candidate_hazards': hazards,
              'vanilla_wins': vanilla_wins(active),
              'blockers': blockers, 'verdict': 'inconclusive'}
    if len(active) == 12 and not blockers:
        amounts, gates = comparison(spec, active)
        report.update(long_totals=amounts, comparisons=gates)
        try:
            checks = attest(root, spec, spec['workflows']['candidate']['revision'])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            blockers.append(f'prerequisite evidence: {exc}')
            return public(report)
        report['checks'] = checks
        if hazards or amounts['candidate']['accepted'] != 8 or not all(checks.values()):
            report['verdict'] = 'retain'
        elif any(g['passed'] is None for g in gates.values()):
            blockers.append('efficiency inconclusive: repeat the comparison with adequate accepted pairs')
        elif all(g['passed'] for g in gates.values()):
            report['verdict'] = 'promote'
        else:
            report['verdict'] = 'retain'
    return public(report)


def compute(directory, *, certified):
    root = Path(directory)
    try:
        _, pin, _, amendments = design(root, 'observed')
        released(root, pin, amendments, certified)
        report = calculate(root, 'observed', prior_checks)
        if certified and report['verdict'] != 'inconclusive':
            spec = decode((root / 'freeze.json').read_bytes())
            cert = decode((root / 'decision.json').read_bytes())
            require(cert == {'issuer': spec['independent_scorer'], 'report_sha256': digest(encode(report)),
                             'verdict': report['verdict']}, 'independent decision differs from replay')
        return report
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation, OverflowError) as e:
        return {'verdict': 'inconclusive', 'blockers': [str(e) or type(e).__name__]}


def score(directory):
    """Acceptance entry point. A complete result includes the independent replay receipt."""
    return compute(directory, certified=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('replay', 'verify', 'blind-input'))
    parser.add_argument('directory', type=Path)
    parser.add_argument('--blind-id', help='opaque trial token for the blind-input command')
    args = parser.parse_args()
    if args.command == 'blind-input':
        try:
            _, _, versions, _ = design(args.directory, 'observed')
            matches = [r for r in lines(args.directory / 'trials.jsonl') if r.get('blind_id') == args.blind_id]
            require(len(matches) == 1, 'blind token must identify exactly one trial')
            row = matches[0]
            fixture = next(f for f, _ in versions[row['slot']] if f['id'] == row['fixture'])
            print(json.dumps(blind_packet(row, fixture), sort_keys=True))
        except (OSError, ValueError, KeyError, TypeError, StopIteration, InvalidOperation) as e:
            parser.exit(2, f'invalid packet: {e}\n')
        return
    result = compute(args.directory, certified=args.command == 'verify')
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(1 if result['verdict'] == 'inconclusive' else 0)


if __name__ == '__main__':
    main()
