"""Gets your character from pathofexile.com, so that a new plan always starts from what you have now.
You log in once in your browser. That login can only read characters, and the site ends it after 7 days. It is kept on this PC, locked to your Windows account.
Every program needs its own client id from Grinding Gear Games for this. Put it in client.txt in the data folder. Without that file nothing here is used.
python respec/connect.py OUT.json "Character name" """
import base64,ctypes,hashlib,http.server,json,os,re,secrets,sys,time,urllib.error,urllib.parse as up,urllib.request as ur,webbrowser
DATA=os.path.join(os.environ['LOCALAPPDATA'],'PoE2Respec'); SITE='https://www.pathofexile.com/oauth/'; SCOPE='account:characters'; PORTS=49082,49083,49084 # the ports belong to the client id
def patient(do,*a):
    """Windows does not replace a file while another program reads it, and does not open one that is just being replaced. Both take a moment, so try again."""
    for k in range(60):
        try: return do(*a)
        except PermissionError:
            if k==59: raise
            time.sleep(.05)
def swap(a,b): patient(os.replace,a,b)
def load(f): return patient(lambda:json.load(open(f,encoding='utf8')))
def client():
    try: return open(DATA+'/client.txt',encoding='utf8').read().split()[0]
    except (OSError,IndexError): return None
class Blob(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('p',ctypes.POINTER(ctypes.c_char))]
def lock(b,undo=False):
    """Windows itself locks and unlocks this. Another account, or another PC, cannot read it."""
    i,o=Blob(len(b),ctypes.cast(ctypes.create_string_buffer(b,len(b)),ctypes.POINTER(ctypes.c_char))),Blob(); f=getattr(ctypes.windll.crypt32,'CryptUnprotectData' if undo else 'CryptProtectData')
    if not f(ctypes.byref(i),None,None,None,None,1,ctypes.byref(o)): raise OSError('Windows could not lock or unlock the login')
    try: return ctypes.string_at(o.p,o.n)
    finally: ctypes.windll.kernel32.LocalFree(ctypes.cast(o.p,ctypes.c_void_p))
def saved():
    try: t=json.loads(lock(open(DATA+'/login.bin','rb').read(),True)); return t if t['end']>time.time()+60 else None
    except (OSError,ValueError,KeyError): return None
def save(q,end):
    t=dict(access=q['access_token'],refresh=q.get('refresh_token'),until=time.time()+q.get('expires_in',0),end=end); f=DATA+'/login.bin'; open(f+'.tmp','wb').write(lock(json.dumps(t).encode())); swap(f+'.tmp',f); return t
def ask(u,data=None,key=None):
    h={'User-Agent':'poe2-tool/1.0','Accept':'application/json',**({'Authorization':'Bearer '+key} if key else {})}; return json.load(ur.urlopen(ur.Request(u,data and up.urlencode(data).encode(),h),timeout=30))
def login(wait=300):
    """Opens the login page of the site in your browser, and waits for the answer on this PC only."""
    b=lambda x:base64.urlsafe_b64encode(x).rstrip(b'=').decode(); ver,state,got=b(secrets.token_bytes(32)),secrets.token_hex(16),{}
    class Page(http.server.BaseHTTPRequestHandler):
        def do_GET(s):
            q=dict(up.parse_qsl(up.urlparse(s.path).query)); ok=secrets.compare_digest(q.get('state',''),state) and ('code' in q or 'error' in q)
            if ok: got.update(q)
            s.send_response(200 if ok else 400); s.send_header('Content-Type','text/plain'); s.end_headers(); s.wfile.write(b'Done. You can close this tab and go back to the game.' if ok and 'code' in q else b'Nothing happened.')
        def log_message(s,*a): pass
    class Server(http.server.HTTPServer): allow_reuse_address=False
    for port in PORTS:
        try: srv=Server(('127.0.0.1',port),Page); break
        except OSError: pass
    else: raise SystemExit('Could not wait for the login. Another program uses the same ports. Is a login still open?')
    back='http://localhost:%d'%port; webbrowser.open(SITE+'authorize?'+up.urlencode(dict(client_id=client(),response_type='code',scope=SCOPE,state=state,code_challenge=b(hashlib.sha256(ver.encode()).digest()),code_challenge_method='S256',redirect_uri=back),quote_via=up.quote))
    srv.timeout=2; end=time.time()+wait
    while not got and time.time()<end: srv.handle_request()
    srv.server_close()
    if 'code' not in got: raise SystemExit('No login. Press it again and allow it in your browser within five minutes.')
    return save(ask(SITE+'token',dict(client_id=client(),grant_type='authorization_code',code=got['code'],redirect_uri=back,scope=SCOPE,code_verifier=ver)),time.time()+7*86400)
def key(new=False,ask_you=True):
    t=None if new else saved()
    if t and t['until']<time.time()+60: # a login works for 10 hours, then it is swapped for a new one. Each can be swapped once
        try: t=save(ask(SITE+'token',dict(client_id=client(),grant_type='refresh_token',refresh_token=t['refresh'])),t['end'])
        except urllib.error.HTTPError: t=None
    if not t and not ask_you: raise SystemExit('The login has ended.')
    return (t or login())['access']
def gist(c):
    """What a plan depends on. Experience and the charges in your flasks change all the time and do not count."""
    return {**{k:v for k,v in c.items() if k not in('experience','metadata')},'equipment':[{k:v for k,v in i.items() if k!='properties' or i.get('inventoryId')!='Flask'} for i in c.get('equipment',[])]}
def gemlevel(c):
    """The highest gem you cut or raised yourself. What a weapon brings along goes up by itself and says nothing about that."""
    return max([int(re.match(r'\d+',str(p['values'][0][0]))[0]) for g in c.get('skills',[]) if g.get('inventoryId') not in(None,'DefaultAttackSkills') for p in g.get('properties',[]) if p['name']=='Level' and p['values']],default=0)
def character(name,ask_you=True):
    """Without ask_you it never opens your browser, and gives up instead."""
    u='https://api.pathofexile.com/character/poe2/'+up.quote(name,safe='')
    try:
        try: q=ask(u,key=key(ask_you=ask_you))
        except urllib.error.HTTPError as e:
            if e.code!=401 or not ask_you: raise
            q=ask(u,key=key(True)) # the login was taken back on the site
    except urllib.error.HTTPError as e: raise SystemExit({404:'The site does not know that character. Was it renamed or deleted?',429:'The site says: too many requests. Wait a few minutes.'}.get(e.code,'The site did not give your character (error %d). Try again later.'%e.code))
    except urllib.error.URLError as e: raise SystemExit('Could not reach pathofexile.com (%s).'%e.reason)
    return q.get('character',q)
if __name__=='__main__':
    if not client(): raise SystemExit('There is no client.txt in '+DATA)
    c=character(sys.argv[2]); json.dump(c,open(sys.argv[1],'w',encoding='utf8')); print('level',c.get('level'),'saved')
