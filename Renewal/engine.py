"""Deterministic, offline and read-only PS2 reasoning engine."""
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

IST = timezone(timedelta(hours=5, minutes=30))
LINE = re.compile(r'^([^|\n]+)\|\s*INR\s*([\d,]+)\s*\|\s*(month|year|once)\s*$', re.I | re.M)
SCHEDULE = re.compile(r'\bSchedule\s+([A-Za-z0-9-]+)\b')
SENDER = re.compile(r'Only offers from\s+(\S+)\s+count\.', re.I)
DESK = re.compile(r'Write to\s+(\S+)\s+before\s+(\S+)\s+to keep', re.I)
GROUPS = ('agreement', 'price', 'approval', 'followup', 'next')


def when(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError('Timestamp has no offset')
    return result.astimezone(timezone.utc)


def shown(value):
    return value.astimezone(IST).isoformat(timespec='minutes')


def eligible(row, now, effective=False):
    return when(row['at']) <= now and (not effective or when(row['effective']) <= now)


def latest(rows, now, effective=False):
    return max((r for r in rows if eligible(r, now, effective)),
               key=lambda r: (when(r['at']), r['id']), default=None)


def lines(text):
    return {name.strip().lower(): (int(value.replace(',', '')), term.lower())
            for name, value, term in LINE.findall(text)}


def amount(parts, name):
    value, term = parts.get(name, (0, 'year'))
    return value * (12 if term == 'month' else 1) if term in ('month', 'year') else 0


def match(pattern, text):
    found = pattern.search(text)
    if not found:
        raise ValueError('Signed agreement missing required clause')
    return found.groups()


class Engine:
    def __init__(self, tables, indexed=True):
        self.tables, self.indexed = tables, indexed
        self.by_room, self.by_id = defaultdict(list), defaultdict(dict)
        self.by_parent, self.by_file = defaultdict(list), defaultdict(list)
        if indexed:
            for name, rows in tables.items():
                for row in rows:
                    self.by_id[name][(row['org'], row['id'])] = row
                    if 'room' in row:
                        self.by_room[(name, row['org'], row['room'])].append(row)
                    if name == 'documents' and row.get('parent'):
                        self.by_parent[(row['org'], row['room'], row['parent'])].append(row)
                    if name == 'mail':
                        for file_id in row.get('files', []):
                            self.by_file[(row['org'], row['room'], file_id)].append(row)

    def apply_event(self, table, record):
        """Upsert an event by (org,id); a byte-identical replay changes nothing.

        Only lookup buckets touched by this record are refreshed. Existing question
        answers are never cached, so a change is visible on the next read.
        """
        if table not in self.tables or not isinstance(record, dict):
            raise ValueError('Unknown table or malformed event')
        if not {'id', 'org'} <= record.keys() or (table != 'staff' and
                'room' not in record):
            raise ValueError('Event missing identity or room')
        old = self.row(table, record['org'], record['id'])
        if old == record:
            return False
        if old is not None:
            self.tables[table].remove(old)
            if self.indexed:
                self.by_id[table].pop((old['org'], old['id']), None)
                if 'room' in old:
                    self.by_room[(table, old['org'], old['room'])].remove(old)
                if table == 'documents' and old.get('parent'):
                    self.by_parent[(old['org'], old['room'], old['parent'])].remove(old)
                if table == 'mail':
                    for file_id in old.get('files', []):
                        self.by_file[(old['org'], old['room'], file_id)].remove(old)
        self.tables[table].append(record)
        if self.indexed:
            self.by_id[table][(record['org'], record['id'])] = record
            if 'room' in record:
                self.by_room[(table, record['org'], record['room'])].append(record)
            if table == 'documents' and record.get('parent'):
                self.by_parent[(record['org'], record['room'], record['parent'])].append(record)
            if table == 'mail':
                for file_id in record.get('files', []):
                    self.by_file[(record['org'], record['room'], file_id)].append(record)
        return True

    def row(self, name, org, id_):
        if self.indexed:
            return self.by_id[name].get((org, id_))
        return next((r for r in self.tables[name] if r['org'] == org and r['id'] == id_), None)

    def room(self, name, org, room):
        if self.indexed:
            return self.by_room.get((name, org, room), ())
        return [r for r in self.tables[name] if r['org'] == org and r.get('room') == room]

    def children(self, org, room, parent):
        if self.indexed:
            return self.by_parent.get((org, room, parent), ())
        return [r for r in self.room('documents', org, room) if r.get('parent') == parent]

    def attached(self, org, room, file_id):
        if self.indexed:
            return self.by_file.get((org, room, file_id), ())
        return [r for r in self.room('mail', org, room) if file_id in r.get('files', ())]

    def owner_at(self, task, handoffs, clock):
        transfer = latest((h for h in handoffs if h['task'] == task['id']
                           and h['status'] == 'accepted'), clock)
        return (transfer['to'], transfer['id']) if transfer else (task['owner'], None)

    def answer(self, question):
        org, clock = question['org'], when(question['at'])
        denied = {name: None for name in GROUPS}
        task = self.row('tasks', org, question['task'])
        if task is None or not eligible(task, clock):
            return denied
        room = task['room']
        access = latest((r for r in self.room('access', org, room)
                         if r['viewer'] == question['viewer']), clock)
        if access is None or access['state'] != 'grant':
            return denied
        source = self.row('documents', org, task['source'])
        if (source is None or source['room'] != room or source['kind'] != 'agreement'
                or source['status'] != 'signed' or not eligible(source, clock, True)):
            return denied
        text = source['text']
        lot = match(SCHEDULE, text)[0]
        supplier = match(SENDER, text)[0].rstrip('.,')
        desk, cutoff_text = match(DESK, text)
        desk, cutoff = desk.rstrip('.,'), when(cutoff_text)
        selected = {}
        for doc in self.children(org, room, source['id']):
            if (doc['kind'] == 'amendment' and doc['status'] == 'signed'
                    and eligible(doc, clock, True)):
                old = selected.get(doc['series'])
                if old is None or (when(doc['at']), doc['id']) > (when(old['at']), old['id']):
                    selected[doc['series']] = doc
        riders = sorted(selected.values(), key=lambda d: (d['series'], d['id']))
        original = amount(lines(text), 'fleet')
        current = original + sum(amount(lines(d['text']), 'standby vehicles')
                                 - amount(lines(d['text']), 'service credit') for d in riders)
        agreement = dict(source=source['id'], riders=[d['id'] for d in riders], lot=lot,
                         desk=desk, cutoff=shown(cutoff), original=original, current=current)
        offers = []
        for doc in self.children(org, room, source['id']):
            if (doc['kind'] != 'quotation' or doc['status'] != 'issued'
                    or doc.get('lot') != lot or not eligible(doc, clock, True)
                    or (doc.get('access_ends') and clock >= when(doc['access_ends']))):
                continue
            mail = latest((m for m in self.attached(org, room, doc['id'])
                           if m['sender'].lower() == supplier.lower()
                           and m['delivery'] == 'received'), clock)
            if mail:
                offers.append((doc, mail))
        if not offers:
            raise ValueError('No eligible supplier offer for ' + question['id'])
        quote, letter = max(offers, key=lambda pair:
                            (pair[0]['revision'], when(pair[0]['at']), pair[0]['id']))
        costs = lines(quote['text'])
        recurring = amount(costs, 'fleet') + amount(costs, 'dispatch')
        increase = recurring - current
        bps = int((Decimal(10000) * Decimal(increase) / Decimal(current))
                  .quantize(Decimal(1), rounding=ROUND_HALF_UP))
        year_one = recurring + costs.get('mobilisation', (0, 'once'))[0]
        price = dict(quote=quote['id'], letter=letter['id'], annual=recurring,
                     increase=increase, bps=bps, year_one=year_one)
        policy = latest(self.room('policy', org, room), clock)
        if policy is None:
            raise ValueError('No applicable policy for ' + question['id'])
        over_limit = (10000 * increase > policy['max_bps'] * current
                      or year_one > policy['year_one_limit'])
        votes = self.room('signoffs', org, room)
        vp = latest((s for s in votes if s['by'] == policy['vp']
                     and s['quote'] == quote['id']), clock)
        finance = latest((s for s in votes if s['by'] == policy['finance']
                          and s['quote'] == quote['id']), clock)
        instruction = latest((c for c in self.room('chat', org, room)
                              if c['writer'] == policy['vp'] and c['link'] == task['id']), clock)
        paused = bool(instruction and instruction['text'].startswith('Pause supplier contact'))
        cleared = bool(finance and finance['decision'] == 'cleared' and vp and
                       vp['decision'] in (('exception',) if over_limit
                                          else ('approved', 'exception')))
        approval = dict(instruction=instruction['id'] if instruction else None,
                        paused=paused, policy=policy['id'], vp=vp['id'] if vp else None,
                        finance=finance['id'] if finance else None,
                        over_limit=over_limit, cleared=cleared)
        handoffs = self.room('handoffs', org, room)
        owner, handoff = self.owner_at(task, handoffs, clock)
        staff = {r['id']: r for r in self.tables['staff'] if r['org'] == org}
        leads = {r['email'].lower() for r in staff.values() if r['role'] == 'lead'}
        receipt = None
        for mail in self.room('mail', org, room):
            if (mail['delivery'] != 'delivered' or mail['to'].lower() != desk.lower()
                    or not mail['body'].startswith('HOLD ' + lot + ' / ')
                    or not eligible(mail, clock)):
                continue
            delivered = when(mail['at'])
            if not (when(task['at']) <= delivered < cutoff):
                continue
            then_owner, _ = self.owner_at(task, handoffs, delivered)
            senders = set(leads)
            if then_owner in staff:
                senders.add(staff[then_owner]['email'].lower())
            if mail['sender'].lower() in senders:
                if receipt is None or (delivered, mail['id']) < (when(receipt['at']), receipt['id']):
                    receipt = mail
        due = when(task['due'])
        state = ('kept' if when(receipt['at']) <= due else 'late') if receipt else (
            'expired' if clock >= cutoff else 'open' if clock <= due else 'overdue')
        followup = dict(owner=owner, handoff=handoff, due=shown(due),
                        state=state, receipt=receipt['id'] if receipt else None)
        reminder = latest((r for r in self.room('reminders', org, room)
                           if r['task'] == task['id']), clock)
        live = reminder is not None and reminder['status'] == 'open'
        if receipt or clock >= cutoff:
            action = 'closed' if receipt else 'escalate'
            reminder_action = 'cancel' if live else 'none'
            ring = None
        else:
            action = ('pause_contact' if paused else 'review_price' if cleared
                      else 'request_hold')
            ring = shown(due - timedelta(minutes=15))
            reminder_action = ('create' if not live else 'keep' if
                               reminder['owner'] == owner and when(reminder['due']) == when(ring)
                               else 'replace')
        next_ = dict(action=action, reminder=reminder_action, ring=ring,
                     ledger=reminder['id'] if reminder else None)
        return dict(agreement=agreement, price=price, approval=approval,
                    followup=followup, next=next_)
