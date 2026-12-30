"""Create the authorized website repository and enable Pages using existing Git credentials.

Credentials stay in the operating system's credential manager and process memory.
This utility never writes them to files, remote URLs, logs or command arguments.
"""
import json,os,subprocess,urllib.request,urllib.error
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OWNER='spacefarergames';NAME='spacefarer-games-website';REPO=OWNER+'/'+NAME
environment=dict(os.environ,GIT_TERMINAL_PROMPT='0',GCM_INTERACTIVE='Never')
credential=subprocess.run(['git','-c','credential.helper=','-c','credential.helper=manager','-c','credential.useHttpPath=false','credential','fill'],input='protocol=https\nhost=github.com\nusername='+OWNER+'\n\n',capture_output=True,text=True,env=environment,timeout=30)
values=dict(line.split('=',1) for line in credential.stdout.splitlines() if '=' in line)
token=values.get('password')
if not token:raise SystemExit('No GitHub Git credential is available for the publishing account.')
def api(path,method='GET',body=None):
    request=urllib.request.Request('https://api.github.com'+path,method=method,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+token,'User-Agent':'Spacefarer-Website','Accept':'application/vnd.github+json','Content-Type':'application/json','X-GitHub-Api-Version':'2022-11-28'})
    try:
        response=urllib.request.urlopen(request,timeout=40)
        content=response.read()
        return json.loads(content) if content else {}
    except urllib.error.HTTPError as error:
        payload=error.read()
        try:message=json.loads(payload).get('message','Request failed')
        except Exception:message='Request failed'
        raise RuntimeError(f'GitHub {error.code}: {message}') from None

account=api('/user')
if account.get('login')!=OWNER:raise SystemExit('The Git credential does not match the requested repository owner.')
try:
    repository=api('/repos/'+REPO)
    print('Using existing repository:',repository['html_url'],flush=True)
except RuntimeError as error:
    if '404' not in str(error):raise
    repository=api('/user/repos','POST',{'name':NAME,'description':'Spacefarer Games website — game showcases, studio and Retro Remasters development updates.','homepage':'https://spacefarergames.com','private':False,'auto_init':False})
    print('Created repository:',repository['html_url'],flush=True)

remote='https://github.com/'+REPO+'.git'
existing=subprocess.run(['git','remote','get-url','origin'],cwd=ROOT,capture_output=True,text=True)
if existing.returncode==0 and existing.stdout.strip()!=remote:raise SystemExit('An unrelated origin already exists; leaving it unchanged.')
if existing.returncode!=0:subprocess.run(['git','remote','add','origin',remote],cwd=ROOT,check=True)
subprocess.run(['git','-c','credential.helper=','-c','credential.helper=manager','-c','credential.useHttpPath=false','-c','credential.username='+OWNER,'push','-u','origin','main'],cwd=ROOT,env=environment,check=True)
print('Website source pushed.',flush=True)
try:
    pages=api('/repos/'+REPO+'/pages')
except RuntimeError as error:
    if '404' not in str(error):raise
    pages=api('/repos/'+REPO+'/pages','POST',{'build_type':'workflow'})
print('GitHub Pages configured:',pages.get('html_url','https://'+OWNER+'.github.io/'+NAME+'/'),flush=True)
Path(ROOT/'publication-status.json').write_text(json.dumps({'repository':repository['html_url'],'pages_url':pages.get('html_url'),'repository_full_name':REPO,'domain':'spacefarergames.com','dns_pending':True},indent=2),encoding='utf-8')
try:
    api('/repos/'+REPO+'/actions/workflows/pages.yml/dispatches','POST',{'ref':'main'})
    print('Pages deployment requested.',flush=True)
except RuntimeError as error:print('Workflow dispatch:',str(error),flush=True)
