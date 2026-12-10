def CONCAT11(a, b): return (a * 256) + (b & 0xff)
def CONCAT12(a, b): return (a * 65536) + (b & 0xffff)
def CONCAT13(a, b): return (a * 16777216) + (b & 0xffffff)
def CONCAT22(a, b): return (a * 65536) + (b & 0xffff)


def loc(h, b):
    return b[0x148 - int(h, 16)]


def build_and_solve():
    text = BODY

    text = re.sub(r'\((?:uint|int|ulonglong|ushort|undefined4|undefined2|undefined1|byte)\)', '', text)
    text = text.replace('._0_2_', '')

    # local_148..local_121 (40 байт входа) -> b[0]..b[39]
    mapping = {f'local_{0x148 - i:x}': f'b[{i}]' for i in range(40)}
    text = re.sub(r'local_[0-9a-f]{3}\b', lambda m: mapping.get(m.group(0), m.group(0)), text)

    text = re.sub(r'\)\s*\n\s*\{', ') {', text)

    def bvar_repl(m):
        expr, const = m.group(1).strip(), m.group(2)
        return f's.add(({expr}) == {const})\nbVar59 = False\n'

    text = re.sub(
        r'bVar59\s*=\s*(.*?)!=\s*(0x[0-9a-fA-F]+);',
        bvar_repl, text, count=1, flags=re.DOTALL,
    )

    pattern = re.compile(r'if\s*\((.*?)!=\s*(0x[0-9a-fA-F]+)\)\s*\{(.*?)\}', re.DOTALL)
    text = pattern.sub(lambda m: f's.add(({m.group(1).strip()}) == {m.group(2)})\n', text)

    text = '\n'.join(line.lstrip() for line in text.splitlines())

    b = [BitVec(f'b{i}', 32) for i in range(40)]
    s = Solver()
    for x in b:
        s.add(x >= 0x20, x <= 0x7e)

    env = {
        'b': b, 's': s,
        'CONCAT11': CONCAT11, 'CONCAT12': CONCAT12,
        'CONCAT13': CONCAT13, 'CONCAT22': CONCAT22,
    }

    exec(compile(text, '<check>', 'exec'), env)

    s.add((loc('12e', b) ^ loc('143', b)) + env['uVar27'] * env['uVar15'] +
          (loc('137', b) ^ loc('12b', b)) + (loc('12f', b) ^ loc('140', b)) +
          (loc('148', b) ^ loc('131', b)) + env['uVar24'] == 0xb1c)
    s.add((loc('12b', b) ^ loc('141', b)) + env['uVar35'] +
          env['uVar11'] * env['uVar45'] == 0x2e0e)
    s.add(env['uVar20'] * env['uVar33'] + env['uVar9'] == 0x3127)

    if s.check() != sat:
        raise SystemExit("unsat")

    m = s.model()
    return ''.join(chr(m[x].as_long()) for x in b)


if __name__ == "__main__":
    print("FLAG:", build_and_solve())
