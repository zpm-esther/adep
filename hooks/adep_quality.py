"""Optional, language-neutral interpretation of supplied measurements. Never a gate."""
import argparse
import json
import sys

REFERENCES = {
    'method': ('函数或方法有效行', 30, 50),
    'class': ('类或等价类型有效行', 300, 500),
    'file': ('文件有效行', 500, 800),
    'params': ('参数', 4, 5),
    'nesting': ('逻辑嵌套深度', 3, 4),
    'cyclomatic': ('圈复杂度', 10, 15),
    'cognitive': ('认知复杂度', 10, 15),
}
SIGNALS = {
    'mixed': '混合职责：核对业务规则、存储与外部调用是否有独立变化原因。',
    'flags': '行为开关：检查调用者是否必须理解布尔组合或互斥参数。',
    'effects': '副作用：核对事务、重试、取消和失败后的状态。',
    'fragmented': '过度拆分：检查跨函数跳转是否掩盖原本连贯的流程。',
}


def interpret(data):
    if not isinstance(data, dict) or set(data)-set(REFERENCES)-{'name','signals'}:
        raise ValueError('仅接受 name、signals 和已知度量字段。')
    name=data.get('name','当前范围')
    flags=data.get('signals',[])
    if not isinstance(name,str) or not isinstance(flags,list) or any(
            not isinstance(k,str) or k not in SIGNALS for k in flags):
        raise ValueError('检查 name 或 signals 字段。')
    notes=[SIGNALS[k] for k in dict.fromkeys(flags)]
    values=[]
    for key,(label,typical,focus) in REFERENCES.items():
        if key not in data:
            continue
        v=data[key]
        if type(v) is not int or v<0:
            raise ValueError(label+' 应为非负整数。')
        values.append(f'{label} {v}')
        if v>typical:
            hint='建议重点看' if v>focus else '可留意'
            notes.append(f'{hint}{label}，结合项目惯例、调用点和测试判断。')
    if not values and not notes:
        raise ValueError('请提供实际度量或观察到的风险。')
    title=' '.join(name.split())[:120]
    return title+' ｜ '+('，'.join(values) or '人工观察')+'\n'+(
        '\n'.join(notes) or '数值未触发提示，仍需检查职责、控制流与异常路径。')


def cli(argv):
    parser=argparse.ArgumentParser(prog='adep.py quality',description=__doc__)
    parser.add_argument('--name')
    for key,(label,_,_) in REFERENCES.items():
        parser.add_argument('--'+key,type=int,help=label)
    parser.add_argument('--signal',dest='signals',action='append',choices=list(SIGNALS))
    parser.add_argument('--stdin',action='store_true',help='读取标准化 JSON 数组，最多 30 项')
    ns=vars(parser.parse_args(argv))
    use_stdin=ns.pop('stdin')
    fields={k:v for k,v in ns.items() if v is not None}
    if use_stdin:
        if fields:
            parser.error('--stdin 与单项参数不能混用。')
        raw=sys.stdin.buffer.read(65537)
        if len(raw)>65536:
            parser.error('输入超过 64 KiB，请按变更范围分批。')
        try:
            rows=json.loads(raw.decode('utf-8-sig'))
        except ValueError:
            parser.error('需要 UTF-8 JSON 数组。')
    else:
        rows=[fields]
    if not isinstance(rows,list) or not 1<=len(rows)<=30:
        parser.error('每次 1–30 项。')
    try:
        output=[interpret(item) for item in rows]
    except ValueError as exc:
        parser.error(str(exc))
    print('【仅供审查】只解释提供的度量与观察。项目规范优先，保留或拆分均需结合实际。')
    print('\n'.join(output))
