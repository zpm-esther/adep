"""Check an extracted v1.8.0-beta.4 tree against this release, without executing its code."""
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
    for p in paths:
        if not (root/p).is_file():
            raise ValueError(f'Missing {p}')
        if p in roles or p.name=='settings.json':
            if content(root/p)!=content(base/p):
                raise ValueError(f'Changed {p}')
        if p.name.startswith('test_') and p.suffix=='.py':
            for method in methods(base/p):
                if method.replace('test_two_each_after_three_changes','test_zero_each_after_three_changes') not in methods(root/p):
                    raise ValueError(f'Missing {p} {method}')
    lines=iter(content(root/'CLAUDE.md').decode().splitlines())
    for line in content(base/'CLAUDE.md').decode().splitlines():
        line=line.replace('# ADEP v1.8 —','# ADEP v1.9.0-beta.2 —').replace('# ADEP v1.9.0-beta.1 —','# ADEP v1.9.0-beta.2 —').replace('下一条普通输入默认恢复 FULL','下一条普通输入恢复会话默认模式（通常 FULL）')
        line=line.replace('# ADEP v1.9.0-beta.2 —','# ADEP v1.9.0-beta.3 —')
        if not any(v==line for v in lines):
            raise ValueError('Missing rule '+line[:80])
    print(len(paths),'original paths, 54 roles, original test names and rule order OK')

if __name__=='__main__':
    verify(Path(sys.argv[1]).resolve())
