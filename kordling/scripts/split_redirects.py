"""뜻풀이가 모두 '→ 바른말' 안내뿐인 표제어(표준어가 아닌 말)를 길이별 파일에서 빼서 redirects.tsv로 옮긴다."""
import glob, re, sys

d = sys.argv[1] if len(sys.argv) > 1 else 'kordling'
tag = re.compile(r'<[^>]+>[^<]*</[^>]+>|<[^>]+>')
moved = []
header = None
for path in sorted(glob.glob(f'{d}/len*.tsv')):
    rows = [l.rstrip('\n').split('\t') for l in open(path, encoding='utf-8')]
    header, body = rows[0], rows[1:]
    di = header.index('definitions')
    keep = []
    for r in body:
        senses = [s.split('. ', 1)[-1].strip() for s in r[di].split(' ⁂ ')] if r[di] else []
        if senses and all(s.startswith('→') for s in senses):
            targets = []
            for s in senses:
                t = tag.sub('', s[1:]).strip().rstrip('.')
                t = re.sub(r'[0-9_\^\-]', '', t)
                if t and t not in targets: targets.append(t)
            moved.append(r + ['|'.join(targets)])
        else:
            keep.append(r)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join('\t'.join(r) for r in [header] + keep) + '\n')
with open(f'{d}/redirects.tsv', 'w', encoding='utf-8') as f:
    rows = [header + ['target']] + sorted(moved, key=lambda r: (int(r[1]), r[0]))
    f.write('\n'.join('\t'.join(r) for r in rows) + '\n')
print('옮긴 표제어', len(moved))
