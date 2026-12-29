"""Source identity and worktree-local delivery lifecycle. No client dependency."""
import hashlib
import os
import time


def source_snapshot(root, git):
    """Fingerprint tracked files, index and untracked nonignored source without writing Git objects."""
    h = hashlib.sha256()
    def add(b):
        h.update(len(b).to_bytes(8, 'big'))
        h.update(b)
    paths = ('--', '.', ':(exclude).adep/**')
    add(git(root,'ls-files','--stage','-z',*paths))
    # ADEP docs used to live at the root. Keep their staged and working content
    # covered after relocation without changing any existing no-docs snapshot.
    docs=('--','.adep/docs')
    staged_docs=git(root,'ls-files','--stage','-z',*docs)
    if staged_docs:
        add(staged_docs)
    # The index already identifies clean blobs. Hash local differences only.
    names = git(root,'diff','--no-ext-diff','--name-only','-z',*paths)
    names += git(root,'ls-files','--others','--exclude-standard','-z',*paths)
    if staged_docs or (root/'.adep/docs').exists():
        names+=git(root,'diff','--no-ext-diff','--name-only','-z',*docs)
        names+=git(root,'ls-files','--others','--exclude-standard','-z',*docs)
    for name in sorted(set(names.split(b'\0'))-{b''}):
        add(name)
        p=root/os.fsdecode(name)
        if p.is_symlink():
            add(b'L'+os.fsencode(os.readlink(p)))
        elif p.is_file():
            add(b'F'+str(p.stat().st_mode & 0o111).encode())
            content=hashlib.sha256()
            with p.open('rb') as f:
                for part in iter(lambda:f.read(262144),b''):
                    content.update(part)
            add(content.digest())
        elif p.is_dir():
            top=os.fsdecode(git(p,'rev-parse','--show-toplevel').strip())
            if os.path.samefile(top,p):
                add(git(p,'rev-parse','HEAD'))
                add(source_snapshot(p,git).encode())
            else:
                add(b'directory')
        else:
            add(b'missing')
    return h.hexdigest()


def invalidate_tasks(current, force=False):
    for task in current['tasks'].values():
        if not force and task.get('status') not in ('accepted','ready_for_review'):
            continue
        task['attempt']=str(int(task.get('attempt','1'))+1)
        if task.get('status') in ('accepted','ready_for_review'):
            task['status']='in_progress'
            for k in ('validation','remaining','result'):
                task.pop(k,None)



def record_transition(current, before, action):
    now=int(time.time())
    metrics=current.setdefault('metrics',{})
    if action=='reset':
        metrics.clear()
        return
    if current['stage']!=before['stage']:
        if type(metrics.get('entered')) is int:
            elapsed=metrics.setdefault('elapsed_seconds',{})
            stage=before['stage']
            elapsed[stage]=elapsed.get(stage,0)+max(0,now-metrics['entered'])
        metrics['entered']=now
    metrics.setdefault('entered',now)
    if action in ('reopen','task','claim'):
        metrics[action]=metrics.get(action,0)+1
