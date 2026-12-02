import socket
import urllib.request
import urllib.error
import json
import os
import ipaddress
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 3000
PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public')

# Only the two ROAP endpoints the client uses may be proxied
ALLOWED_ENDPOINTS = {'auth', 'command'}
PRIVATE_NETS = [ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')]


def is_private_ipv4(ip):
    """Only forward to private (LAN) IPv4 addresses so the proxy can't reach arbitrary hosts."""
    try:
        addr = ipaddress.IPv4Address(ip)
    except (ipaddress.AddressValueError, ValueError):
        return False
    return any(addr in net for net in PRIVATE_NETS)


class ProxyHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def do_GET(self):
        if self.path == '/api/discover':
            self.discover_tv()
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/tv':
            self.proxy_tv()
        else:
            self.send_error(404, "Not Found")

    def discover_tv(self):
        msg = (
            'M-SEARCH * HTTP/1.1\r\n'
            'HOST: 239.255.255.250:1900\r\n'
            'MAN: "ssdp:discover"\r\n'
            'MX: 3\r\n'
            'ST: urn:schemas-upnp-org:device:MediaRenderer:1\r\n\r\n'
        )
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(3.0)
        
        tv_ip = None
        try:
            sock.sendto(msg.encode('utf-8'), ('239.255.255.250', 1900))
            while True:
                data, addr = sock.recvfrom(1024)
                response = data.decode('utf-8')
                if 'LG' in response or 'NetCast' in response or 'roap' in response.lower():
                    tv_ip = addr[0]
                    break
        except socket.timeout:
            pass
        finally:
            sock.close()

        if tv_ip:
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'ip': tv_ip}).encode('utf-8'))
        else:
            self.send_response(404)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': 'No LG TV found on network'}).encode('utf-8'))

    def send_json(self, status, payload):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode('utf-8'))

    def proxy_tv(self):
        # Require a JSON content type: this forces a CORS preflight, so other websites
        # can't send commands to the TV through this server from a visitor's browser
        content_type = self.headers.get('Content-Type', '').split(';')[0].strip().lower()
        if content_type != 'application/json':
            self.send_json(415, {'error': 'Content-Type must be application/json'})
            return

        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            ip = data.get('ip')
            endpoint = data.get('endpoint')
            xml_payload = data.get('xml')
            
            if not isinstance(ip, str) or not isinstance(endpoint, str) or not isinstance(xml_payload, str) or not xml_payload:
                self.send_json(400, {'error': 'Missing ip, endpoint, or xml payload'})
                return
            if endpoint not in ALLOWED_ENDPOINTS:
                self.send_json(400, {'error': 'Invalid endpoint'})
                return
            if not is_private_ipv4(ip):
                self.send_json(400, {'error': 'IP must be a private LAN IPv4 address'})
                return

            url = f"http://{ip}:8080/roap/api/{endpoint}"
            
            req = urllib.request.Request(
                url, 
                data=xml_payload.encode('utf-8'),
                headers={'Content-Type': 'application/atom+xml'},
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=5) as response:
                result = response.read()
                
            self.send_response(200)
            self.send_header('Content-Type', 'application/xml')
            self.end_headers()
            self.wfile.write(result)
            
        except urllib.error.HTTPError as e:
            # Pass the TV's status through so the client can detect expired sessions (401)
            self.send_json(e.code, {'error': str(e)})
        except Exception as e:
            self.send_json(500, {'error': str(e)})

if __name__ == '__main__':
    print(f"NetCastApp proxy server running on http://0.0.0.0:{PORT}")
    server = ThreadingHTTPServer(('0.0.0.0', PORT), ProxyHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()
