"""测试真实 Git 推送及 Claude JSON 事件；不访问网络或用户仓库。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
SCRIPT = BASE / 'hooks' / 'adep.py'


def run(cwd, *args, payload=None, env=None):
    """执行隔离命令并保留退出码及输出，便于检查真实失败原因。"""
    return subprocess.run(args, cwd=cwd, input=payload, text=True, encoding='utf-8', capture_output=True, env=env, timeout=30)


class GateTests(unittest.TestCase):
    """每个测试使用独立的本地工作树与裸远程仓库。"""
    def setUp(self):
        """构造仓库、隔离配置并安装真实原生 Hook。"""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / 'repo'
        self.remote = self.base / 'remote.git'
        self.repo.mkdir()
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.base / 'config'), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        self.ok('git','init','-b','main')
        self.ok('git','config','user.name','测试者')
        self.ok('git','config','user.email','test@example.invalid')
        self.ok('git','init','--bare',str(self.remote))
        self.ok('git','remote','add','origin',str(self.remote))
        self.ok(sys.executable,str(BASE/'install.py'),'global')
        self.ok(sys.executable,str(BASE/'install.py'),'repo','--init')
        (self.repo/'app.py').write_text('print(1)\n')
        self.write_docs('初始交付')
        self.commit('初始交付')

    def cmd(self,*args,payload=None):
        """在隔离仓库执行命令。"""
        return run(self.repo,*args,payload=payload,env=self.env)

    def ok(self,*args):
        """断言命令真实成功。"""
        p=self.cmd(*args)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        return p.stdout

    def write_docs(self, label):
        """生成有实质内容的测试交接，而非生产证据。"""
        from sys import path
        if str(BASE) not in path: path.insert(0,str(BASE))
        from hooks.adep import TODO_SECTIONS,HANDOFF_SECTIONS
        todo='# TODO\n[HANDOFF.md](./HANDOFF.md)\n\n'+ '\n\n'.join('## '+s+'\n'+('- [x] 已完成测试任务：' if s=='任务状态' else '本次测试：')+label for s in TODO_SECTIONS)
        handoff='# HANDOFF\n\n'+'\n\n'.join('## '+s+'\n本次隔离测试：'+label+ ('\n```bash\npython app.py\n```' if s=='立即执行步骤' else '') for s in HANDOFF_SECTIONS)
        (self.repo/'.adep/TODO.md').write_text(todo+'\n',encoding='utf-8')
        (self.repo/'.adep/HANDOFF.md').write_text(handoff+'\n',encoding='utf-8')

    def commit(self,label):
        """先暂存代码与 TODO，绑定快照，再暂存 HANDOFF 并提交。"""
        self.ok('git','add','app.py','.adep/TODO.md')
        self.ok(sys.executable,str(SCRIPT),'stamp')
        self.ok('git','add','.adep/HANDOFF.md')
        self.ok('git','commit','-m',label)

    def hook(self,event,**fields):
        """模拟官方事件输入，检查脚本实际退出码。"""
        return self.cmd(sys.executable,str(SCRIPT),'claude',payload=json.dumps({'cwd':str(self.repo),'hook_event_name':event,**fields}))

    def set_state(self,**fields):
        """为生命周期测试明确登记本地任务状态。"""
        s={'status':'active','stage':'S6','tasks':{},**fields}
        (self.repo/'.adep/state.json').write_text(json.dumps(s),encoding='utf-8')

    def test_first_push_and_update(self):
        """首次无 upstream 推送及后续完整交接推送成功。"""
        self.ok('git','push','-u','origin','main')
        (self.repo/'app.py').write_text('print(2)\n')
        self.write_docs('第二次交付')
        self.commit('第二次交付')
        self.ok('git','push')

    def test_stale_after_commit(self):
        """交接之后再提交代码，原生 Git 和 Claude 均拒绝。"""
        self.ok('git','push','-u','origin','main')
        (self.repo/'app.py').write_text('print(2)\n')
        self.ok('git','add','app.py'); self.ok('git','commit','-m','未更新交接')
        p=self.cmd('git','push'); self.assertNotEqual(p.returncode,0); self.assertIn('快照',p.stderr)
        self.assertEqual(self.hook('PreToolUse',tool_name='Bash',tool_input={'command':'git push'}).returncode,2)

    def test_new_branch_without_update(self):
        """新分支最后提交没有更新交接时拒绝，即使没有 upstream。"""
        self.ok('git','switch','-c','feature')
        (self.repo/'app.py').write_text('print(3)\n')
        self.ok('git','add','app.py'); self.ok('git','commit','-m','新分支未更新交接')
        self.assertNotEqual(self.cmd('git','push','origin','feature').returncode,0)
        self.write_docs('新分支交付'); self.commit('交接'); self.ok('git','push','origin','feature')

    def test_actual_non_head_ref(self):
        """原生门禁读取实际引用，而不是误检当前 HEAD。"""
        self.ok('git','switch','-c','bad')
        (self.repo/'app.py').write_text('print(3)\n')
        self.ok('git','add','app.py'); self.ok('git','commit','-m','交接过时')
        self.ok('git','switch','main')
        self.assertNotEqual(self.cmd('git','push','origin','bad:other').returncode,0)
        self.ok('git','push','origin','main:other')

    def test_dirty_docs(self):
        """工作区交接修改未提交时拒绝推送。"""
        with (self.repo/'.adep/TODO.md').open('a',encoding='utf-8') as f: f.write('新增未提交事项\n')
        self.assertNotEqual(self.cmd('git','push','origin','main').returncode,0)

    def test_placeholder(self):
        """模板占位符不能用于打快照。"""
        (self.repo/'.adep/HANDOFF.md').write_text((BASE/'templates/HANDOFF.md').read_text(encoding='utf-8'),encoding='utf-8')
        self.assertEqual(self.cmd(sys.executable,str(SCRIPT),'stamp').returncode,2)

    def test_pretool(self):
        """检查独立 push、git.exe、复合命令、跳过 Hook 及普通 Bash。"""
        for cmd,expected in [('git push',0),('git.exe push',0),('git status',0),('echo ok\ngit push',2),('git push --no-verify',2),('git -c core.hooksPath=/tmp push',2),('git -C . push',0)]:
            with self.subTest(cmd=cmd): self.assertEqual(self.hook('PreToolUse',tool_name='Bash',tool_input={'command':cmd}).returncode,expected)

    def test_session_and_compact(self):
        """读取交接、手动压缩阻断和自动压缩保留恢复指令。"""
        self.set_state()
        self.assertIn('初始交付',self.hook('SessionStart').stdout)
        (self.repo/'.adep/HANDOFF.md').unlink()
        self.assertEqual(self.hook('PreCompact',trigger='manual').returncode,2)
        p=self.hook('PreCompact',trigger='auto'); self.assertEqual(p.returncode,0); self.assertIn('自动压缩',p.stdout)

    def test_task_and_agents(self):
        """登记任务无证据时阻断，有证据后通过；未登记调查 Agent 放行。"""
        task={'owner':'implementer','agent_id':'agent-1','scope':'app.py','status':'active'}
        self.set_state(tasks={'1':task})
        self.assertEqual(self.hook('TaskCompleted',task_id='1').returncode,2)
        self.assertEqual(self.hook('SubagentStop',agent_id='agent-1').returncode,2)
        self.assertEqual(self.hook('SubagentStop',agent_type='Explore').returncode,0)
        self.assertEqual(self.hook('TeammateIdle',teammate_name='implementer').returncode,2)
        task.update(status='ready_for_review',result='实现 app.py',validation='隔离测试通过',remaining='待 Leader 审查')
        self.set_state(tasks={'1':task})
        for event,fields in [('TaskCompleted',{'task_id':'1'}),('SubagentStop',{'agent_id':'agent-1'}),('TeammateIdle',{'teammate_name':'implementer'})]:
            self.assertEqual(self.hook(event,**fields).returncode,0)

    def test_stop_and_posttool(self):
        """Leader 未完成阻断，等待确认放行，S9 验收后通过，修改后给出提示。"""
        self.set_state(stage='S2')
        self.assertEqual(self.hook('Stop').returncode,2)
        self.set_state(status='awaiting_confirmation',stage='S3',reason='等待用户确认接口契约')
        self.assertEqual(self.hook('Stop').returncode,0)
        self.set_state(stage='S2')
        self.assertIn('additionalContext',self.hook('PostToolUse',tool_name='Edit',tool_input={'file_path':str(self.repo/'app.py')}).stdout)
        from hooks.adep import source_snapshot
        self.set_state(status='completed',stage='S9',snapshot=source_snapshot(self.repo),validation='真实测试记录',review='审查通过',handoff='交接已同步')
        self.assertEqual(self.hook('Stop').returncode,0)

    def test_global_installer_bootstrap(self):
        """全局安装后不依赖解压目录，Leader 可初始化任意新仓库。"""
        config=Path(self.env['CLAUDE_CONFIG_DIR'])
        installed=config/'hooks/adep/install.py'
        self.assertTrue((config/'CLAUDE.md').is_file())
        self.assertTrue(installed.is_file())
        new=self.base/'new project'; new.mkdir()
        self.assertEqual(run(new,'git','init','-b','main',env=self.env).returncode,0)
        payload=json.dumps({'cwd':str(new),'hook_event_name':'SessionStart'})
        p=run(new,sys.executable,str(config/'hooks/adep/adep.py'),'claude',payload=payload,env=self.env)
        self.assertEqual(p.returncode,0,p.stderr); self.assertIn('repo . --init',p.stdout)
        self.assertFalse((new/'.adep/TODO.md').exists())
        for args in [('repo','.','--init'),('repo','.','--check')]:
            p=run(new,sys.executable,str(installed),*args,env=self.env)
            self.assertEqual(p.returncode,0,p.stderr)
        self.assertTrue((new/'.adep/HANDOFF.md').is_file())
        self.assertTrue((new/'.adep/state.json').is_file())
        self.assertEqual(run(new,'git','check-ignore','.adep/state.json',env=self.env).returncode,0)
        original=(new/'.adep/TODO.md').read_bytes()+b'\nkeep existing\n'
        (new/'.adep/TODO.md').write_bytes(original)
        p=run(new,sys.executable,str(installed),'repo','.','--init',env=self.env)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual((new/'.adep/TODO.md').read_bytes(),original)

    def test_foreign_hook_preserved(self):
        """第三方门禁冲突时不覆盖，不创建项目模板。"""
        new=self.base/'foreign'; new.mkdir()
        self.assertEqual(run(new,'git','init','-b','main',env=self.env).returncode,0)
        hook=new/'.git/hooks/pre-push'; content=b'#!/bin/sh\nexit 0\n'; hook.write_bytes(content)
        p=run(new,sys.executable,str(BASE/'install.py'),'repo','.','--init',env=self.env)
        self.assertEqual(p.returncode,2); self.assertEqual(hook.read_bytes(),content)
        self.assertFalse((new/'.adep/TODO.md').exists())

    def test_worktree_bootstrap(self):
        """共享原生 Hook，工作树各自初始化独立状态。"""
        tree=self.base/'work tree'; self.ok('git','worktree','add','-b','feature',str(tree))
        installed=Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/install.py'
        p=run(tree,sys.executable,str(installed),'repo','.','--init',env=self.env)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertTrue((tree/'.adep/state.json').is_file())
        self.set_state(stage='S6')
        self.assertEqual(json.loads((tree/'.adep/state.json').read_text())['status'],'idle')
        p=run(tree,sys.executable,str(installed),'repo','.','--check',env=self.env)
        self.assertEqual(p.returncode,0,p.stderr)

    def test_global_rules_backup(self):
        """直接安装最新协议，不产生历史安装副本。"""
        config=Path(self.env['CLAUDE_CONFIG_DIR']); rules=config/'CLAUDE.md'
        rules.write_text('original rules',encoding='utf-8')
        self.ok(sys.executable,str(BASE/'install.py'),'global')
        self.assertIn('ADEP v1.9',rules.read_text(encoding='utf-8'))
        self.assertFalse(list(config.glob('CLAUDE.md.adep-backup-*')))

    def test_install_merge_idempotent(self):
        """重复安装不产生重复 Hook，也不删除无关配置。"""
        path=Path(self.env['CLAUDE_CONFIG_DIR'])/'settings.json'
        s=json.loads(path.read_text(encoding='utf-8'))
        # 模拟 v1.1 未附带事件名的全局配置，验证升级不会残留重复入口。
        for event, groups in s['hooks'].items():
            for group in groups:
                for h in group['hooks']:
                    h['command'] = h['command'].removesuffix(' '+event)
        s['model']='example'; s['hooks']['PreToolUse'].append({'matcher':'Read','hooks':[{'type':'command','command':'echo custom'}]})
        path.write_text(json.dumps(s),encoding='utf-8')
        self.ok(sys.executable,str(BASE/'install.py'),'global')
        result=json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(result['model'],'example'); self.assertEqual(len(result['hooks']['PreToolUse']),2)
        self.assertTrue(any('echo custom'==g['hooks'][0]['command'] for g in result['hooks']['PreToolUse']))
        self.assertTrue(result['hooks']['PreToolUse'][-1]['hooks'][0]['command'].endswith('claude PreToolUse'))
        self.assertEqual(self.cmd('git','check-ignore','-q','.adep/.state.json-check.tmp').returncode,0)


    def test_malformed_hook_input(self):
        """长输入损坏时根据配置事件分类，提醒不冒充通过，推送前仍阻断。"""
        raw = '{"content":"' + '中' * 30000 + '" broken}'
        for event, expected in [('PostToolUse', 0), ('PreToolUse', 2), ('SessionStart', 0)]:
            p = self.cmd(sys.executable, str(SCRIPT), 'claude', event, payload=raw)
            self.assertEqual(p.returncode, expected, p.stderr)
            self.assertIn('Hook 输入', p.stdout + p.stderr)
            self.assertNotIn('中' * 10, p.stdout + p.stderr)
        self.assertIn('additionalContext', self.cmd(sys.executable, str(SCRIPT), 'claude', 'PostToolUse', payload=raw).stdout)

    def test_bom_and_unicode_input(self):
        """UTF-8 BOM 与长中文、特殊字符输入不应产生假门禁错误。"""
        self.set_state(stage='S2')
        data = {'cwd': str(self.repo), 'hook_event_name': 'PostToolUse', 'tool_input': {'file_path': str(self.repo/'app.py'), 'content': '中\\\"\n' * 10000}}
        p = self.cmd(sys.executable, str(SCRIPT), 'claude', 'PostToolUse', payload='\ufeff'+json.dumps(data, ensure_ascii=False))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('additionalContext', p.stdout)

    def test_invalid_state_advisory_and_strict(self):
        """坏状态不冒充规则违规，编辑后提示、任务验收仍拒绝；不静默重置。"""
        path = self.repo/'.adep/state.json'
        raw = b'{"status": broken}'
        path.write_bytes(raw)
        p = self.hook('PostToolUse', tool_input={'file_path': str(self.repo/'app.py')})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('state.json', p.stdout)
        p = self.hook('TaskCompleted', task_id='1')
        self.assertEqual(p.returncode, 2); self.assertIn('state.json', p.stderr)
        self.assertEqual(path.read_bytes(), raw)
        log = Path(self.env['CLAUDE_CONFIG_DIR'])/'hooks/adep/diagnostics.jsonl'
        self.assertTrue(log.is_file())
        self.assertNotIn('broken', log.read_text(encoding='utf-8'))

    def test_state_cli_concurrent_updates(self):
        """多个进程同时登记不同任务，不丢失更新或产生半截 JSON。"""
        from concurrent.futures import ThreadPoolExecutor
        self.ok(sys.executable, str(SCRIPT), 'state', 'update', '--json', '{"status":"active","stage":"S4","level":"L1"}')
        def add(i):
            return self.cmd(sys.executable, str(SCRIPT), 'state', 'task', str(i), '--json', json.dumps({'owner':f'worker-{i}','status':'active'}))
        with ThreadPoolExecutor(max_workers=6) as pool:
            for p in pool.map(add, range(12)):
                self.assertEqual(p.returncode, 0, p.stderr)
        s = json.loads(self.ok(sys.executable, str(SCRIPT), 'state', 'show'))
        self.assertEqual(set(s['tasks']), {str(i) for i in range(12)})
        self.assertEqual(s['stage'], 'S4')
        self.assertEqual(self.cmd('git','status','--porcelain').stdout.strip(), '')

    def test_state_recovery(self):
        """保留损坏原件，显式恢复有效备份并标记阻塞，不伪造完成。"""
        self.ok(sys.executable, str(SCRIPT), 'state','update','--json','{"status":"active","stage":"S4","level":"L1"}')
        self.ok(sys.executable, str(SCRIPT), 'state','update','--json','{"stage":"S5"}')
        path = self.repo/'.adep/state.json'; path.write_bytes(b'{broken')
        p = self.cmd(sys.executable, str(SCRIPT), 'state','recover')
        self.assertEqual(p.returncode, 2); self.assertEqual(path.read_bytes(), b'{broken')
        self.ok(sys.executable, str(SCRIPT), 'state','recover','--confirm')
        s = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(s['status'], 'blocked'); self.assertEqual(s['stage'], 'S4')
        self.assertTrue(list((self.repo/'.adep/runtime').glob('state.corrupt-*')))

    def test_repair_without_backup(self):
        """旧版没有备份时，必须显式按交接重建，原件保留并标记阻塞。"""
        path = self.repo/'.adep/state.json'; path.write_bytes(b'{broken')
        p = self.cmd(sys.executable, str(SCRIPT), 'state','recover','--confirm')
        self.assertEqual(p.returncode, 2); self.assertEqual(path.read_bytes(), b'{broken')
        new = {'status':'active','stage':'S6','tasks':{'1':{'status':'active','owner':'worker'}},'reason':'根据真实交接重建，验证尚未完成'}
        self.ok(sys.executable, str(SCRIPT), 'state','repair','--confirm','--json',json.dumps(new))
        s = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(s['status'],'blocked'); self.assertIn('1',s['tasks'])
        self.assertTrue(list((self.repo/'.adep/runtime').glob('state.corrupt-*')))

    def test_config_event_hint(self):
        """每个 Hook 显式传入事件名，避免输入损坏时无法识别提醒型事件。"""
        settings = json.loads((Path(self.env['CLAUDE_CONFIG_DIR'])/'settings.json').read_text(encoding='utf-8'))
        for event, groups in settings['hooks'].items():
            self.assertTrue(groups[0]['hooks'][0]['command'].endswith('claude '+event))
        p = self.cmd(sys.executable,str(SCRIPT),'claude','PreToolUse',payload=json.dumps({'hook_event_name':'PostToolUse','cwd':str(self.repo)}))
        self.assertEqual(p.returncode,2)


    def design_record(self):
        """构造隔离测试中的设计记录，不作为实际业务审查证据。"""
        return {
            'problem': '当前 app.py 输出固定结果，需求要求更改输出。',
            'constraints': '保留现有 Python 入口及调用契约。',
            'facts': [{'source': 'app.py:1', 'result': '现有入口为 print(1)'}],
            'root_cause': '固定输出与目标行为不同。',
            'alternatives': [{'option': '保持现状', 'tradeoff': '无法满足新输出需求'},
                             {'option': '局部修改', 'tradeoff': '满足需求且不引入新依赖'}],
            'decision': '选择局部修改，保持已有入口。',
            'counterexamples': '其他调用方依赖旧输出时需评估兼容性。',
            'uncertainty': '仅验证隔离示例，未发现关键未知事项。',
            'verification': '运行 python app.py 并检查实际输出。',
            'review_mode': 'self', 'review_ref': '隔离测试无实际子代理，采用自查。',
            'review_findings': '核对入口与输出契约，检查无需新增模块。',
            'resolution': '采用最小修改，兼容要求已纳入验收。',
            'critical_open': []}

    def design_cli(self, record):
        """调用实际设计记录命令，保留错误输出及退出码。"""
        return self.cmd(sys.executable, str(SCRIPT), 'state', 'design', '--json', json.dumps(record, ensure_ascii=False))

    def design_start(self, level='L2'):
        """进入设计阶段并登记真实测试任务级别。"""
        self.ok(sys.executable, str(SCRIPT), 'state', 'update', '--json', json.dumps({'status':'active','stage':'S3','level':level}))

    def test_design_gate_required(self):
        """L2/L3 未登记设计证据不能进入 S4–S9，失败不修改状态。"""
        self.design_start()
        before = (self.repo/'.adep/state.json').read_bytes()
        for stage in ('S4','S6','S9'):
            p = self.cmd(sys.executable,str(SCRIPT),'state','update','--json',json.dumps({'stage':stage}))
            self.assertEqual(p.returncode,2,p.stderr)
            self.assertIn('设计',p.stderr)
            self.assertEqual((self.repo/'.adep/state.json').read_bytes(),before)
        p=self.design_cli(self.design_record())
        self.assertEqual(p.returncode,0,p.stderr)
        self.ok(sys.executable,str(SCRIPT),'state','design-check')
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}')

    def test_design_gate_rejects_invalid(self):
        """缺失事实、重复方案、占位审查或未解决重要问题均不得通过。"""
        self.design_start('L3')
        for field,value in [('facts',[]),('alternatives',[{'option':'相同','tradeoff':'成本低'}]*2),
                            ('review_ref','待填写'),('critical_open',['尚未处理的架构缺陷']),('review_mode','unknown')]:
            with self.subTest(field=field):
                record=self.design_record(); record[field]=value
                p=self.design_cli(record)
                self.assertEqual(p.returncode,2,p.stderr)
        self.assertEqual(self.design_cli(self.design_record()).returncode,0)

    def test_design_rollback_invalidates(self):
        """回退需求或设计时自动废止旧记录，不能复用失效的审查。"""
        self.design_start(); self.assertEqual(self.design_cli(self.design_record()).returncode,0)
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S6"}')
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S3"}')
        self.assertEqual(self.cmd(sys.executable,str(SCRIPT),'state','design-check').returncode,2)
        self.assertEqual(self.cmd(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}').returncode,2)
        self.assertEqual(self.design_cli(self.design_record()).returncode,0)
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}')

    def test_design_level_and_legacy(self):
        """新任务必须分级，L1 可快速通过；旧活动状态保留但新任务须登记。"""
        p=self.cmd(sys.executable,str(SCRIPT),'state','update','--json','{"status":"active","stage":"S4"}')
        self.assertEqual(p.returncode,2,p.stderr)
        self.design_start('L1')
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}')
        self.set_state(stage='S6')
        self.assertEqual(self.hook('PostToolUse',tool_input={'file_path':str(self.repo/'app.py')}).returncode,0)
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S0"}')
        p=self.cmd(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}')
        self.assertEqual(p.returncode,2,p.stderr)

    def test_design_old_idle_migration_and_no_downgrade(self):
        """旧空闲状态开始新任务须分级；活动任务不得降低等级。"""
        self.set_state(stage='S0', status='idle')
        p=self.cmd(sys.executable,str(SCRIPT),'state','update','--json','{"status":"active","stage":"S4"}')
        self.assertEqual(p.returncode,2,p.stderr)
        self.design_start('L3')
        p=self.cmd(sys.executable,str(SCRIPT),'state','update','--json','{"level":"L1"}')
        self.assertEqual(p.returncode,2,p.stderr)
        self.assertIn('降低级别',p.stderr)
        self.assertEqual(self.design_cli(self.design_record()).returncode,0)
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}')

    def test_design_stop_and_advisory(self):
        """结构化记录缺失时不能完整交付，编辑后仍是提醒而非阻断。"""
        self.set_state(stage='S9',status='completed',level='L3',validation='测试',review='审查',handoff='交接')
        p=self.hook('Stop'); self.assertEqual(p.returncode,2,p.stderr); self.assertIn('设计',p.stderr)
        self.set_state(stage='S6',level='L2')
        p=self.hook('PostToolUse',tool_input={'file_path':str(self.repo/'app.py')})
        self.assertEqual(p.returncode,0,p.stderr); self.assertIn('设计',p.stdout)
        self.set_state(stage='S3',status='awaiting_confirmation',level='L3',reason='等待关键决策')
        self.assertEqual(self.hook('Stop').returncode,0)

    def test_design_recovery_requires_recheck(self):
        """从旧备份恢复后不得直接复用设计通过记录继续正式实现。"""
        self.design_start(); self.assertEqual(self.design_cli(self.design_record()).returncode,0)
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S4"}')
        self.ok(sys.executable,str(SCRIPT),'state','update','--json','{"stage":"S5"}')
        (self.repo/'.adep/state.json').write_bytes(b'{broken')
        self.ok(sys.executable,str(SCRIPT),'state','recover','--confirm')
        p=self.cmd(sys.executable,str(SCRIPT),'state','update','--json','{"status":"active"}')
        self.assertEqual(p.returncode,2,p.stderr)


if __name__=='__main__':
    unittest.main(verbosity=2)
