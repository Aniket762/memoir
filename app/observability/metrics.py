'''
In-Process metrics for golden signals in Promethus
'''
from __future__ import annotations
from collections import defaultdict

class Metrics:
    def __init__(self)->None:
        # (route,method,status) -> count
        self._requests: dict[tuple[str,str,int],int] = defaultdict(int)

        #(route,method) -> (total_seconds, count) for avg rtt
        self._latency: dict[tuple[str,str],tuple[float,int]] = defaultdict(lambda: (0.0,0))

        #free-form counters, rate_limited_total, idempotent_hits_total
        self._counters: dict[str,str] = defaultdict(int)


    def observe_request(self, route:str, method:str, status:int, duration_s:float)->None:
        self._requests[(route,method,status)] +=1
        total, count = self._latency[(route,method)]
        self._latency[(route,method)] = (total+duration_s, count+1)

    def incr(self, name:str, amount:int=1)->str:
        self._counters[name]+=amount

    def render_prometheus(self)->str:
        '''
        emit prometheus text exposition format
        '''
        lines: list[str]=[]

        lines.append("# TYPE memoir_requests_total counter")
        for (route, method, status), count in sorted(self._requests.items()):
            lines.append(
                f'memoir_requests_total{{route="{route}", method="{method}"}}'
                f' status="{status} {count}'
            )

        lines.append("# TYPE memoir_requests_total counter")
        for (route,method),(total,count) in sorted(self._latency.items()):
            avg = total/count if count else 0.0
            lines.append(
                f'memoir_request_latency_seconds_avg {{route="{route}"}}'
                f'method="{method}" {avg:.6f}'
            )

        for name, value in sorted(self._counters.items()):
            lines.append(f'#TYPE memoir_{name} counter')
            lines.append(f'memoir_{name} {value}')

        return "\n".join(lines) + "\n"


metrics = Metrics()