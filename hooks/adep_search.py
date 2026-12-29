"""Rebuildable, worktree-private text index. Query scope and access control are separate."""
from contextlib import closing
from datetime import date
import heapq
import io
import json
from pathlib import Path
import re

try:
    import sqlite3
except ImportError:
    sqlite3=None

if __package__:
    from . import adep_context as view
else:
    import adep_context as view


LAYERS=('rules','current','module','decision','evidence','history')
FIELD=re.compile(r'^(Module|Depends|Role|Decision|Supersedes|Valid-Until|Source|Constraint):[ \t]*(.+)$',re.I)


def historical(name):
    lower=name.casefold()
    return lower=='todo-fin.md' or lower.startswith(('archive/','docs/history/','docs/test-results-v'))


def layer(name):
    group=name.partition('/')[0]
    if historical(name):
        return 'history'
    if group in ('INDEX.md','PROJECT.md','CONSTRAINTS.md'):
        return 'rules'
    if group in ('TODO.md','HANDOFF.md','tasks'):
        return 'current'
    if group in ('decisions','plans'):
        return 'decision'
    if group in ('reviews','evidence') or name.lower()=='docs/test-results.md':
        return 'evidence'
    return 'module'


def selection(args):
    """Expand a requested layer only for explicitly needed dependency/decision metadata."""
    if not args.layer:
        return LAYERS if args.action=='reindex' or args.action=='search' and not args.current else LAYERS[:-1]
    selected={args.layer}
    if args.module:
        selected.add('module')
    if args.layer!='history' and args.layer!='rules':
        selected.add('decision')
    return tuple(sorted(selected))


def scoped_docs(db,columns,layers):
    slots=','.join('?' for _ in layers)
    return db.execute(f'SELECT {columns} FROM docs WHERE layer IN ({slots}) ORDER BY path',layers)


def signature(p):
    s=p.stat()
    return f'{s.st_size}:{s.st_mtime_ns}:{s.st_ctime_ns}:{s.st_ino}'


def metadata(text):
    # Examples inside fenced code are data, not graph declarations.
    if len(text)>2048:
        text=text[:2048].rsplit('\n',1)[0] if '\n' in text[:2048] else ''
    meta={}
    for kind,_,line,_ in view.records(io.StringIO(text)):
        match=FIELD.match(line) if kind=='body' else None
        if match and match[2].strip():
            meta[match[1].lower()]=match[2].strip()
    return meta


def index_file(db,name,path,sig):
    db.execute('DELETE FROM chunks WHERE path=?',(name,))
    with path.open(encoding='utf-8-sig',errors='replace') as stream:
        meta=metadata(stream.read(2049))
        stream.seek(0)
        pos=0
        while body:=stream.read(1800):
            db.execute('INSERT INTO chunks VALUES(?,?,?)',(name,pos,body))
            pos+=len(body)
    if signature(path)!=sig:
        raise ValueError('索引期间原文变化，重试。')
    db.execute('INSERT OR REPLACE INTO docs VALUES(?,?,?,?)',(name,sig,json.dumps(meta),layer(name)))


def refresh(db,source,layers,force):
    with db:
        if force:
            db.executescript('DROP TABLE IF EXISTS docs; DROP TABLE IF EXISTS chunks;')
        db.execute('CREATE TABLE IF NOT EXISTS docs(path TEXT PRIMARY KEY, sig TEXT, meta TEXT, layer TEXT)')
        db.execute('CREATE INDEX IF NOT EXISTS layer_idx ON docs(layer,path)')
        db.execute('CREATE TABLE IF NOT EXISTS chunks(path TEXT, pos INTEGER, body TEXT, PRIMARY KEY(path,pos))')
        old=dict(scoped_docs(db,'path,sig',layers))
        for name,path in source():
            sig=signature(path)
            if old.pop(name,None)!=sig:
                index_file(db,name,path,sig)
        for name in old:
            db.execute('DELETE FROM chunks WHERE path=?',(name,))
            db.execute('DELETE FROM docs WHERE path=?',(name,))


def fields(text):
    return {x.strip() for x in text.split(',') if x.strip()}


def dependency_scope(graph,initial,conflicts):
    scope=set(initial)
    todo=list(scope)
    while todo:
        mod=todo.pop()
        for dep in graph.get(mod,()):
            if dep not in scope:
                scope.add(dep)
                todo.append(dep)
            if dep not in graph:
                conflicts.append('缺少模块 '+dep)
    return scope


def catalog(db,args,layers):
    docs={}
    graph={}
    keys={}
    conflicts=[]
    replaced=set()
    expired=set()
    for n,meta in scoped_docs(db,'path,meta',layers):
        m=json.loads(meta)
        mod=m.get('module',Path(n).stem if n.startswith('modules/') else '')
        docs[n]=(mod,m)
        if historical(n):
            continue
        if mod:
            graph.setdefault(mod,set()).update(fields(m.get('depends','')))
        for kind in ('decision','constraint'):
            if kind in m:
                keys.setdefault((kind,m[kind]),[]).append(n)
        if 'valid-until' in m:
            try:
                until=date.fromisoformat(m['valid-until'])
                if until.isoformat()!=m['valid-until']:
                    raise ValueError()
                if until<date.today():
                    conflicts.append('过期需复核 '+n)
                    expired.add(n)
            except ValueError:
                conflicts.append('日期格式需核对 '+n)
                expired.add(n)
        if 'supersedes' in m and n not in expired and not n.startswith('docs/'):
            targets=fields(m['supersedes'])
            if targets.intersection((m.get('decision'),m.get('constraint'))):
                conflicts.append('自我替代需复核 '+n)
            else:
                replaced.update(targets)
    for (_,key),paths in keys.items():
        if len(paths)>1:
            conflicts.append('重复 ID 需核对 '+' '.join(paths))
            replaced.discard(key)
    initial=[args.module] if args.module else (graph if args.action=='audit' else ())
    if args.module and args.module not in graph:
        conflicts.append('未登记模块 '+args.module)
    scope=dependency_scope(graph,initial,conflicts)
    return docs,scope,sorted(set(conflicts)),replaced,expired


def match_position(text,term):
    folded=text.casefold()
    pos=folded.find(term)
    if pos<=0 or len(text)==len(folded):
        return pos
    # Full case folding can expand one character (e.g. sharp s).
    total=0
    for i,c in enumerate(text):
        total+=len(c.casefold())
        if total>pos:
            return i
    return pos


def fragments(db,n,term):
    prev=''
    for pos,body in db.execute('SELECT pos,body FROM chunks WHERE path=? ORDER BY pos',(n,)):
        prefix=prev[-len(term)+1:] if len(term)>1 else ''
        prev=body
        value=prefix+body
        at=match_position(value,term) if term else 0
        if at<0 and term not in n.casefold():
            continue
        start=max(0,at-90)
        yield pos,pos-len(prefix)+start,value[start:start+max(380,len(term)+90)]


def matches(db,args,top,routes,docs,scope,replaced,expired):
    role=args.role.strip().removeprefix('adep-')
    preferred=routes.get(role,'').split()
    term=args.term.casefold()
    for n,(mod,m) in docs.items():
        kind=layer(n)
        if args.layer and args.layer!=kind:
            continue
        if args.action=='context' and not args.layer and (n in top[:3] or args.focus and n in top):
            continue
        if scope and mod not in scope and n not in top:
            continue
        superseded=any(m.get(k) in replaced for k in ('decision','constraint'))
        if superseded and args.action=='context':
            continue
        label='[历史] ' if kind=='history' else ''
        label+='[已替代] ' if superseded else ''
        label+='[有效期需核对] ' if n in expired else ''
        roles={v.removeprefix('adep-') for v in fields(m.get('role',''))}
        group=n.partition('/')[0]
        for pos,offset,body in fragments(db,n,term):
            rank=(kind=='history',superseded,n in expired,pos>0,role not in roles,
                  group not in preferred,mod!=args.module,pos,n)
            yield rank,label+f'{n} @{offset}\n'+body


def query(db,args,layers,top,routes,intro):
    docs,scope,conflicts,replaced,expired=catalog(db,args,layers)
    if args.action=='audit':
        header=f'共 {len(conflicts)} 项，--offset 按条分页。'
        empty='本页无更多记录。' if conflicts else '未发现重复 ID、声明过期或缺失依赖。语义仍需核实。'
        return view.listing(header,iter(conflicts[args.offset:]),args,empty=empty)
    out=[f'模块范围 {view.clip(", ".join(sorted(scope)),200) or "全部"}，风险提示 {len(conflicts)} 项。']
    if conflicts:
        out.append(view.clip('\n'.join(conflicts[:3]),300)+' 详见 memory audit。')
    if intro and not args.offset:
        out.append(intro)
    results=matches(db,args,top,routes,docs,scope,replaced,expired)
    rows=heapq.nsmallest(args.offset+args.limit+1,results)[args.offset:]
    return view.listing('\n'.join(out),(row[1] for row in rows),args,
                        empty='无匹配，核对原文、模块声明或扩大检索范围。')


def run(cache,args,source,layers,top,routes,intro):
    if sqlite3 is None:
        raise ValueError('缺少 sqlite3，可用 memory page、tasks 和 Git 文本检索。')
    for i in range(2):
        try:
            with closing(sqlite3.connect(cache)) as db:
                db.execute('PRAGMA trusted_schema=OFF')
                refresh(db,source,layers,args.action=='reindex')
                if args.action=='reindex':
                    return '索引已更新，文档 '+str(db.execute('SELECT count(*) FROM docs').fetchone()[0])
                return query(db,args,layers,top,routes,intro)
        except sqlite3.OperationalError as e:
            raise ValueError('索引不可用，请使用 memory page 读取原文。') from e
        except sqlite3.DatabaseError as e:
            if i:
                raise ValueError('重建索引失败。') from e
            cache.unlink(missing_ok=True)
