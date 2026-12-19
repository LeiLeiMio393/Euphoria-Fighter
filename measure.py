"""Optional local throughput check. Uses the real display path without the limiter."""
import argparse
import statistics
import time
from eufi import Viewer, pg


def run(count):
    start=time.perf_counter_ns
    begin=start()
    app=Viewer()
    print('load %.1f ms; SDL %s, %s' % ((start()-begin)/1e6,pg.display.get_driver(),app.view.area.size))
    data=[]
    cpu=time.process_time()
    for i in range(count):
        if i%60==0:
            if pg.event.get(pg.QUIT):
                break
            pg.event.clear()
        if i%137==0:
            app.show.location(1)
        if i%193==0:
            app.show.select(0,1)
        if i%311==0:
            app.show.select(1,-1)
        a=start()
        app.show.advance(1)
        b=start()
        source=app.screen.paint(app.show)
        c=start()
        app.view.present(source)
        d=start()
        data.append(((b-a)/1e6,(c-b)/1e6,(d-c)/1e6,(d-a)/1e6))
    print('rendered',len(data),'frames, %.2f seconds of process CPU' % (time.process_time()-cpu))
    if not data:
        return
    for name,t in zip(('update','blit','scale/flip','combined'),zip(*data)):
        samples=sorted(t)
        print('%10s (ms) mean %.4f  p95 %.4f  p99 %.4f  max %.4f' %
              (name,statistics.mean(t),samples[int(.95*len(t))],samples[int(.99*len(t))],samples[-1]))
    print('over 16.67 ms:',sum(r[-1]>1000/60 for r in data))
    try:
        import resource
        print('ru_maxrss (platform units):',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    except ImportError:
        pass


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--frames',type=int,default=3600)
    try:
        run(cli.parse_args().frames)
    finally:
        pg.quit()
