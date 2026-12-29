import socket
import ipaddress
import io
from urllib.parse import urlsplit, urljoin, quote
import urllib3
from bs4 import BeautifulSoup
from pypdf import PdfReader

LIMIT = 15 * 1024**2

def pdf(data):
    if len(data)>LIMIT:
        raise ValueError("Choose a PDF under 15 MB.")
    doc = PdfReader(io.BytesIO(data))
    if doc.is_encrypted:
        raise ValueError("Upload an unlocked PDF.")
    if len(doc.pages)>150:
        raise ValueError("Split the document into sections of up to 150 pages.")
    pages = [' '.join((page.extract_text() or '').split()) for page in doc.pages]
    if not any(pages):
        raise ValueError("No selectable text found. Run OCR on scanned pages first.")
    return '\n\n'.join(pages)

def article(data):
    soup = BeautifulSoup(data, 'html.parser')
    for tag in soup.select('script,style,nav,footer,aside,form,noscript'):
        tag.decompose()
    body = soup.find('article') or soup.find('main') or soup.body or soup
    return '\n\n'.join(p.get_text(' ',strip=True) for p in body.find_all('p'))

def fetch(url):
    for _ in range(5):
        u = urlsplit(url.strip())
        secure = u.scheme == 'https'
        port = 443 if secure else 80
        if u.scheme not in ('http','https') or not u.hostname or u.username is not None or u.port not in (None,port):
            raise ValueError("Enter a public http:// or https:// URL.")
        host = u.hostname.encode('idna').decode()
        # Pin the connection to a validated IPv4 address on every redirect.
        ip = socket.getaddrinfo(host,port,socket.AF_INET,socket.SOCK_STREAM)[0][4][0]
        addr = ipaddress.ip_address(ip)
        if not addr.is_global or addr.is_multicast:
            raise ValueError("Only public websites are supported.")
        pool = (urllib3.HTTPSConnectionPool(ip,server_hostname=host,assert_hostname=host)
                if secure else urllib3.HTTPConnectionPool(ip))
        path = quote((u.path or '/') + ('?'+u.query if u.query else ''),safe="/?&=%:+,;@!$'()*~")
        with pool:
            with pool.urlopen('GET',path,headers={'Host':host,'Accept-Encoding':'identity'},
                              redirect=False,retries=False,timeout=12,preload_content=False) as r:
                if r.status in (301,302,303,307,308):
                    url = urljoin(url,r.headers['Location'])
                    continue
                if r.status != 200:
                    raise ValueError(f"Website returned HTTP {r.status}. Try pasting the text.")
                data = r.read(LIMIT+1,decode_content=False)
                if len(data)>LIMIT:
                    raise ValueError("Source exceeds 15 MB.")
                if data.startswith(b'%PDF'):
                    return pdf(data)
                if 'text/plain' in r.headers.get('Content-Type',''):
                    return data.decode('utf8','replace')
                return article(data)
    raise ValueError("Too many redirects.")
