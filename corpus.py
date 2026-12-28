"""Build locally from selected Python standard library documentation."""
import importlib, inspect, re

domains = {
    "Data structures": "collections collections.abc heapq bisect array queue itertools functools weakref graphlib enum dataclasses copy types",
    "Networking": "socket socketserver http.client http.server http.cookies urllib.parse urllib.request email.message ipaddress xmlrpc.client ftplib smtplib ssl selectors",
    "Concurrency": "threading multiprocessing multiprocessing.pool multiprocessing.connection concurrent.futures asyncio asyncio.events asyncio.transports asyncio.protocols contextvars sched subprocess signal",
    "Storage": "sqlite3 dbm shelve pickle json csv io pathlib shutil tempfile gzip tarfile zipfile mmap os.path configparser",
    "Algorithms": "math statistics random decimal fractions cmath difflib re string textwrap operator numbers dis ast"
}

def documents():
    seen = set()
    for domain, modules in domains.items():
        for name in modules.split():
            mod = importlib.import_module(name)
            for key, obj in inspect.getmembers(mod):
                if key.startswith('_') or not inspect.isroutine(obj) and not inspect.isclass(obj):
                    continue
                owner = getattr(obj, '__module__', '') or ''
                if owner.lstrip('_').split('.')[0] != name.split('.')[0] and key not in getattr(mod,'__all__',()):
                    continue
                items = [(key,obj)]
                if inspect.isclass(obj):
                    items.extend((key+'.'+k,v) for k,v in vars(obj).items() if not k.startswith('_'))
                for label, value in items:
                    doc = inspect.getdoc(value) if inspect.isroutine(value) or inspect.isclass(value) or isinstance(value,property) else ''
                    if not doc or len(doc)<90 or doc in seen:
                        continue
                    seen.add(doc)
                    yield dict(id=name+'.'+label,domain=domain,body=doc[:1600],
                               url='https://docs.python.org/3.13/library/'+name+'.html')

if __name__=='__main__':
    from collections import Counter
    print(Counter(d['domain'] for d in documents()))
