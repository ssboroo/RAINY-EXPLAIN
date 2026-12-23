"""Loopback SMTP/TLS integration. No external connections or real customer data."""
import unittest,tempfile,threading,socket,ssl,datetime as dt,email,email.policy
from unittest.mock import patch
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
from issuer6 import deliver,issue,Ed25519PrivateKey,connect
from serial6 import machine_code

class Loopback(unittest.TestCase):
    def test_secure_mail(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home=Path(tmp.name)
        key=ec.generate_private_key(ec.SECP256R1())
        name=x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME,'localhost')])
        now=dt.datetime.now(dt.timezone.utc)
        cert=(x509.CertificateBuilder().issuer_name(name).subject_name(name).public_key(key.public_key())
              .serial_number(x509.random_serial_number()).not_valid_before(now-dt.timedelta(days=1))
              .not_valid_after(now+dt.timedelta(days=1)).add_extension(x509.SubjectAlternativeName([x509.DNSName('localhost')]),False)
              .sign(key,hashes.SHA256()))
        (home/'cert.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        (home/'test.pem').write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        server=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server.load_cert_chain(home/'cert.pem',home/'test.pem')
        client=ssl.create_default_context(cafile=str(home/'cert.pem'))
        signer=Ed25519PrivateKey.generate()
        for mode in (465,587):
            with self.subTest(port=mode),socket.socket() as listener:
                listener.bind(('127.0.0.1',0));listener.listen();listener.settimeout(8)
                order=issue(home,signer,'TEST'+str(mode),'buyer@example.org',machine_code(b'studio'),6,True)
                received=[]
                def serve():
                    raw,_=listener.accept()
                    raw.settimeout(8)
                    conn=server.wrap_socket(raw,server_side=True) if mode==465 else raw
                    f=conn.makefile('rb')
                    conn.sendall(b'220 localhost\r\n')
                    try:
                        while True:
                            line=f.readline()
                            if not line:break
                            verb=line.split()[0].upper()
                            if verb==b'EHLO':
                                conn.sendall(b'250-localhost\r\n250 AUTH PLAIN\r\n' if isinstance(conn,ssl.SSLSocket) else b'250-localhost\r\n250 STARTTLS\r\n')
                            elif verb==b'STARTTLS':
                                conn.sendall(b'220 Begin TLS\r\n');f.close()
                                conn=server.wrap_socket(conn,server_side=True);f=conn.makefile('rb')
                            elif verb==b'AUTH':
                                assert isinstance(conn,ssl.SSLSocket)
                                conn.sendall(b'235 ok\r\n')
                            elif verb==b'DATA':
                                conn.sendall(b'354 data\r\n')
                                while True:
                                    part=f.readline()
                                    if not part or part==b'.\r\n':break
                                    received.append(part)
                                conn.sendall(b'250 queued\r\n')
                            elif verb==b'QUIT':
                                conn.sendall(b'221 bye\r\n');break
                            else:conn.sendall(b'250 ok\r\n')
                    finally:f.close();conn.close()
                thread=threading.Thread(target=serve,daemon=True);thread.start()
                dial=socket.create_connection
                def local(address,*a,**kw):
                    self.assertEqual(address,('localhost',mode))
                    return dial(listener.getsockname(),*a,**kw)
                with patch('socket.create_connection',local),patch('ssl.create_default_context',return_value=client):
                    deliver(home,order,'localhost',mode,'seller@example.org','test-only')
                thread.join(8)
                self.assertFalse(thread.is_alive())
                m=email.message_from_bytes(b''.join(received),policy=email.policy.default)
                self.assertIn(order['serial'],m.get_body().get_content())
                self.assertEqual(m['To'],'buyer@example.org')
                self.assertEqual(next(m.iter_attachments()).get_payload(decode=True).decode(),order['serial'])
                db=connect(home)
                try:self.assertTrue(db.execute('SELECT sent FROM orders WHERE ref=?',(order['ref'],)).fetchone()[0])
                finally:db.close()
