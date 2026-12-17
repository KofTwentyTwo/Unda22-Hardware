import unittest
import stack

class Planner(unittest.TestCase):
    def test_examples(self):
        for name, rows in stack.spec['layouts'].items():
            self.assertLessEqual(stack.plan(rows)['allocation_mA'],3500,name)
    def test_rack(self):
        plan=stack.plan(stack.spec['layouts']['rack'])
        self.assertEqual(plan['pitch_mm'],[440,133.35])
        self.assertEqual(plan['allocation_mA'],3500)
        self.assertEqual(plan['power_ports']['J7'],['Amp',1600])
    def test_standalone(self):
        self.assertEqual(stack.plan([['VU']])['power_ports'],{})
    def test_reject(self):
        for rows in ([],[[]],[['Amp','Power','Core']],[['VU','VU']],[['Monitor']],[['Unknown']]):
            with self.assertRaises(ValueError):stack.plan(rows)

if __name__=='__main__':unittest.main()
