"""Fixed administrative and bounded Windows controls with zero scientific operands."""

from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import qualification_applicability as qualification
from tools import research_execution as execution


WORKER = Path(__file__).parent/'fixtures/workflow_worker.py'
ADMISSION = '1'*64
MIB=2**20
LIMIT = execution.NativeLimit(2,128*MIB,1000,3000,8*MIB,MIB,MIB)
WINDOW = execution.SafetyWindow(LIMIT,execution.NativeLimit(5,400*MIB,4000,9000,32*MIB,4*MIB,4*MIB),
                                2,120,512*1024,256*1024,256*1024,64*MIB,128*MIB)


def spec(role, mode='valid'):
    return execution.JobSpec(role,(sys.executable,'-I','-B',str(WORKER.resolve()),mode),('RESULT.json',),{'work':5})


def fact(label,result):
    if os.environ.get('LCL_WORKFLOW_FIXTURE_FACTS')=='1':
        print(json.dumps(dict(control=label,status=result['status'],native=result['actual'],
            terminal_bytes=result['terminal_bytes'],final_charged=result['final_charged'],
            charges={k:v['charged'] for k,v in result['outcomes'].items()}),sort_keys=True))


class FixedSupportTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory(prefix='lcl-workflow-')
        self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name)

    def prepare(self,*jobs,attempt='I'):
        return execution.prepare_attempt(self.root,attempt=attempt,jobs=jobs,binding=ADMISSION)

    def test_planned_namespace(self):
        roles=tuple(spec(k) for k in ('F00:z0','a%2Fb','É','e\u0301','CON','LPT1','trail.','spaced '))
        plan=self.prepare(*roles)
        self.assertEqual([execution.decode_role(execution.role_component(j.role)) for j in roles],[j.role for j in roles])
        self.assertEqual(len(list(plan.directory.iterdir())),1)
        with self.assertRaises(FileExistsError):
            self.prepare(*roles)
        other=self.root/'different-parent'
        other.mkdir()
        another=execution.prepare_attempt(other,attempt='I',jobs=roles,binding=ADMISSION)
        self.assertNotEqual(plan.identity,another.identity)
        self.assertEqual(json.loads((plan.directory/'ATTEMPT.json').read_bytes())['path'],str(plan.directory.resolve()))
        for literal in ('../bad','a/b','a\\b','..',' ', '\0','z'*250):
            if literal==' ':
                self.assertEqual(execution.decode_role(execution.role_component(literal)),literal)
                continue
            with self.assertRaises((ValueError,UnicodeError)):
                self.prepare(spec(literal),attempt='R1')
        with self.assertRaises(ValueError):
            self.prepare(spec('Long'),spec('long'),attempt='R1')
        self.assertFalse((self.root/'attempt-R1').exists())
        for member in ('NUL','con.txt','../escape','name.','A:B','FINAL.json','STDERR.TXT'):
            with self.assertRaises(ValueError):
                self.prepare(replace(spec('safe'),outputs=(member,)),attempt='R1')
        for encoded in ('role-%2f','role-%25f','role-%CE','other-hello'):
            if encoded=='role-%25f':
                self.assertEqual(execution.decode_role(encoded),'%f')
            else:
                with self.assertRaises((ValueError,UnicodeError)):
                    execution.decode_role(encoded)

    def test_synthetic_fail_closed(self):
        model=spec('a')
        bound=execution.file_identity
        a=self.root/'RESULT.json'
        a.write_bytes(b'X')
        for n in ('stdout.txt','stderr.txt'):
            (self.root/n).touch(exist_ok=False)
        ingress=self.root/'INPUT.json'
        ingress.write_bytes(execution.json_bytes(dict(attempt_identity=ADMISSION,role='a',allocation={'work':5})))
        final=self.root/'FINAL.json'
        receipt=dict(attempt_identity=ADMISSION,role='a',charges={'work':1},files={a.name:bound(a)},status='SEALED')
        native=dict(exit_code=0,reason=None,drained=True,actual={k:0 for k in LIMIT.__dataclass_fields__})
        final.write_bytes(execution.json_bytes(receipt))
        classify=lambda n:execution.classify_receipt(self.root,ADMISSION,model,n,LIMIT)
        self.assertEqual(classify(native)['charged'],{'work':1})
        original=ingress.read_bytes()
        ingress.write_bytes(original.replace(b'"work":5',b'"work":4'))
        self.assertEqual(classify(native)['status'],'UNSEALED')
        ingress.write_bytes(original)
        for k in LIMIT.__dataclass_fields__:
            altered=native|{'actual':native['actual']|{k:getattr(LIMIT,k)+1}}
            self.assertEqual(classify(altered)['status'],'CAP_EXCEEDED')
            self.assertEqual(classify(altered)['charged'],{'work':5})
        checks=(dict(drained=False),dict(exit_code=False),dict(reason='worker interruption'),dict(exit_code=1))
        for changes in checks:
            self.assertEqual(classify(native|changes)['status'],'UNSEALED')
        for corrupted in (receipt|{'role':'A'},receipt|{'charges':{'work':True}},
                        receipt|{'files':{a.name:bound(a)|{'bytes':True}}}):
            final.write_bytes(execution.json_bytes(corrupted))
            self.assertEqual(classify(native)['charged'],{'work':5})
        final.write_bytes(b'{"role":"a","role":"b"}')
        self.assertEqual(classify(native)['status'],'UNSEALED')
        final.write_bytes(execution.json_bytes(receipt))
        a.write_bytes(b'Y')
        self.assertEqual(classify(native)['status'],'UNSEALED')
        with self.assertRaisesRegex(ValueError,'headroom'):
            execution.validate_window(replace(WINDOW,reserve_write=LIMIT.write_bytes))
        actual={k:0 for k in LIMIT.__dataclass_fields__}
        actual['output_bytes']=WINDOW.shared.output_bytes-10
        actual['write_bytes']=WINDOW.shared.write_bytes-10
        t=execution.footered(dict(actual=actual,status='SEALED',over=[]),WINDOW)
        self.assertEqual(t['terminal_bytes'],len(execution.json_bytes(t)))
        self.assertEqual(t['status'],'CAP_EXCEEDED')
        self.assertEqual(t['final_charged']['output_bytes'],actual['output_bytes']+t['terminal_bytes'])

    def test_original_optional_metadata(self):
        graph={'vertices':['s:0','s:1'],'edges':[['s:0','s:1']]}
        absent=execution.original_binding(graph)
        roles={'s:0':{'kind':'spine','section':0},'s:1':{'kind':'spine','section':1}}
        present=execution.original_binding(graph|{'spine':['s:0','s:1'],'profile':[[],[]],'roles':roles})
        self.assertEqual(present['graph']['spine'],['s:0','s:1'])
        self.assertNotEqual(absent['graph_digest'],present['graph_digest'])
        self.assertNotIn('spine',absent['graph'])
        with self.assertRaises(ValueError):
            execution.original_binding(graph|{'spine':['s:0','s:1'],'profile':[[],[]]})
        with self.assertRaises(ValueError):
            execution.original_binding(graph|{'spine':['invented']})

    def test_qualification_identity_and_shadow_rejection(self):
        modules=self.root/'modules'
        modules.mkdir()
        solver=modules/'component.py'
        solver.write_text('a=1')
        independent=self.root/'review'
        independent.write_text('fixed engineering fixture review locator')
        hardware=self.root/'executed'
        hardware.write_text('fixed engineering fixture receipt locator')
        files={'review':independent,'executed':hardware}
        capture=lambda:qualification.capture_execution_identity(files=files,import_roots={'tool':modules},
                    environment={'fixture_threads':1,'fixture_math':'none'})
        old=capture()
        scope=dict(dependencies=['runtime/python-executable'],import_roots=['tool'],environment=['fixture_threads'],
            controls=['shadow-adverse'],reviews=['review'],evidence=['executed'],invalidation_conditions=['new loadable input'])
        record=dict(schema=1,record_id='SUPPORT-001',capture=old,scopes={'python':scope,'unrelated':scope|{'import_roots':[]}})
        compare=lambda cur:qualification.compare_applicability(record,cur,['python','unrelated','untested'])['scopes']
        self.assertEqual(compare(old)['python']['status'],'IDENTITY_MATCH')
        (modules/'shadow.py').write_text('shadow=True')
        changed=compare(capture())
        self.assertEqual(changed['python']['status'],'AFFECTED')
        self.assertEqual(changed['python']['dependencies_changed'],['import-root/tool/shadow.py'])
        self.assertEqual(changed['unrelated']['status'],'IDENTITY_MATCH')
        self.assertEqual(changed['untested']['status'],'UNQUALIFIED')
        drift=compare(old|{'environment':old['environment']|{'fixture_threads':True}})
        self.assertEqual(drift['python']['environment_changed'],['fixture_threads'])
        (modules/'shadow.py').unlink()
        (modules/'startup.pth').write_text('fixture; not executed')
        self.assertEqual(compare(capture())['python']['dependencies_changed'],['import-root/tool/startup.pth'])
        copy=self.root/'same-modules-elsewhere'
        copy.mkdir()
        (copy/'component.py').write_text('a=1')
        moved=qualification.capture_execution_identity(files=files,import_roots={'tool':copy},
                environment={'fixture_threads':1,'fixture_math':'none'})
        self.assertEqual(compare(moved)['python']['environment_changed'],['ordered_declared_import_roots'])
        differently_ordered=old|{'environment':old['environment']|{'ordered_runtime_sys_path':['B','A']}}
        self.assertEqual(compare(differently_ordered)['python']['environment_changed'],['ordered_runtime_sys_path'])
        if os.name=='nt':
            dll=old['identity']['runtime/python-dll']
            altered=old|{'identity':old['identity']|{'runtime/python-dll':dll|{'sha256':'0'*64}}}
            self.assertEqual(compare(altered)['unrelated']['dependencies_changed'],['runtime/python-dll'])

    @unittest.skipUnless(os.name=='nt','Native Job fixtures are executed on Windows')
    def test_native_seals_and_archive(self):
        plan=self.prepare(spec('F00:z0'),spec('Q%:é'))
        with self.assertRaisesRegex(ValueError,'admission'):
            execution.run_attempt(plan,WINDOW,expected_binding='0'*64)
        minimal=execution.minimum_receipt_reserve(plan,WINDOW)
        with self.assertRaisesRegex(ValueError,'terminal fallback'):
            execution.run_attempt(plan,replace(WINDOW,reserve_output=minimal-1),expected_binding=ADMISSION)
        self.assertFalse((plan.directory/'DISPATCHED.json').exists())
        result=execution.run_attempt(plan,WINDOW,expected_binding=ADMISSION)
        fact('two sealed workers',result)
        self.assertEqual(result['status'],'SEALED',result)
        self.assertEqual(set(result['outcomes']),{'F00:z0','Q%:é'})
        self.assertEqual(result['active_processes'],0)
        self.assertEqual(result['terminal_bytes'],(plan.directory/'NATIVE_FINAL.json').stat().st_size)
        self.assertEqual(result['peak'],2)
        with self.assertRaises(ValueError):
            execution.run_attempt(plan,WINDOW,expected_binding=ADMISSION)
        archive=self.root/'custody.zip'; inventory=self.root/'custody.json'
        terminal=plan.directory/'NATIVE_FINAL.json'
        complete=terminal.read_bytes()
        for defective in (dict(attempt_identity=plan.identity,active_processes=0),
                           result|{'active_processes':False},result|{'outcomes':{}}):
            if 'actual' in defective:
                defective=execution.footered(defective,WINDOW)
            terminal.write_bytes(execution.json_bytes(defective))
            with self.assertRaisesRegex(ValueError,'terminal receipt|role partition'):
                execution.seal_archive(plan,archive,inventory,staging_bytes=4*MIB,minimum_free_bytes=64*MIB)
            self.assertFalse(archive.exists() or inventory.exists())
        terminal.write_bytes(complete)
        retained=plan.directory/'role-F00%3Az0'/'RESULT.json'
        original=retained.read_bytes()
        retained.write_bytes(original[::-1])
        with self.assertRaisesRegex(ValueError,'role artifacts changed'):
            execution.seal_archive(plan,archive,inventory,staging_bytes=4*MIB,minimum_free_bytes=64*MIB)
        self.assertFalse(archive.exists() or inventory.exists())
        retained.write_bytes(original)
        with self.assertRaisesRegex(ValueError,'staging'):
            execution.seal_archive(plan,archive,inventory,staging_bytes=128,minimum_free_bytes=64*MIB)
        record=execution.seal_archive(plan,archive,inventory,staging_bytes=4*MIB,minimum_free_bytes=64*MIB)
        self.assertEqual(record,json.loads(inventory.read_bytes()))
        self.assertIn('role-F00%3Az0/FINAL.json',record['members'])
        with self.assertRaises(ValueError):
            execution.seal_archive(plan,archive,inventory,staging_bytes=4*MIB,minimum_free_bytes=64*MIB)

    @unittest.skipUnless(os.name=='nt','Native Job fixtures are executed on Windows')
    def test_native_stop_memory_cpu_write_and_child(self):
        # Same local, explicit caps per attempt, with zero scientific allocation.
        for number,mode in enumerate(('memory','compute','writer','child','wrong','extra','vanish','wait')):
            plan=self.prepare(spec(mode,mode),attempt=f'F{number}')
            worker=replace(LIMIT,wall_ms=600) if mode=='wait' else LIMIT
            if mode=='writer':
                worker=replace(worker,output_bytes=2*MIB)
            window=replace(WINDOW,worker=worker)
            receipt=execution.run_attempt(plan,window,expected_binding=ADMISSION)
            fact(mode,receipt)
            verdict=receipt['outcomes'][mode]
            if mode=='memory':
                self.assertEqual(verdict['status'],'SEALED',receipt)
                self.assertIn(b'denied',(plan.directory/execution.role_component(mode)/'RESULT.json').read_bytes())
            else:
                self.assertEqual(verdict['status'],'UNSEALED',receipt)
                self.assertEqual(verdict['charged'],{'work':5})
            native=json.loads((plan.directory/execution.role_component(mode)/'NATIVE.json').read_bytes())
            if mode in ('compute','writer','child','wait'):
                expected={'compute':'cpu_ms stop threshold','writer':'write_bytes stop threshold',
                          'child':'descendants remained after parent exit','wait':'wall_ms stop threshold'}
                self.assertEqual(native['reason'],expected[mode],native)
            self.assertEqual(receipt['active_processes'],0)

    @unittest.skipUnless(os.name=='nt','Native Job fixtures are executed on Windows')
    def test_interrupt_before_dispatch_during_dispatch_and_launch_failure(self):
        plan=self.prepare(spec('first','wait'),spec('waiting'))
        report=execution.run_attempt(plan,WINDOW,expected_binding=ADMISSION,observe_stop=lambda:True)
        fact('pre-dispatch operator stop',report)
        self.assertEqual(report['unentered'],['first','waiting'])
        self.assertEqual(report['outcomes'],{})
        one=replace(WINDOW,workers=1)
        plan=self.prepare(spec('first','wait'),spec('waiting'),attempt='R1')
        report=execution.run_attempt(plan,one,expected_binding=ADMISSION,
                observe_stop=lambda:(plan.directory/'role-first/ready').is_file())
        fact('in-dispatch operator stop',report)
        self.assertEqual(report['unentered'],['waiting'])
        self.assertEqual(report['outcomes']['first']['status'],'UNSEALED')
        plan=self.prepare(spec('absent'),spec('waiting'),attempt='R2')
        with patch.object(execution.subprocess,'Popen',side_effect=OSError('fixed launch error')):
            report=execution.run_attempt(plan,one,expected_binding=ADMISSION)
        fact('launch failure',report)
        self.assertEqual(report['unentered'],['waiting'])
        self.assertEqual(report['outcomes']['absent']['status'],'UNSEALED')
        self.assertEqual(report['active_processes'],0)

    @unittest.skipUnless(os.name=='nt','Native Job fixtures are executed on Windows')
    def test_exceptional_observer_drain_and_durable_outcome(self):
        for attempt,error in (('I',RuntimeError('fixed controller error')),('R1',KeyboardInterrupt())):
            plan=self.prepare(spec('first','wait'),spec('waiting'),attempt=attempt)

            def observer():
                if (plan.directory/'role-first/ready').is_file():
                    raise error

            result=execution.run_attempt(plan,replace(WINDOW,workers=1),expected_binding=ADMISSION,observe_stop=observer)
            fact(type(error).__name__,result)
            self.assertEqual(result['status'],'STOPPED',result)
            self.assertEqual(result['active_processes'],0)
            self.assertEqual(result['unentered'],['waiting'])
            self.assertEqual(result['outcomes']['first']['charged'],{'work':5})
            self.assertEqual(result,json.loads((plan.directory/'NATIVE_FINAL.json').read_bytes()))
        plan=self.prepare(spec('first','wait'),spec('waiting'),attempt='R2')
        original=execution.output_bytes
        failed=False

        def sample(path):
            nonlocal failed
            if path.name=='role-first' and not failed:
                failed=True
                raise FileNotFoundError('fixed simulated disappearance during artifact sampling')
            return original(path)

        with patch.object(execution,'output_bytes',side_effect=sample):
            result=execution.run_attempt(plan,replace(WINDOW,workers=1),expected_binding=ADMISSION)
        fact('artifact sampling fault',result)
        self.assertTrue(failed)
        self.assertEqual(result['status'],'STOPPED',result)
        self.assertEqual(result['outcomes']['first']['charged'],{'work':5})
        self.assertEqual(result['unentered'],['waiting'])
        self.assertEqual(result['active_processes'],0)

    @unittest.skipUnless(os.name=='nt','Native Job fixtures are executed on Windows')
    def test_drifted_code_fails_without_creation(self):
        worker=self.root/'local_adapter.py'
        worker.write_bytes(WORKER.read_bytes())
        initial=spec('planned')
        plan=self.prepare(replace(initial,command=(*initial.command[:3],str(worker),*initial.command[4:])))
        worker.write_bytes(b'raise RuntimeError("must never execute")\n')
        with self.assertRaisesRegex(ValueError,'Changed worker input'):
            execution.run_attempt(plan,WINDOW,expected_binding=ADMISSION)
        self.assertEqual([p.name for p in plan.directory.iterdir()],['ATTEMPT.json'])


if __name__=='__main__':
    unittest.main()
