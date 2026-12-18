"""Check the operator probe without accessing any desktop or real profile."""

import sys
from pathlib import Path
import subprocess
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "physical"))
from endurance import sample


class Observer(unittest.TestCase):
    def test_private_child_lifetime(self):
        process = subprocess.Popen(
            [
                sys.executable,
                "-c",
                """
import subprocess,sys
p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])
try:
    print('ready',flush=True)
    input()
finally:
    p.terminate()
    p.wait()
print('closed',flush=True)
input()
""",
            ],
            stdout=subprocess.PIPE,
            stdin=subprocess.PIPE,
            text=True,
        )
        with process:
            try:
                self.assertEqual(process.stdout.readline().strip(), "ready")
                loaded = sample(process.pid)
                self.assertEqual(loaded["processes"], 2)
                self.assertGreater(loaded["rssMiB"], 0)
                self.assertEqual(loaded["inaccessible"], 0)
                process.stdin.write("close\n")
                process.stdin.flush()
                self.assertEqual(process.stdout.readline().strip(), "closed")
                self.assertEqual(sample(process.pid)["processes"], 1)
                process.stdin.write("done\n")
                process.stdin.flush()
                self.assertEqual(process.wait(timeout=5), 0)
            finally:
                process.stdin.close()


if __name__ == "__main__":
    unittest.main()
