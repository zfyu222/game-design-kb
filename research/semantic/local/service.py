"""使用本机 llama.cpp，模型随进程退出。查询只走回环接口。"""
import contextlib
import hashlib
import http.client
import json
import math
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time

HASH = '22c9979ce4fbcdc5acdc310c6641c32797eff1aa980b8f7a2db8a8ea23429a48'
HOST = '127.0.0.1'


def ordered(result, n):
    scores = [None] * n
    for r in result['results']:
        i, score = r['index'], r['relevance_score']
        if type(i) != int or not 0 <= i < n or scores[i] is not None or not math.isfinite(score):
            raise ValueError('重排结果无效')
        scores[i] = score
    if None in scores:
        raise ValueError('缺少文档评分')
    return scores


@contextlib.contextmanager
def session(folder, filename, digest, flags, timeout=30):
    model = folder / filename
    with model.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError('模型文件指纹不符')
    token = secrets.token_hex(32)
    with socket.socket() as s:
        s.bind((HOST, 0))
        port = s.getsockname()[1]

    def call(path, payload=None):
        con = http.client.HTTPConnection(HOST, port, timeout=timeout)
        try:
            con.request('GET' if payload is None else 'POST', path,
                        None if payload is None else json.dumps(payload, ensure_ascii=False).encode(),
                        {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
            r = con.getresponse()
            body = r.read()
            if r.status == 503 and path == '/health':
                return False
            if r.status != 200:
                raise RuntimeError(str(r.status) + ' ' + body.decode()[:250])
            return json.loads(body)
        finally:
            con.close()

    cmd = [folder / 'b13435' / 'llama-server.exe', '-m', model, '--host', HOST,
           '--port', str(port), '--api-key', token, '--no-webui', '-ngl', '99', *flags]
    with tempfile.TemporaryFile() as logs:
        p = subprocess.Popen(cmd, stdout=logs, stderr=logs, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                if p.poll() is not None:
                    logs.seek(0)
                    raise RuntimeError(logs.read().decode(errors='replace')[-1200:].replace(token, '***'))
                try:
                    ready = call('/health')
                except ConnectionRefusedError:
                    ready = False
                if ready:
                    yield call
                    return
                time.sleep(.1)
            raise TimeoutError('模型启动超时')
        finally:
            if p.poll() is None:
                p.terminate()
                p.wait(timeout=10)


@contextlib.contextmanager
def server(folder):
    flags = ['--reranking', '--pooling', 'rank', '-np', '4', '-c', '4096',
             '-b', '2048', '-ub', '2048']
    with session(folder, 'rerank.gguf', HASH, flags) as call:
        def score(query, docs):
            payload = dict(query=query, documents=docs, top_n=len(docs))
            return ordered(call('/v1/rerank', payload), len(docs))
        yield score


if __name__ == '__main__':
    import sys
    with server(Path(sys.argv[1])) as run:
        for q in ['如何解释技能冷却时间？', '怎样调整关卡里的难度？']:
            print(run(q, ['改变每一关的敌人数量，可以调整关卡难度。', '跟画师商量改配色。', '冷却决定同一个技能要等多久才能再次释放。']))
