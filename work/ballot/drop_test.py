from ballot.base import *
from ballot import combat,datafix,drop_probe
ar=src()
laboratory(sys.argv[1],drop_probe.inject(combat.apply(ar.read_file(code))),ar,datafix.apply(ar))
