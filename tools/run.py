import sys; sys.path.insert(0, sys.argv[1]); a = sys.argv[2:]; sys.argv = ['more.py'] + a; exec(open(sys.path[0] + '/more.py').read())
