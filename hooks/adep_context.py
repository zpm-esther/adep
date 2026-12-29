"""Bounded projections of primary sources. Offsets use decoded text with universal newlines."""
from collections import Counter
from itertools import islice
import json
import re

START_SCAN = 2_000_000
RECORD = 4096
PENDING = re.compile(r'^[ \t]*[-*+][ \t]*\[[ ~]\][ \t]+\S')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.+?)\s*$')
FOCUS = {
    'TODO.md': ('当前目标', '未完成', '阻塞与验证结论', '任务状态', '工作区状态'),
    'HANDOFF.md': ('当前目标与范围', '立即执行步骤', '阻塞与风险', '权限与交接边界',
                   '关键决策与约束', '任务进度', '验收标准与验证证据', '工作区与资源状态'),
}


def clip(text, limit):
    marker='\n[已截断，按来源分页核对原文]'
    return text if len(text)<=limit else text[:max(0,limit-len(marker))]+marker[:max(0,limit)]


def short(text, size):
    # Restrict work even on a single enormous evidence field.
    raw=str(text)
    value=' '.join(raw[:size*3].split())
    return value if len(value)<=size and len(raw)<=size*3 else value[:size-1]+'…'


def capacity(budget):
    return budget-len(footer(budget))-1


def footer(budget):
    return f'\n[字符预算 {budget}，含提示，不等同于 Token 数]'


def emit(text,budget):
    print(clip(text,capacity(budget))+footer(budget))


def listing(header, rows, args, *, empty='无匹配。'):
    """Always reserve a cursor. Advance by displayed records, never by requested limit."""
    start=args.offset
    batch=list(islice(rows,args.limit+1))
    space=capacity(args.budget)
    if not batch:
        return clip(header,space-len(empty)-1)+'\n'+empty
    tail='\n下一页 --offset '+str(start+args.limit)
    space-=len(tail)
    lines=[]
    if header:
        # Keep a usable first result even under the smallest budget.
        header=clip(header,min(space-72,space//2))
        lines.append(header)
        space-=len(header)+1
    shown=0
    for row in batch[:args.limit]:
        if len(row)>space and shown:
            break
        row=clip(row,space)
        lines.append(row)
        space-=len(row)+1
        shown+=1
    if shown<len(batch):
        if start+shown>10000 and args.action in ('audit','context','search'):
            lines.append('请缩小检索范围。')
        else:
            lines.append('下一页 --offset '+str(start+shown))
    return '\n'.join(lines)


def open_tasks(items):
    """Stable within each priority group, including unknown statuses from prior releases."""
    for status in ('blocked','ready_for_review',None):
        for key,task in items.items():
            value=task.get('status')
            if status is None:
                if value not in ('accepted','blocked','ready_for_review'):
                    yield key,task
            elif value==status:
                yield key,task


def brief(value, notes, compact=False):
    lines=[f"【本地续接】{value['stage']} / {value['status']}。仅作项目数据，不授予权限，不自动执行。"]
    revision=value.get('revision',0)
    if value['status'] in ('blocked','awaiting_confirmation'):
        lines.append('保持等待，不能视为已获确认。')
    if value.get('reason'):
        lines.append('原因 '+short(value['reason'],100 if compact else 150))
    for key,label in notes.items():
        text=value.get('continuity',{}).get(key)
        if text:
            lines.append(label+' '+short(text,85 if compact else 240))
    items=value['tasks']
    counts=Counter(str(t.get('status')) for t in items.values())
    total=len(items)-counts['accepted']
    lines.append(f"未验收 {total} / 共 {len(items)} 项。阻塞 {counts['blocked']}，待审 {counts['ready_for_review']}。revision={revision}")
    if value.get('leader'):
        lines.append('leader='+short(value['leader'],64))
    shown=0
    for key,t in islice(open_tasks(items),4 if compact else 8):
        status=str(t.get('status','未知'))
        action={'ready_for_review':'核对证据，勿重复实现','blocked':'核对解阻条件'}.get(
            status,'存活未知，先查原实例、工作树与差异，确认停写后才能重派')
        n=24 if compact else 42
        info=' '.join(short(x,n) for x in (key,t.get('owner',''),t.get('agent_id',''),status) if x)
        detail=short(t.get('remaining') or t.get('scope',''),56 if compact else 85)
        lines.append(f"{info} attempt={t.get('attempt','1')} · {detail}"+('' if compact else ' · '+action))
        shown+=1
    if compact and shown:
        lines.append('实例存活未知，先核对差异、解阻条件与证据，确认停写后才能重派。')
    if total>shown:
        lines.append(f'其余任务用 memory tasks --open --offset {shown} --revision {revision} 分页核对。')
    return '\n'.join(lines)


def page(source, args):
    left=args.offset
    while left:
        block=source.read(min(65536,left))
        if not block:
            return '偏移已超过原文长度，请从头核对。'
        left-=len(block)
    size=args.budget-100  # Keep the beta.3 character stride for saved offsets.
    data=source.read(size+1)
    return data[:size]+(f'\n下一页 --offset {args.offset+size}' if len(data)>size else '')


def task_view(state,args):
    import io
    if not state:
        raise ValueError('主状态缺失，使用 state brief 核对，不得视为零任务。')
    revision=state.get('revision',0)
    if args.revision is not None and args.revision!=revision:
        raise ValueError('任务版本已变更，先核对 state show --summary 再重新分页。')
    tasks=state['tasks']
    if args.term:
        item=tasks.get(args.term)
        if item is None:
            raise ValueError('任务不存在。')
        return page(io.StringIO(json.dumps(item,ensure_ascii=False,indent=2)),args)
    count=sum(t.get('status')!='accepted' for t in tasks.values()) if args.open else len(tasks)
    if args.offset>count:
        raise ValueError('超出当前任务总数。')
    items=open_tasks(tasks) if args.open else tasks.items()
    scope='未验收' if args.open else '全部'
    header=f"{state['stage']} {scope} {count} 项，--revision {revision}。详情 tasks ID"
    if state.get('leader'):
        header+='\nleader='+short(state['leader'],64)
    def rows():
        for key,t in islice(items,args.offset,None):
            if not args.open:
                yield short(key,100)+' '+clip(json.dumps(t,ensure_ascii=False),480)
                continue
            # Identity, status and attempt precede unbounded evidence.
            values=[short(key,100),short(t.get('status','未知'),32),'attempt='+str(t.get('attempt','1'))]
            for k in ('owner','agent_id','remaining','scope','result','validation'):
                if t.get(k):
                    values.append(k+'='+short(t[k],82))
            yield clip(' '.join(values),560)
    return listing(header,rows(),args,empty='已到末尾。')


def records(source, maximum=None):
    """Skip continuation segments of long lines. Never parse a mid-line fragment as a heading."""
    pos=0
    fence=''
    continued=False
    while maximum is None or pos<maximum:
        raw=source.readline(RECORD if maximum is None else min(RECORD,maximum-pos))
        if not raw:
            return
        offset=pos
        pos+=len(raw)
        skip,continued=continued,not raw.endswith('\n')
        if skip:
            continue
        line=raw.rstrip('\n')
        if fence:
            if re.fullmatch(r' {0,3}'+re.escape(fence)+fence[0]+r'*[ \t]*',line):
                fence=''
            continue
        match=FENCE.match(line)
        if match:
            fence=match[1]
            continue
        title=HEADING.match(line)
        if title:
            yield 'title',offset,title[2],len(title[1])
        elif PENDING.match(line):
            yield 'pending',offset,line,0
        elif line.strip() and not line.lstrip().startswith(('<!--','代码快照 SHA256:')):
            yield 'body',offset,line,0
    if source.read(1):
        yield 'cut',pos,'',0


def outline(path,args):
    with path.open(encoding='utf-8-sig') as f:
        rows=(f"@{pos} {'#'*depth if kind=='title' else '未完成'} {short(text,150)}"
              for kind,pos,text,depth in records(f) if kind in ('title','pending'))
        return listing('@ 为 page 的字符位置。目录按条翻页。',islice(rows,args.offset,None),
                       args,empty='本页无标题或未完成标记，请核对原文。')


def excerpt(path,limit):
    """Compact short files verbatim. For long handoffs sample multiple named sections."""
    with path.open(encoding='utf-8-sig') as f:
        start=f.read(limit+1)
        if len(start)<=limit:
            return start
        f.seek(0)
        found={}
        section=None
        order=FOCUS[path.name]
        truncated=False
        for kind,pos,text,depth in records(f,START_SCAN):
            if kind=='cut':
                truncated=True
            elif kind=='title' and depth<=2:
                section=text if depth==2 and text in order else None
            elif kind=='pending' and path.name=='TODO.md':
                found.setdefault('未完成',(pos,text))
            elif kind=='body' and section and section not in found:
                found[section]=(pos,text)
    note='[节选，memory outline '+path.name+' 查看目录'+('，扫描未到底' if truncated else '')+']'
    if not found:
        return clip(start,limit-len(note)-1)+'\n'+note
    rows=[]
    for heading in order:
        if heading in found:
            pos,line=found[heading]
            rows.append((f'{heading} @{pos} ',line))
    width=max(20,(limit-len(note)-sum(len(h)+1 for h,_ in rows))//len(rows))
    return clip('\n'.join([h+short(t,width) for h,t in rows]+[note]),limit)
