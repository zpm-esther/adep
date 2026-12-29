"""只读对比指定的 beta.1 原包，不解压、不执行包内代码。"""
import argparse
import json
import hashlib
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parents[1]
BASELINE = 'ca1e39420317c56eeb117e728d297d72cc21cdf32238612fe8b441d53d6164ba'


def verify(archive: Path) -> None:
    if hashlib.sha256(archive.read_bytes()).hexdigest() != BASELINE:
        raise SystemExit('原始 ZIP 摘要不同。请传入未重新打包的 ADEP-v1.8.0-beta.1.zip。')
    identical = roles = 0
    with ZipFile(archive) as old:
        entries = [i for i in old.infolist() if not i.is_dir()]
        for entry in entries:
            name = entry.filename.removeprefix('adep/')
            path = BASE/name
            if not path.is_file():
                raise SystemExit(f'缺少原文件 {name}')
            a, b = old.read(entry), path.read_bytes()
            if a == b:
                identical += 1
            if name=='settings.json':
                before,after=json.loads(a),json.loads(b)
                extra=after['hooks'].pop('UserPromptSubmit',None)
                if after!=before or not extra:
                    raise SystemExit('原 8 类 Hook 发生变化或缺少模式入口')
            if name.startswith(('tests/','.github/','templates/')) or name=='LICENSE':
                if a != b:
                    raise SystemExit(f'原基线文件发生变更 {name}')
            if name.startswith('agents/') or name == 'CLAUDE.md':
                lines = iter(b.splitlines())
                for i,line in enumerate(a.splitlines(),1):
                    if not any(value==line for value in lines):
                        raise SystemExit(f'{name} 原文行未按顺序保留，第 {i} 行')
                if name.startswith('agents/'):
                    roles += 1
                    if a.split(b'---',2)[1] != b.split(b'---',2)[1]:
                        raise SystemExit(f'角色权限头变更 {name}')
        if (BASE/'.adep/docs/test-results-v1.8.0-beta.1.md').read_bytes()!=old.read('adep/TEST-RESULTS.md'):
            raise SystemExit('缺少原测试记录副本')
        print(f'原包 {len(entries)} 个文件路径全部保留，{identical} 个逐字节一致。')
        print(f'全局协议和 {roles} 个角色的原文逐行按序保留。原测试、8 类原事件、模板及角色头保留。')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    verify(parser.parse_args().archive)
