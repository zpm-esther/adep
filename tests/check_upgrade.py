"""Check an extracted v1.8.0-beta.4 or v1.9 beta tree against this release, without executing its code."""
import ast
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[1]

def methods(path):
    return {n.name for n in ast.walk(ast.parse(path.read_text(encoding='utf-8-sig')))
            if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}

def verify(base):
    def content(p):
        return p.read_bytes().replace(b'\r\n',b'\n')
    paths=[p.relative_to(base) for p in base.rglob('*') if p.is_file()
           and not {'.git','__pycache__'}.intersection(p.relative_to(base).parts)]
    roles=[p for p in paths if p.parts[0]=='agents']
    if len(roles)!=54:
        raise ValueError('Expected 54 roles')
    old3=content(base/'CLAUDE.md').startswith(b'# ADEP v1.9.0-beta.3 ')
    for p in paths:
        target=root/p
        if p.parts[0]=='docs':
            target=root/'.adep'/p
        elif p.as_posix()=='TEST-RESULTS.md':
            target=root/'.adep/docs/TEST-RESULTS.md'
        if not target.is_file():
            raise ValueError(f'Missing {p}')
        if p in roles or p.name=='settings.json':
            if content(root/p)!=content(base/p):
                raise ValueError(f'Changed {p}')
        if p.name.startswith('test_') and p.suffix=='.py':
            if old3:
                original=content(base/p)
                for old,new in [(b'.git/adep/memory-v1.sqlite',b'.adep/runtime/memory-v2.sqlite'),
                                (b'.git/adep',b'.adep/runtime'),(b"'docs/team.zh-CN.md'",b"'.adep/docs/team.zh-CN.md'")]:
                    original=original.replace(old,new)
                if original!=content(target):
                    raise ValueError(f'Original test changed beyond relocated paths: {p}')
            for method in methods(base/p):
                if method.replace('test_two_each_after_three_changes','test_zero_each_after_three_changes') not in methods(root/p):
                    raise ValueError(f'Missing {p} {method}')
    lines=iter(content(root/'CLAUDE.md').decode().splitlines())
    for line in content(base/'CLAUDE.md').decode().splitlines():
        line=line.replace('# ADEP v1.8 —','# ADEP v1.9.0-beta.2 —').replace('# ADEP v1.9.0-beta.1 —','# ADEP v1.9.0-beta.2 —').replace('下一条普通输入默认恢复 FULL','下一条普通输入恢复会话默认模式（通常 FULL）')
        line=line.replace('# ADEP v1.9.0-beta.2 —','# ADEP v1.9.0-beta.3 —')
        line=line.replace('# ADEP v1.9.0-beta.3 —','# ADEP v1.9.0-beta.4 —').replace('`docs/', '`.adep/docs/')
        if not any(v==line for v in lines):
            raise ValueError('Missing rule '+line[:80])
    if old3:
        full=content(root/'CLAUDE.md').decode()
        compact=content(root/'templates/compact.md').decode()
        for line in content(base/'templates/compact.md').decode().splitlines()[1:]:
            if line and line not in full and line not in compact:
                raise ValueError('Missing compact rule '+line[:80])
        for p,q in [('TEST-RESULTS.md','test-results-v1.9.0-beta.3.md'),
                    ('.adep/TODO.md','history/beta3-1.9-TODO.md'),
                    ('.adep/HANDOFF.md','history/beta3-1.9-HANDOFF.md')]:
            if content(base/p)!=content(root/'.adep/docs'/q):
                raise ValueError('Previous record changed '+p)
    print(len(paths),'original paths including relocations, 54 roles, test names and rule order OK')

if __name__=='__main__':
    verify(Path(sys.argv[1]).resolve())
