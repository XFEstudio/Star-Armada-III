from ballot.base import *
from ballot import combat,datafix,data_mech
ar=src()
laboratory(sys.argv[1],data_mech.inject(combat.apply(ar.read_file(code))),ar,datafix.apply(ar))
