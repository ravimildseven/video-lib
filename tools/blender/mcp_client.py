# Talk to the add-on the way the MCP server does: one JSON command per request over TCP 9876.
import json, socket, sys, time
def cmd(t, params=None, timeout=900):
    s = socket.create_connection(("localhost", 9876), timeout=timeout)
    s.sendall(json.dumps({"type": t, "params": params or {}}).encode())
    buf = b""
    while True:
        chunk = s.recv(65536)
        if not chunk: break
        buf += chunk
        try: r = json.loads(buf); s.close(); return r
        except ValueError: pass
    return json.loads(buf)
for i in range(60):
    try: socket.create_connection(("localhost", 9876), timeout=1).close(); break
    except OSError: time.sleep(1)
print("ping:", cmd("ping"))
info = cmd("get_scene_info"); print("scene:", json.dumps(info)[:300])
code = open(sys.argv[1]).read()
t0 = time.time(); r = cmd("execute_code", {"code": code}); print("execute_code:", json.dumps(r)[:400], f"({time.time()-t0:.1f}s)")
