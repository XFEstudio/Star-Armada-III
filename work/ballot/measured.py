from ballot.base import *
from ballot.data_probe import inject
ar=src()
laboratory(sys.argv[1],inject(ar.read_file(code)),ar)
