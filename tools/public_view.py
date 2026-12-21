"""Public view of the family graph. Never copy research notes to the page."""
import re
import json


def compact(people):
    # Project each ordered row onto a common width, keeping >= 1 unit between centres.
    rows = {}
    for p in people.values():
        rows.setdefault(p[0], []).append(p)
    limit = max(len(row) for row in rows.values()) - 1
    extent = max(p[1] for p in people.values())
    if not extent or extent <= limit:
        return
    for row in rows.values():
        row.sort(key=lambda p: p[1])
        # Isotonic least squares on offsets from a densely packed row.
        blocks = []
        for i, p in enumerate(row):
            blocks.append((p[1] * limit / extent - i, 1))
            while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
                a, n = blocks.pop()
                b, m = blocks.pop()
                blocks.append(((a*n + b*m)/(n+m), n+m))
        offsets = [min(limit+1-len(row), max(0, x)) for x,n in blocks for _ in range(n)]
        for i, p in enumerate(row):
            p[1] = round(i+offsets[i], 3)


def edition(base, sources, bios, first, root):
    people = base['P']
    compact(people)
    # Retain alternative readings in the research tables, not as exact dates.
    corrections = {
        'ESK': ('крещ. 08.10.1699', None),
        'JSM': ('крещ. 04.06.1718 – 20.07.1720', 'Антогине'),
        'KMS': ('крещ. 02.1794', None),
        'OMS': ('12.09.1788 –', None),
        'FAS': (None, 'Савечаны'),
        'OSA': (None, 'род. в Антогинелях'),
        'PMM': ('1904 или 1905 – июнь 1982', None),
        'EBF': ('1915 – 10.07.2015', None),
        'IKR': (None, 'первый муж Екатерины'),
        'ANA': (None, 'Москва · родство не установлено'),
        'IGO': (None, 'Чита · родство не установлено'),
    }
    for pid in 'MSK RSK DAS TSK VDS VCS JDS VKS SES FMD'.split():
        corrections[pid] = ('крещ. ' + people[pid][3][2].split(' –')[0].strip() +
                            (' – ' + people[pid][3][2].split(' – ')[1] if ' – ' in people[pid][3][2] else ''), None)
    for pid, (dates, note) in corrections.items():
        lines = people[pid][3]
        if dates is not None:
            lines[2] = dates
        if note is not None:
            lines[3] = note
    for pid, p in people.items():
        lines = p[3]
        if re.search(r'19[2-9]\d|20\d\d', lines[2]) and not re.search(r'–\s*\S', lines[2]):
            lines[2] = re.sub(r'\d\d\.\d\d\.(\d{4})', r'\1', lines[2])
        if 'год ?' in lines[2]:
            lines[2] = ''
    for link in base['C']:
        if link[0] == 'OSA' and 'OSO' in link[2]:
            link[3] = 'prob'
    # Only public captions and approved local copies are passed to the renderer.
    labels = {}
    for kind, ids in [
        ('Метрическая книга', 'PSK JIB ESK JSK KSZ MSK JSM RSK JS2 RSG TSK TCH AAS BOF ADS ANL ALA LDS AGN OMS VKS KMS DAS VDS VCS JDS FMD SES FAS ANT FPT OSA AN2 KZA KZE ELS AMK PUK MMK IGA ANA SNL MSL EP1 NAP AAP YDP ETP AYP PYP OYP AKP MYP AUR MKI JGD BSK MSK2 DSP EDP SDP PVK EPZ PPK NPK OPK ZPK SPK FGN VPK TPK VNK ANE FJK UMM UAN UAT UZO URI UPA UAL JMI JTE'),
        ('Наградные документы', 'OSO'),
        ('Свидетельство о рождении Ираиды', 'RAI ELN ALB'),
    ]:
        for pid in ids.split():
            labels[pid] = kind
    public = {}
    for pid in people:
        status = sources.get(pid, {}).get('conf', 'fam')
        assert status in ('doc', 'prob', 'ind', 'fam')
        public[pid] = {'conf':status, 'label':labels.get(pid, '')}
    approved = json.loads((root / 'data' / 'documents.json').read_text(encoding="utf-8"))
    for doc in approved:
        path, caption = doc['scan'], doc['caption']
        if not re.fullmatch(r'img/(?:first|documents)/[A-Za-z0-9_-]+[.](?:jpg|jpeg|webp|png)', path) or not (root/path).is_file():
            raise ValueError('Missing or invalid local scan')
        if not caption.strip() or re.search(r'https?://|www[.]|ф[.]\s*\d|оп[.]\s*\d|<',caption,re.I):
            raise ValueError('Invalid scan caption')
        for pid in set(doc['people']):
            public[pid].setdefault('scans',[]).append({'scan':path,'caption':caption})
    for k in bios:
        if k not in people or re.search(r'https?://|www\.|ф\.\s*\d|оп\.\s*\d|<', bios[k], re.I):
            raise ValueError('Check public biography: ' + k)
    return public
