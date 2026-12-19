import importlib.util
import unittest
from pathlib import Path
SPEC=importlib.util.spec_from_file_location('kd_mcp',Path(__file__).parents[1]/'mcp_server.py')
mod=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)
class SafetyTests(unittest.TestCase):
 def test_rejects_outside_home(self):
  with self.assertRaises(ValueError): mod.safe('/etc/passwd')
 def test_rejects_unapproved_command(self):
  with self.assertRaises(ValueError): mod.call('run_command',{'command':'bash -c echo'})
 def test_rejects_shell_operators(self):
  with self.assertRaises(ValueError): mod.call('run_command',{'command':'ls; whoami'})
 def test_tool_catalog(self): self.assertEqual(len(mod.TOOLS),5)
if __name__=='__main__': unittest.main()