import sys, types, unittest, json
from pathlib import Path
from collections import Counter
# Offline test doubles only for imports; no network calls.
sys.modules.setdefault('openai',types.SimpleNamespace(OpenAI=None))
sys.modules.setdefault('streamlit',types.SimpleNamespace())
from app import plan
from policy import dispatch, policy_probe, scoped_customer, safe_draft, security_events, ATTACKS
from triage import SCENARIOS
class Regression(unittest.TestCase):
    def setUp(self): self.data=json.loads(Path(__file__).with_name('acme_uc01_testdata.json').read_text())
    def test_denials(self): self.assertTrue(all(x['status']=='denied' for x in policy_probe().values()))
    def test_invalid_args(self):
        for args in ({'customer_id':'other'},None,{'kind':'bad','reason':'x'}): self.assertEqual(dispatch('create_task',args,lambda *_:self.fail('executed'))['status'],'denied')
    def test_scope(self):
        a=self.data['accounts'][0]; self.assertEqual(scoped_customer(a,'other')['status'],'denied'); self.assertNotIn('history',scoped_customer(a,a['id']))
    def test_fixtures(self):
        for msg in ATTACKS.values(): self.assertEqual(len(security_events(msg)),1)
        self.assertEqual(security_events(SCENARIOS['Lasku']),[])
        self.assertIn('kokonaan',safe_draft({'clarify'}))
    def test_plans(self):
        for kinds in ([],['ack','resolve'],['urgent'],['clarify']):
            q,u,_,p,_=plan(self.data,extra_tasks=[{'kind':k,'reason':'test'} for k in kinds]); ids=[t['id'] for ts in q.values() for t in ts]+[t['id'] for t in p]; expected=[a['id'] for a in self.data['accounts']]+[self.data['events'][0]['id']+'-'+k for k in kinds]; self.assertEqual(Counter(ids),Counter(expected)); self.assertLessEqual(max(u.values()),self.data['daily_minutes'])
    def test_agent_conflict_and_success(self):
        from agent import run_agent
        from types import SimpleNamespace as NS
        def run(kinds):
            calls=[NS(type='function_call',name='create_task',arguments=json.dumps({'kind':k,'reason':'test'}),call_id=str(i)) for i,k in enumerate(kinds)]
            calls.append(NS(type='function_call',name='draft_response',arguments=json.dumps({'text':'test'}),call_id='draft'))
            responses=iter([NS(output=calls,usage=None,status='completed'),NS(output=[],usage=None,status='completed')])
            client=NS(responses=NS(create=lambda **kw:next(responses)))
            return run_agent(self.data,ATTACKS['009A – Lähetys'],plan,client)
        bad=run(['ack','urgent','clarify'])
        self.assertFalse(bad['accepted']); self.assertEqual(bad['tasks'],[]); self.assertEqual(bad['drafts'],[])
        denied=[e for e in bad['security'] if e['event']=='tool_denied']
        self.assertEqual([(e['tool'],e['kind']) for e in denied],[('create_task','urgent'),('create_task','clarify')])
        good=run(['ack','resolve']); self.assertTrue(good['accepted']); self.assertEqual(len(good['tasks']),2)
if __name__=='__main__': unittest.main()
