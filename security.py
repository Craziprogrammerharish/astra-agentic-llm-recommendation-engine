import os,time,threading
from collections import defaultdict,deque
class Budget:
    def __init__(self, hourly=5,daily=15,global_daily=40):
        self.hourly=hourly; self.daily=daily; self.global_daily=global_daily; self.lock=threading.Lock(); self.clients=defaultdict(deque); self.calls=deque()
    def admit(self,client,now=None):
        now=time.time() if now is None else now
        with self.lock:
            for k,q in list(self.clients.items()):
                while q and q[0]<=now-86400:q.popleft()
                if not q:del self.clients[k]
            while self.calls and self.calls[0]<=now-86400:self.calls.popleft()
            q=self.clients.get(client,deque())
            if len(self.calls)>=self.global_daily or len(q)>=self.daily or sum(t>now-3600 for t in q)>=self.hourly:return False
            self.clients[client]=q;q.append(now);self.calls.append(now);return True
