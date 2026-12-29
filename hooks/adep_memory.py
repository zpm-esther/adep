"""Bounded project views. Markdown remains authoritative, SQLite is disposable."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
if __package__:
    from . import adep_context as view, adep_search as search
else:
    import adep_context as view, adep_search as search

clip,emit=view.clip,view.emit

TOP = ('INDEX.md','PROJECT.md','CONSTRAINTS.md','TODO.md','HANDOFF.md','TODO-FIN.md')
GROUPS = ('docs','modules','flows','contracts','decisions','architecture','tasks','plans','reviews','evidence','archive')
DEFAULTS = {'INDEX.md': '# 项目导航\n\n项目概览见 [PROJECT](PROJECT.md)，长期约束见 [CONSTRAINTS](CONSTRAINTS.md)。项目文档存入 docs/。\n按模块查询 memory context --module 名称，历史用 memory search 关键词。\n',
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
    if isinstance(name,str) and ('\\' in name or any(ord(x)<32 for x in name)):
        raise ValueError('知识路径使用正斜杠，不能含控制字符。')
    parts=Path(name).parts
    if not parts or Path(name).anchor or any(':' in x or x.endswith((' ','.')) for x in parts):
        raise ValueError('无效知识路径')
    for part in parts:
        p=p/part
        try:
            info=p.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0)&0x400:
            raise ValueError('知识路径不能使用链接或重解析点：'+str(p))
        if not stat.S_ISDIR(info.st_mode) and (not stat.S_ISREG(info.st_mode) or info.st_nlink>1):
            raise ValueError('知识与私有文件必须是独立普通文件：'+str(p))
    return p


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
    for name in (*DEFAULTS,*GROUPS):
        path=safe(base,name)
        if path.exists() and not (path.is_file() if name in DEFAULTS else path.is_dir()):
            raise ValueError('知识目录或文件类型冲突，未覆盖：'+name)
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
        if (not body.strip() or re.search(r'(?mi)^[ \t]*(?:>[ \t]*)*(?:[-*+]|[0-9]+[.)])[ \t]*\[[ \t~]\]|^[ \t]*#{1,6}[ \t]|ADEP-NOTES|代码快照 SHA256:',body)):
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
    return '历史原文 .adep/'+folder+'；状态仅在本地 .adep/runtime/history/ 中。'


def verify(base):
    count=0
    for shard in safe(base,'archive').glob('[a-f0-9][a-f0-9]'):
        folder=safe(base,shard.relative_to(base))
        if not folder.is_dir():
            continue
        for item in folder.iterdir():
            if not re.fullmatch('[a-f0-9]{64}',item.name):
                continue
            path=item.relative_to(base)
            manifest=safe(base,path/'manifest.json')
            if not manifest.is_file():
                raise ValueError('归档缺少清单，请保留原件核实：'+str(path))
            items=json.loads(manifest.read_bytes())
            if (not isinstance(items,dict) or set(items)-set(LIMITS)
                    or sha(json.dumps(items,sort_keys=True).encode())!=item.name
                    or shard.name!=item.name[:2]):
                raise ValueError('归档清单异常：'+str(path))
            for name,expected in items.items():
                raw=safe(base,path/name).read_bytes()
                if sha(raw)!=expected:
                    raise ValueError('归档字节与清单不一致，请核对 Git 换行和原件：'+str(path/name))
            count+=1
    return count


def sources(base,layers):
    """Current context must not traverse, stat or index the archive."""
    for n in TOP:
        if search.layer(n) not in layers:
            continue
        p=safe(base,n)
        if p.is_file():
            yield n,p
    def fail(error):
        raise error
    for group in GROUPS:
        if group=='docs':
            if not {'module','history','evidence'}.intersection(layers):
                continue
        elif search.layer(group+'/') not in layers:
            continue
        folder=safe(base,group)
        if not folder.is_dir():
            continue
        for root,dirs,files in os.walk(folder,followlinks=False,onerror=fail):
            if Path(root)==base/'docs':
                dirs[:]=[d for d in dirs if search.layer('docs/'+d+'/') in layers]
            for d in dirs:
                safe(base,(Path(root)/d).relative_to(base))
            for f in files:
                if not f.lower().endswith(('.md','.txt')):
                    continue
                n=(Path(root)/f).relative_to(base).as_posix()
                if search.layer(n) not in layers:
                    continue
                p=safe(base,n)
                if p.is_file():
                    yield n,p


def original(base,name):
    if name not in TOP and (name.split('/')[0] not in GROUPS or not name.lower().endswith(('.md','.txt'))):
        raise ValueError('仅支持知识目录内的文本原文。')
    path=safe(base,name)
    if not path.is_file():
        raise ValueError('原文不存在。')
    return path


def cli(root,argv,read_state,write,validate,runtime,index_lock):
    parser=argparse.ArgumentParser(prog='adep.py memory')
    parser.add_argument('action',choices=['init','context','search','page','outline','tasks','audit','reindex','preview','stats','verify'])
    parser.add_argument('term',nargs='?',default='')
    parser.add_argument('--module',default='')
    parser.add_argument('--role',default='leader')
    parser.add_argument('--limit',type=int,default=8)
    parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--budget',type=int,default=6000)
    parser.add_argument('--layer',choices=search.LAYERS,help='context 或 search 仅展示指定层，历史只允许显式 search')
    parser.add_argument('--open',action='store_true',help='仅列未验收任务，顺序与摘要一致')
    parser.add_argument('--revision',type=int,help='tasks 分页时核对状态版本')
    parser.add_argument('--focus',action='store_true',help='context 跳过已核对的入口与交接')
    parser.add_argument('--current',action='store_true',help='search 只查当前资料，跳过历史库')
    a=parser.parse_args(argv)
    if a.layer and (a.action not in ('context','search') or a.focus or
                    a.layer=='history' and (a.action!='search' or a.current)):
        raise ValueError('指定单层使用 context/search --layer，历史仅用 search --layer history。')
    if (a.open and (a.action!='tasks' or a.term) or a.revision is not None and a.action!='tasks'
            or a.focus and a.action!='context' or a.current and a.action!='search'):
        raise ValueError('请核对 --open、--revision、--focus 或 --current 对应的命令。')
    if not (256<=a.budget<=12500 and 1<=a.limit<=50 and 0<=a.offset and len(a.term)<=512):
        raise ValueError('预算 256–12500 字符，每页 1–50 条，偏移非负。')
    base=safe(root,'.adep')
    if not base.is_dir():
        raise ValueError('先初始化项目。')
    if a.action in ('init','verify','preview'):
        with index_lock(root,'memory.lock'):
            if a.action=='init':
                init(base)
                return emit('项目知识目录就绪，已有文档保持原样。',a.budget)
            if a.action=='verify':
                return emit(f'已核对 {verify(base)} 份现存归档清单。',a.budget)
            state=read_state(root)
            if state is None:
                raise ValueError('缺少主状态。')
            return emit(archive(base,safe(base,'runtime'),state,write,validate,False),a.budget)
    if a.action=='tasks':
        return emit(view.task_view(read_state(root),a),a.budget)
    if a.action=='outline':
        return emit(view.outline(original(base,a.term),a),a.budget)
    if a.action=='page':
        with original(base,a.term).open(encoding='utf-8-sig',errors='replace') as f:
            return emit(view.page(f,a),a.budget)
    if a.action=='stats':
        state=read_state(root) or {}
        return emit('\n'.join(f'{n} {safe(base,n).stat().st_size} bytes' for n in TOP if safe(base,n).is_file())+
                    f"\n当前任务 {len(state.get('tasks',{}))}，单次默认 6000 字符",a.budget)
    if a.offset>10000:
        raise ValueError('请按模块或关键词缩小检索范围。')
    # Readers of authoritative text need no SQLite and no writer lock.
    with index_lock(root,'memory.lock'):
        private=runtime(root)
        cache=safe(private,'memory-v2.sqlite')
        for name in ('-wal','-shm','-journal'):
            safe(private,cache.name+name)
        layers=search.selection(a)
        source=lambda: sources(base,layers)
        intro=clip(overview(base),a.budget//3) if a.action=='context' and not (a.focus or a.layer or a.offset) else ''
        emit(search.run(cache,a,source,layers,TOP,ROUTES,intro),a.budget)
