"""Orders API - small stdlib-only service for the Azure DevOps capstone."""
import json, os, time
from http.server import BaseHTTPRequestHandler, HTTPServer
START=time.time()
ORDERS=[{"id":1,"item":"keyboard","status":"shipped"},{"id":2,"item":"monitor","status":"processing"}]
def health():
    return {"status":"healthy","service":"orders-api","version":os.getenv("APP_VERSION","1.0.0"),"environment":os.getenv("ENVIRONMENT","local"),"uptime_seconds":round(time.time()-START,1)}
def list_orders(): return {"orders":ORDERS,"count":len(ORDERS)}
def get_order(oid):
    for o in ORDERS:
        if o["id"]==oid: return o
    return None
class Handler(BaseHTTPRequestHandler):
    def _send(self,code,payload):
        body=json.dumps(payload).encode()
        self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path in ("/health","/healthz"): self._send(200,health())
        elif self.path=="/ready": self._send(200,{"status":"ready"})
        elif self.path=="/api/orders": self._send(200,list_orders())
        elif self.path.startswith("/api/orders/"):
            try: oid=int(self.path.rsplit("/",1)[1])
            except ValueError: self._send(400,{"error":"invalid order id"}); return
            o=get_order(oid); self._send(200,o) if o else self._send(404,{"error":"order not found"})
        elif self.path=="/": self._send(200,{"service":"orders-api","endpoints":["/health","/ready","/api/orders","/api/orders/{id}"]})
        else: self._send(404,{"error":"not found"})
    def log_message(self,fmt,*args): print(fmt%args,flush=True)
if __name__=="__main__":
    port=int(os.getenv("PORT","8080")); print(f"orders-api listening on {port}",flush=True); HTTPServer(("0.0.0.0",port),Handler).serve_forever()
