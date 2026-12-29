from unittest.mock import patch, MagicMock
import pickle
from summarizer import MODEL
from sources import fetch,pdf
from streamlit.testing.v1 import AppTest
import fitz
doc=fitz.open()
doc.new_page().insert_text((50,50),"Sales rose by 20 percent. Revenue grew in India.")
assert "20 percent" in pdf(doc.tobytes())
response=MagicMock(status=200)
response.read.return_value=b'<nav>Home</nav><article><p>Sales rose. Revenue grew.</p></article>'
with patch('sources.socket.getaddrinfo',return_value=[(0,0,0,0,('8.8.8.8',443))]),patch('sources.urllib3.HTTPSConnectionPool') as pool:
    pool.return_value.urlopen.return_value.__enter__.return_value=response
    assert fetch("https://example.org")=="Sales rose. Revenue grew."
at=AppTest.from_file('app.py',default_timeout=25).run()
at.radio[0].set_value("PDF upload").run()
assert at.get('file_uploader')
at.radio[0].set_value("Paste text").run()
at.text_area[0].set_value("Sales rose. Revenue grew. Costs fell. Margins improved. Exports doubled. Hiring slowed.")
at.slider[0].set_value(3)
at.button[0].click().run()
assert len(at.session_state.result[1])==3 and at.get('download_button') and not at.exception
print('Passed')
