"""Generatore minimo di .kicad_sch: simboli di libreria + stub con etichetta di rete su ogni pin."""
import re, uuid
LIB = '/usr/share/kicad/symbols/'
NS = uuid.UUID('6ba7b810-9dad-11d1-80b4-00c04fd430c8')

class Q(str):
    """Stringa quotata."""

def parse(s):
    stack = [[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', s):
        if m[2] == '(':
            stack.append([])
        elif m[2] == ')':
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(m[3] if m[3] is not None else Q(m[1]))
    return stack[0][0]

def dump(x):
    if isinstance(x, list):
        return '(' + ' '.join(map(dump, x)) + ')'
    return f'"{x}"' if isinstance(x, Q) else x

_cache = {}
def lib_symbol(lib, name):
    if lib not in _cache:
        _cache[lib] = {e[1]: e for e in parse(open(f'{LIB}{lib}.kicad_sym').read()) if isinstance(e, list) and e[0] == 'symbol'}
    s = _cache[lib][name]
    ext = next((e[1] for e in s if e[0] == 'extends'), None)
    if ext:
        props = {e[1]: e for e in s if e[0] == 'property'}
        s = [([e[0], Q(e[1].replace(ext, name, 1)), *e[2:]] if e[0] == 'symbol' else props.get(e[1], e) if e[0] == 'property' else e)
             if isinstance(e, list) else e for e in _cache[lib][ext]]
        have = {e[1] for e in s if e[0] == 'property'}
        s += [e for k, e in props.items() if k not in have]
    return ['symbol', Q(f'{lib}:{name}'), *s[2:]]

class Sch:
    def __init__(self, project, title, rev, comment, paper='A4'):
        self.p, self.libs, self.items, self.n = project, {}, [], 0
        self.uuid = self.uid('root')
        self.head = (f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{self.uuid}") (paper "{paper}") '
                     f'(title_block (title "{title}") (date "2026-12-27") (rev "{rev}") (comment 1 "{comment}"))')

    def uid(self, k):
        return str(uuid.uuid5(NS, f'{self.p}/{k}'))

    def _u(self):
        self.n += 1
        return self.uid(self.n)

    def text(self, x, y, t, size=1.8):
        self.items.append(f'(text "{t}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size})) (justify left bottom)) (uuid "{self._u()}"))')

    def sym(self, libid, ref, value, x, y, nets, rot=0, unit=1, fp='', fields=None, dnp=False, ref_at=(5, -2)):
        x, y = (round(round(v / 1.27) * 1.27, 2) for v in (x, y))
        lib, name = libid.split(':')
        s = self.libs.setdefault(libid, lib_symbol(lib, name))
        pins = []
        for sub in (e for e in s if isinstance(e, list) and e[0] == 'symbol'):
            u = int(sub[1].rsplit('_', 2)[1])
            for p in (e for e in sub if isinstance(e, list) and e[0] == 'pin'):
                at = next(e for e in p if e[0] == 'at')
                num = next(e for e in p if e[0] == 'number')[1]
                if u in (0, unit):
                    pins.append((num, float(at[1]), float(at[2]), int(float(at[3]))))
        assert {p[0] for p in pins} == set(nets), (ref, {p[0] for p in pins}, set(nets))
        hide = libid.startswith('power:')
        props = [('Reference', ref, hide, *ref_at), ('Value', value, False, ref_at[0], ref_at[1] + 2.2), ('Footprint', fp, True, 0, 0),
                 ('Datasheet', '', True, 0, 0), ('Description', '', True, 0, 0)] + [(k, v, True, 0, 0) for k, v in (fields or {}).items()]
        o = (f'(symbol (lib_id "{libid}") (at {x} {y} {rot}) (unit {unit}) (exclude_from_sim no) (in_bom {"no" if hide else "yes"}) (on_board yes) '
             f'(dnp {"yes" if dnp else "no"}) (uuid "{self.uid(ref + "/" + str(unit))}")')
        for k, v, h, dx, dy in props:
            o += (f' (property "{k}" "{v}" (at {x + dx} {y + dy} {rot % 180}) (effects (font (size 1.27 1.27)) (justify left){" (hide yes)" if h else ""}))')
        o += ''.join(f' (pin "{p[0]}" (uuid "{self._u()}"))' for p in pins)
        o += f' (instances (project "{self.p}" (path "/{self.uuid}" (reference "{ref}") (unit {unit})))))'
        self.items.append(o)
        for num, px, py, a in pins:
            for _ in range(rot // 90):
                px, py = -py, px
            d = (a + rot + 180) % 360
            X, Y = round(x + px, 2), round(y - py, 2)
            if nets[num] is None:
                self.items.append(f'(no_connect (at {X} {Y}) (uuid "{self._u()}"))')
                continue
            dx, dy = {0: (2.54, 0), 180: (-2.54, 0), 90: (0, -2.54), 270: (0, 2.54)}[d]
            X2, Y2 = round(X + dx, 2), round(Y + dy, 2)
            self.items.append(f'(wire (pts (xy {X} {Y}) (xy {X2} {Y2})) (stroke (width 0) (type default)) (uuid "{self._u()}"))')
            j = 'right' if d in (180, 270) else 'left'
            self.items.append(f'(label "{nets[num]}" (at {X2} {Y2} {d % 180}) (effects (font (size 1.27 1.27)) (justify {j} bottom)) (uuid "{self._u()}"))')

    def save(self, path):
        open(path, 'w').write('\n'.join([self.head, '(lib_symbols ' + '\n'.join(map(dump, self.libs.values())) + ')',
                                         *self.items, '(sheet_instances (path "/" (page "1")))', ')']) + '\n')
