from fleet.base import *
from fleet import bugs,bug_probe
ar=src()
mod=bugs.apply(ar)
if sys.argv[1].endswith("B"):mod.update(bug_probe.fixture(ar))
laboratory(sys.argv[1],bug_probe.inject(ar.read_file(code)),ar,mod)