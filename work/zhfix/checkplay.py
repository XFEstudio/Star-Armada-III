from modes.test_game import *
class BackgroundSession(Session):
    folder_now=None
    def request(self,**kwargs):
        r=super().request(**kwargs)
        if 'observation' in kwargs:
            n=r.observation.observation.game_loop
            if n in (64,448,544,640,800):
                time.sleep(.6)
                self.capture_window(self.folder_now/('extra-%s'%n))
        return r
if __name__=='__main__':
    build=Path('work/zhfix')/sys.argv[1]
    prefix=sys.argv[2]
    sess=BackgroundSession(entry(prefix))
    try:
        sess.connect()
        for code in sys.argv[3:]:
            sess.folder_now=entry(prefix+'-'+code)
            play(sess,sess.folder_now,(build if code=='main' else build/'fixtures'/code)/dst.name,code)
    finally:sess.close()
