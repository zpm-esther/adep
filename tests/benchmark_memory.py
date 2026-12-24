"""Optional offline scale check, never operates on the caller's project."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import os

ROOT=Path(__file__).resolve().parents[1]
HOOK=ROOT/'hooks/adep.py'

def main():
    with tempfile.TemporaryDirectory() as temp:
        repo=Path(temp)/'repo'
        repo.mkdir()
        env=dict(os.environ,CLAUDE_CONFIG_DIR=str(Path(temp)/'config'),
                 GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1',PYTHONUTF8='1')
        def call(*args,data=None):
            start=time.perf_counter()
            out=subprocess.run(args,input=data,capture_output=True,cwd=repo,env=env,check=True).stdout.decode()
            print(args[-1],round(time.perf_counter()-start,3),'s',len(out),'chars')
            return out
        call('git','init','-q')
        call(sys.executable,ROOT/'install.py','global')
        call(sys.executable,ROOT/'install.py','repo','.','--init')
        call(sys.executable,HOOK,'memory','init')
        base=repo/'.adep'
        for i in range(500):
            (base/'modules'/f'm{i}.md').write_text(f'Module: m{i}\nDepends: m{i//2}\nmodule-data-{i}\n')
        for i in range(100):
            (base/'archive'/f'batch{i}.md').write_text(''.join(
                f'task-{i:02d}-{j:02d} event-{k} sample result\n' for j in range(100) for k in range(10)))
        (base/'TODO.md').write_bytes(b'X'*1000000)
        (base/'HANDOFF.md').write_bytes(b'Y'*1000000)
        def start():
            s=call(sys.executable,HOOK,'claude','SessionStart',data=json.dumps(
                dict(cwd=str(repo),hook_event_name='SessionStart',session_id='test')).encode())
            assert len(s)<=12000 and 'ADEP S0' in s
        start()
        call(sys.executable,HOOK,'memory','reindex')
        s=call(sys.executable,HOOK,'memory','search','task-99-99 event-9')
        assert 'task-99-99 event-9' in s and len(s)<=6000
        s=call(sys.executable,HOOK,'memory','context','--module','m499')
        assert 'module-data-499' in s and len(s)<=6000
        start()

if __name__=='__main__':
    main()
