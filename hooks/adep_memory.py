"""Bounded project views. Markdown remains authoritative, SQLite is disposable."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
try:
    import sqlite3
except ImportError:
    sqlite3=None
import itertools
from contextlib import closing

TOP = ('INDEX.md','PROJECT.md','CONSTRAINTS.md','TODO.md','HANDOFF.md','TODO-FIN.md')
GROUPS = ('modules','flows','contracts','decisions','architecture','tasks','plans','reviews','evidence','archive')
DEFAULTS = {'INDEX.md': '# 项目导航\n\n项目概览见 [PROJECT](PROJECT.md)，长期约束见 [CONSTRAINTS](CONSTRAINTS.md)。\n按模块查询 memory context --module 名称，历史用 memory search 关键词。\n',
            'PROJECT.md':'# 项目概览\n\n记录系统边界、核心流程及模块入口。由 Leader 核对实际源码后填写。\n',
            'CONSTRAINTS.md':'# 长期约束\n\n仅记录经核实的用户约定，附来源、范围和日期。 supersedes 用于标明替代关系。\n'}
ROUTES={'backend':'contracts modules flows','frontend':'contracts modules reviews',
        'architect':'architecture decisions flows contracts','tester':'tasks evidence reviews',
        'qa':'evidence tasks reviews','reviewer':'reviews decisions contracts',
        'database':'contracts architecture modules','leader':'flows architecture modules'}
LIMITS={'TODO.md':6000,'HANDOFF.md':8000,'TODO-FIN.md':6000}
BEGIN='<!-- ADEP-ARCHIVE-BEGIN -->'
END='<!-- ADEP-ARCHIVE-END -->'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def safe(base, name):
    p=base
    parts=Path(name).parts
    if not parts or Path(name).anchor or '..' in parts or any(':' in x for x in parts):
        raise ValueError('无效知识路径')
    for part in parts:
        p=p/part
        if p.is_symlink() or (p.exists() and getattr(p.lstat(),'st_file_attributes',0)&0x400):
            raise ValueError('知识路径不能使用链接或重解析点：'+str(p))
    return p


def clip(text, limit):
    marker='\n[已截断，按来源分页核对原文]'
    return text if len(text)<=limit else text[:max(0,limit-len(marker))]+marker[:limit]


def emit(text,limit):
    tail=f'\n[字符预算 {limit}，含提示，不等同于 Token 数]'
    print(clip(text,limit-len(tail)-1)+tail)


def head(p,n):
    with p.open(encoding='utf-8-sig',errors='replace') as f:
        return clip(f.read(n+1),n)


def overview(base):
    items=[]
    for n,limit in [('CONSTRAINTS.md',1000),('INDEX.md',400),('PROJECT.md',500)]:
        p=safe(base,n)
        if p.is_file():
            items.append(n+'\n'+head(p,limit))
    return '\n'.join(items)


def init(base):
    for name,body in DEFAULTS.items():
        p=safe(base,name)
        if not p.exists():
            with p.open('x',encoding='utf8',newline='') as f:
                f.write(body)
    for group in GROUPS:
        safe(base,group).mkdir(exist_ok=True)


def immutable(path,raw,write):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        write(path,raw)
    if path.read_bytes()!=raw:
        raise ValueError('归档校验失败，保留原文：'+str(path))


def archive(base,private,current,write,validate,apply=True):
    """Copy before rotation. Only explicitly delimited history is movable."""
    safe(private.parent,private.name)
    files={}
    for name in LIMITS:
        p=safe(base,name)
        if p.exists():
            files[name]=p.read_bytes()
    state=json.dumps(current,ensure_ascii=False,sort_keys=True,indent=2).encode()
    key=sha(json.dumps({n:sha(v) for n,v in files.items()},sort_keys=True).encode())
    changes={}
    for name,raw in files.items():
        text=raw.decode('utf8')
        if BEGIN not in text and END not in text:
            continue
        if text.count(BEGIN)!=1 or text.count(END)!=1 or text.index(BEGIN)>text.index(END):
            raise ValueError('归档边界异常，保留原文。')
        left,rest=text.split(BEGIN)
        body,right=rest.split(END)
        if any(line.lstrip().startswith(('```','~~~')) for line in left.splitlines()+body.splitlines()):
            # Only reject an open fence at a boundary. Complete preceding examples are safe.
            fence=None
            for line in left.splitlines():
                match=re.match(r'^ {0,3}(`{3,}|~{3,})',line)
                if fence and re.fullmatch(r' {0,3}'+re.escape(fence)+fence[0]+r'*[ \t]*',line):
                    fence=None
                elif not fence and match:
                    fence=match[1]
            if fence or re.search(r'(?m)^ *(?:```|~~~)',body):
                raise ValueError('归档标记不能位于代码示例或跨越代码块。')
        if not body.strip() or re.search(r'(?m)^\s*[-*] \[[ ~]\]|^## |ADEP-NOTES|代码快照 SHA256:',body):
            raise ValueError('归档区含未完成任务、章节或受管字段，请手动核实。')
        if any(x.strip() for x in (left.split('\n')[-1],right.split('\n')[0])):
            raise ValueError('归档标记须独占一行。')
        target=f'archive/{key[:2]}/{key}/{name}'
        changes[name]=(left+'[历史原文]('+target+')'+right).encode()
    if changes:
        validate(*(changes.get(n,files.get(n,b'')).decode('utf-8-sig') for n in TOP[3:5]))
    if not apply:
        return '原文快照 '+', '.join(files)+'。归档区轮换 '+(', '.join(changes) or '无')+'。本地状态独立保存。'
    attr=safe(base,'archive/.gitattributes')
    if not attr.exists():
        immutable(attr,b'* -text\n',write)
    immutable(safe(private,'history/'+sha(state)+'.json'),state,write)
    folder='archive/'+key[:2]+'/'+key+'/'
    # Reuse the same ID if nothing changed. A changed document must never overwrite a snapshot.
    for name,raw in files.items():
        immutable(safe(base,folder+name),raw,write)
    manifest={n:sha(v) for n,v in files.items()}
    immutable(safe(base,folder+'manifest.json'),json.dumps(manifest,sort_keys=True).encode(),write)
    # Managed history view keeps one reference. The content-addressed directories are the full index.
    latest='TODO-FIN.md'
    managed=b'<!-- ADEP-GENERATED-HISTORY -->'
    previous=files.get(latest,b'').replace(b'\r\n',b'\n')
    expected=managed+b'\n# TODO-FIN\n\n'+'[最近一次交接，完整历史用 memory search 检索]('.encode()
    if latest not in files or re.fullmatch(re.escape(expected)+rb'archive/[a-f0-9]{2}/[a-f0-9]{64}/TODO.md\)\n',previous):
        if 'TODO.md' in files:
            changes[latest]=expected+(folder+'TODO.md)\n').encode()
            if b'\r\n' in files.get(latest,b''):
                changes[latest]=changes[latest].replace(b'\n',b'\r\n')
    written=[]
    try:
        for name,raw in files.items():
            if safe(base,name).read_bytes()!=raw:
                raise ValueError('归档期间原件已变化，请重新核实。')
        for name,data in changes.items():
            p=safe(base,name)
            if (p.read_bytes() if p.exists() else None)!=files.get(name):
                raise ValueError('文件变化，停止轮换。')
            write(p,data)
            written.append(name)
    except Exception:
        for n in reversed(written):
            if safe(base,n).read_bytes()==changes[n]:
                if n in files:
                    write(base/n,files[n])
                else:
                    (base/n).unlink()
        raise
    return '历史原文 .adep/'+folder+'；状态仅在 Git 本地元数据中。'


def sources(base):
    for n in TOP:
        p=safe(base,n)
        if p.is_file():
            yield n,p
    for group in GROUPS:
        folder=safe(base,group)
        if not folder.is_dir():
            continue
        for root,dirs,files in os.walk(folder,followlinks=False):
            for d in dirs:
                safe(base,(Path(root)/d).relative_to(base))
            for f in files:
                if f.lower().endswith(('.md','.txt')):
                    n=(Path(root)/f).relative_to(base).as_posix()
                    p=safe(base,n)
                    if p.is_file():
                        yield n,p


def signature(p):
    s=p.stat()
    return f'{s.st_size}:{s.st_mtime_ns}:{s.st_ctime_ns}:{s.st_ino}'


def refresh(db,base,force):
    with db:
        if force:
            db.executescript('DROP TABLE IF EXISTS docs; DROP TABLE IF EXISTS chunks;')
        db.execute('CREATE TABLE IF NOT EXISTS docs(path TEXT PRIMARY KEY, sig TEXT, meta TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS chunks(path TEXT, pos INTEGER, body TEXT, PRIMARY KEY(path,pos))')
        old=dict(db.execute('SELECT path,sig FROM docs'))
        for n,p in sources(base):
            sig=signature(p)
            if old.pop(n,None)==sig:
                continue
            meta={}
            for k,v in re.findall(r'(?mi)^(Module|Depends|Role|Decision|Supersedes|Valid-Until|Source|Constraint):[ \t]*(.+)$',head(p,2048)):
                meta[k.lower()]=v.strip()
            db.execute('DELETE FROM chunks WHERE path=?',(n,))
            with p.open(encoding='utf-8-sig',errors='replace') as f:
                pos=0
                while True:
                    body=f.read(1800)
                    if not body:
                        break
                    db.execute('INSERT INTO chunks VALUES(?,?,?)',(n,pos,body))
                    pos+=len(body)
            if signature(p)!=sig:
                raise ValueError('索引期间原文变化，重试。')
            db.execute('INSERT OR REPLACE INTO docs VALUES(?,?,?)',(n,sig,json.dumps(meta)))
        for n in old:
            for table in ('docs','chunks'):
                db.execute('DELETE FROM '+table+' WHERE path=?',(n,))


def query(db,args):
    from datetime import date
    import heapq
    scope={args.module} if args.module else set()
    docs={}
    graph={}
    keys={}
    conflicts=[]
    replaced=set()
    for n,meta in db.execute('SELECT path,meta FROM docs ORDER BY path'):
        m=json.loads(meta)
        mod=m.get('module',Path(n).stem if n.startswith('modules/') else '')
        docs[n]=(mod,m)
        if n.startswith('archive/'):
            continue
        if mod:
            graph.setdefault(mod,set()).update(x.strip() for x in m.get('depends','').split(',') if x.strip())
        for kind in ('decision','constraint'):
            if kind in m:
                keys.setdefault((kind,m[kind]),[]).append(n)
        if 'supersedes' in m:
            replaced.update(v.strip() for v in m['supersedes'].split(','))
        if 'valid-until' in m and m['valid-until']<date.today().isoformat():
            conflicts.append('过期需复核 '+n)
    for k,paths in keys.items():
        if len(paths)>1:
            conflicts.append('重复 ID 需核对 '+' '.join(paths))
    if args.action=='audit' and not scope:
        scope.update(graph)
    if args.module and args.module not in graph:
        conflicts.append('未登记模块 '+args.module)
    todo=list(scope)
    while todo:
        mod=todo.pop()
        for dep in graph.get(mod,()):
            if dep not in scope:
                scope.add(dep)
                todo.append(dep)
            if dep not in graph:
                conflicts.append('缺少模块 '+dep)
    if args.action=='audit':
        conflicts=sorted(set(conflicts))
        return ('共 '+str(len(conflicts))+' 项，--offset 按条分页。\n'+'\n'.join(conflicts[args.offset:args.offset+args.limit])) if conflicts else '未发现重复 ID、声明过期或缺失依赖。语义仍需核实。'
    preferred=ROUTES.get(args.role.removeprefix('adep-'),'').split()
    def matches():
        previous=''
        last=None
        term=args.term.casefold()
        if args.action=='context':
            selected=[n for n,(mod,m) in docs.items() if not n.startswith('archive/') and n not in TOP[:3]
                      and (not scope or mod in scope or n in TOP)]
            rows=itertools.chain.from_iterable(db.execute('SELECT path,pos,body FROM chunks WHERE path=? ORDER BY pos',(p,)) for p in selected)
        else:
            rows=db.execute('SELECT path,pos,body FROM chunks ORDER BY path,pos')
        for n,pos,body in rows:
            mod,m=docs[n]
            group=n.split('/')[0]
            prefix=previous[-len(term)+1:] if last==n and len(term)>1 else ''
            previous,last=body,n
            if args.action=='context' and (group=='archive' or n in TOP[:3]):
                continue
            if scope and mod not in scope and n not in TOP:
                continue
            value=prefix+body
            at=value.casefold().find(term)
            if term and at<0 and term not in n.casefold():
                continue
            superseded=any(m.get(k) in replaced for k in ('decision','constraint'))
            if superseded and args.action=='context':
                continue
            role=args.role.removeprefix('adep-')
            rank=(group=='archive',superseded,pos>0,role not in m.get('role','').split(','),
                  group not in preferred,mod!=args.module,pos,n)
            start=max(0,at-90)
            label='[已替代] ' if superseded else ''
            yield rank,n,pos,label+f'{n} @{pos-len(prefix)+start}\n'+value[start:start+380]
    rows=heapq.nsmallest(args.offset+args.limit+1,matches())[args.offset:]
    out=[f'模块范围 {clip(", ".join(sorted(scope)),360) or "全部"}，风险提示 {len(conflicts)} 项。']
    if conflicts:
        out.append(clip('\n'.join(conflicts[:3]),350))
    out.extend(row[-1] for row in rows[:args.limit])
    if len(rows)>args.limit:
        out.append('--offset '+str(args.offset+args.limit)+' 继续')
    if not rows:
        out.append('无匹配，核对原文、模块声明或扩大检索范围。')
    return '\n'.join(out)


def cli(root,private,argv,state,write,validate):
    parser=argparse.ArgumentParser(prog='adep.py memory')
    parser.add_argument('action',choices=['init','context','search','page','tasks','audit','reindex','preview','stats','verify'])
    parser.add_argument('term',nargs='?',default='')
    parser.add_argument('--module',default='')
    parser.add_argument('--role',default='leader')
    parser.add_argument('--limit',type=int,default=8)
    parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--budget',type=int,default=6000)
    a=parser.parse_args(argv)
    if not (256<=a.budget<=12500 and 1<=a.limit<=50 and 0<=a.offset and len(a.term)<=512):
        raise ValueError('预算 256–12500 字符，每页 1–50 条，偏移非负。')
    if private.is_symlink() or getattr(private.lstat(),'st_file_attributes',0)&0x400:
        raise ValueError('私有目录不能为链接。')
    base=safe(root,'.adep')
    if not base.is_dir():
        raise ValueError('先初始化项目。')
    if a.action=='init':
        init(base)
        return emit('项目知识目录就绪，已有文档保持原样。',a.budget)
    if a.action=='verify':
        count=0
        for manifest in safe(base,'archive').glob('*/*/manifest.json'):
            name=manifest.relative_to(base)
            if not re.fullmatch(r'archive/[a-f0-9]{2}/[a-f0-9]{64}/manifest.json',name.as_posix()):
                continue
            items=json.loads(safe(base,name).read_bytes())
            if not isinstance(items,dict) or set(items)-set(LIMITS) or sha(json.dumps(items,sort_keys=True).encode())!=manifest.parent.name:
                raise ValueError('归档清单异常：'+str(name))
            for n,expected in items.items():
                raw=safe(base,name.parent/n).read_bytes()
                if sha(raw)!=expected:
                    raise ValueError('归档字节与清单不一致，请核对 Git 换行和原件：'+str(name.parent/n))
            count+=1
        return emit(f'已核对 {count} 份现存归档清单。',a.budget)
    if a.action=='preview':
        return emit(archive(base,private,state,write,validate,False),a.budget)
    if a.action=='tasks' and a.term:
        item=state.get('tasks',{}).get(a.term)
        if item is None:
            raise ValueError('任务不存在。')
        body=json.dumps(item,ensure_ascii=False,indent=2)
        size=a.budget-100
        end=a.offset+size
        return emit(body[a.offset:end]+(f'\n下一页 --offset {end}' if len(body)>end else ''),a.budget)
    if a.action=='tasks':
        if a.offset>len(state.get('tasks',{})):
            raise ValueError('超出当前任务总数。')
        items=state.get('tasks',{})
        lines=[f"阶段 {state.get('stage')}  共 {len(items)} 项  leader={state.get('leader','')}"]
        for k in itertools.islice(items,a.offset,a.offset+a.limit):
            lines.append(clip(k,100)+' '+clip(json.dumps(items[k],ensure_ascii=False),480))
        lines.insert(1,f'从第 {a.offset} 项起，截断时用 --limit 1 或 tasks ID 查看。')
        return emit('\n'.join(lines),a.budget)
    if a.action=='page':
        name=a.term
        if name not in TOP and (name.split('/')[0] not in GROUPS or not name.endswith(('.md','.txt'))):
            raise ValueError('仅支持知识目录内的文本原文。')
        p=safe(base,name)
        if not p.is_file():
            raise ValueError('原文不存在。')
        with p.open(encoding='utf-8-sig',errors='replace') as f:
            left=a.offset
            while left:
                chunk=f.read(min(65536,left))
                if not chunk:
                    break
                left-=len(chunk)
            size=a.budget-100
            data=f.read(size+1)
            return emit(data[:size]+(f'\n下一页 --offset {a.offset+size}' if len(data)>size else ''),a.budget)
    if a.action=='stats':
        return emit('\n'.join(f'{n} {safe(base,n).stat().st_size} bytes' for n in TOP if safe(base,n).is_file())+
                    f"\n当前任务 {len(state.get('tasks',{}))}，单次默认 6000 字符",a.budget)
    if a.offset>10000:
        raise ValueError('请按模块或关键词缩小检索范围。')
    if sqlite3 is None:
        raise ValueError('缺少 sqlite3，可用 memory page、tasks 和 Git 文本检索。')
    cache=safe(private,'memory-v1.sqlite')
    for i in range(2):
        try:
            with closing(sqlite3.connect(cache)) as db:
                refresh(db,base,a.action=='reindex')
                if a.action=='reindex':
                    result='索引已更新，文档 '+str(db.execute('select count(*) from docs').fetchone()[0])
                else:
                    result=query(db,a)
            break
        except sqlite3.OperationalError as e:
            raise ValueError('索引不可用，请使用 memory page 读取原文。') from e
        except sqlite3.DatabaseError as e:
            if i:
                raise ValueError('重建索引失败。') from e
            cache.unlink(missing_ok=True)
    if a.action=='context':
        result=clip(overview(base),a.budget//3)+'\n'+result
    emit(result,a.budget)
