"""표준국어대사전 XML → 꼬들링(꼬들 자모 분해) 단어 목록, 뜻풀이 포함
길이별 TSV 파일로 나눠 쓴다: kordling/len02.tsv ... len12.tsv, len13plus.tsv
"""
import glob, math, os, re, sys
from lxml import etree
from wordfreq import get_frequency_dict
from kordle_jamo import decompose

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
freq = get_frequency_dict('ko')
clean = re.compile(r'[\^\-\s0-9]')
ws = re.compile(r'\s+')

COLS = ['kordle', 'len', 'word', 'headword', 'target_code', 'word_unit', 'word_type',
        'pos', 'cats', 'zipf', 'definitions']
files = {}
def out(L):
    key = f'len{L:02d}' if L <= 12 else 'len13plus'
    if key not in files:
        f = open(f'{outdir}/{key}.tsv', 'w', encoding='utf-8')
        f.write('\t'.join(COLS) + '\n')
        files[key] = f
    return files[key]

n = 0
for path in sorted(glob.glob(f'{src}/*.xml')):
    for _, item in etree.iterparse(path, tag='item', huge_tree=True):
        wi = item.find('word_info')
        code = item.findtext('target_code') or ''
        if wi is not None:
            raw = (wi.findtext('word') or '').strip()
            word = clean.sub('', raw)
            j = decompose(word) if word else None
            if j:
                poses, cats, defs = [], [], []
                for pi in wi.findall('pos_info'):
                    p = pi.findtext('pos') or ''
                    if p not in poses: poses.append(p)
                    for si in pi.iter('sense_info'):
                        for c in si.iter('cat'):
                            if c.text and c.text != '없음' and c.text not in cats: cats.append(c.text)
                        d = ws.sub(' ', si.findtext('definition') or '').strip()
                        if d: defs.append(d)
                f = freq.get(word, 0)
                z = f'{math.log10(f) + 9:.2f}' if f > 0 else '0'
                row = [j, str(len(j)), word, raw, code, wi.findtext('word_unit') or '',
                       wi.findtext('word_type') or '', '|'.join(poses), '|'.join(cats), z,
                       ' ⁂ '.join(f'{i}. {d}' for i, d in enumerate(defs, 1))]
                out(len(j)).write('\t'.join(x.replace('\t', ' ') for x in row) + '\n')
                n += 1
        item.clear()
        while item.getprevious() is not None:
            del item.getparent()[0]
for f in files.values(): f.close()
print('행 수', n)
