import json, csv, io, base64, html
import streamlit.components.v1 as components
from pathlib import Path
from datetime import date
import streamlit as st

ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'program.json').read_text(encoding='utf-8'))
from supabase import create_client
st.set_page_config(page_title='Jacked Athlete | Christ First',page_icon='✝️',layout='wide')

st.markdown('<style>\n.stApp{background:#0b1017;color:#f5f5f5} [data-testid="stHeader"]{background:#0b1017e8} [data-testid="stSidebar"]{background:#131e2a} .block-container{max-width:1000px;padding-top:3.5rem;padding-bottom:4rem} h1,h2,h3{letter-spacing:.025em;color:#f5f5f5} [data-testid="stMetric"]{background:#172330;border:1px solid #304153;border-left:4px solid #ff862c;padding:14px;border-radius:14px} .stButton button,.stFormSubmitButton button,.stDownloadButton button{border-radius:12px;min-height:46px;font-weight:700} .stButton button[kind="primary"],.stFormSubmitButton button{background:#ff862c;color:#101010;border:0} [data-testid="stForm"]{background:#131e2a;border:1px solid #304153;border-radius:16px;padding:16px} .ja-hero{background-size:cover;background-position:center;min-height:220px;border-radius:18px;padding:24px;display:flex;flex-direction:column;justify-content:center;border:1px solid #304153} .ja-kicker{color:#ff862c;font-size:12px;font-weight:800;letter-spacing:2px} .ja-title{font-size:clamp(24px,5vw,42px);font-weight:900;line-height:1.1;max-width:65%;color:white} .ja-sub{color:#d6e2ef;font-size:14px;max-width:65%} .ja-brand{font-size:25px;font-weight:900;line-height:1.1;color:white} .ja-card{background:#172330;border:1px solid #304153;border-radius:14px;padding:16px;margin:8px 0} [data-testid="stExpander"]{border:1px solid #304153;border-radius:12px} @media(max-width:600px){.block-container{padding-left:1rem;padding-right:1rem}.ja-hero{min-height:190px;padding:16px;background-position:65% center}.ja-title{max-width:70%}}\n</style>',unsafe_allow_html=True)
st.markdown('<style>[data-testid="stRadio"] label p,[data-testid="stWidgetLabel"] p,[data-testid="stMetricLabel"] p,[data-testid="stMetricValue"]{color:#f5f5f5!important}</style>',unsafe_allow_html=True)
def hero(kicker, title, subtitle):
    image=ROOT/'athlete.png'
    bg=base64.b64encode(image.read_bytes()).decode() if image.exists() else ''
    st.markdown(f'<div class="ja-hero" style="background-image:linear-gradient(90deg,#080e17ee 0%,#080e1799 48%,#080e1722 100%),url(data:image/png;base64,{bg})"><div class="ja-kicker">{html.escape(kicker)}</div><div class="ja-title">{html.escape(title)}</div><div class="ja-sub">{html.escape(subtitle)}</div></div>',unsafe_allow_html=True)
def go(page, day=None):
    st.session_state.page=page
    if day is not None: st.session_state.lift_day=day

if 'db_client' not in st.session_state:
    st.session_state.db_client=create_client(st.secrets['supabase']['url'],st.secrets['supabase']['key'])
db=st.session_state.db_client
if not st.session_state.get('signed_in'):
    hero('CHRIST FIRST • TRAINING HQ','JACKED ATHLETE','Faith. Discipline. Relentless execution.')
    with st.form('login'):
        email=st.text_input('Email')
        password=st.text_input('Password',type='password')
        submit=st.form_submit_button('Sign in')
    if submit:
        try:
            result=db.auth.sign_in_with_password({'email':email,'password':password})
            if result.session and result.user:
                st.session_state.signed_in=True
                st.rerun()
        except Exception:
            st.error('Sign in failed. Check your credentials and try again.')
    st.stop()
if st.sidebar.button('Sign out'):
    try:
        db.auth.sign_out()
    finally:
        st.session_state.clear()
        st.rerun()
try:
    user=db.auth.get_user().user
    if not user:
        raise ValueError('No user')
except Exception:
    st.session_state.clear()
    st.error('Session unavailable. Reload to sign in again.')
    st.stop()
def table(name):
    return db.table(name)
def read(name, fields='*', filters=None, order=None):
    q=table(name).select(fields).eq('user_id',user.id)
    for k,v in (filters or {}).items():
        q=q.eq(k,v)
    if order:
        q=q.order(order,desc=True)
    return q.execute().data
def write(name, data, conflict=None):
    data=dict(data,user_id=user.id)
    q=table(name)
    return (q.upsert(data,on_conflict=conflict) if conflict else q.insert(data)).execute()
def garmin_dashboard():
    import requests
    from datetime import timedelta, datetime
    from zoneinfo import ZoneInfo
    st.subheader('Garmin Performance')
    # A personal API key belongs to one Garmin account, not every app user.
    owner = str(st.secrets['garmin'].get('owner_email','')).strip().lower()
    if not owner or (user.email or '').lower() != owner:
        st.warning('Garmin access requires the configured owner_email in Streamlit secrets.')
        return
    today = datetime.now(ZoneInfo('America/New_York')).date()
    d = st.date_input('Garmin report date', today, max_value=today)
    ds = str(d); start = str(d-timedelta(days=6))
    base = 'https://personal.connectapi.garmin.com'
    if st.button('Sync Garmin Data', type='primary'):
        st.session_state.pop('garmin_snapshot',None)
        try:
            r=requests.post(base+'/personalapitoken-service/personal-api/personal-api-key/token',headers={'Authorization':'ApiKey '+st.secrets['garmin']['api_key']},timeout=30)
            r.raise_for_status(); token=r.text.strip()
            if token.count('.') != 2: raise ValueError('Unexpected token format')
        except Exception:
            st.error('Garmin authentication failed. Check your API key and connection.'); return
        endpoints={
            'Sleep':('/sleep-service/sleep/dailySleep',{'date':ds}),
            'Heart Rate':('/wellness-service/wellness/dailyHeartRate',{'date':ds}),
            'HRV':('/hrv-service/hrv/'+ds,{}),
            'Body Battery':('/wellness-service/wellness/bodyBattery/reports/daily',{'startDate':ds,'endDate':ds,'chunks':24}),
            'VO2 Max':('/metrics-service/metrics/maxmet/daily/'+start+'/'+ds,{}),
            'Activities':('/activitylist-service/activities/search/activities',{'start':0,'limit':30})}
        data={}; errors={}
        with st.spinner('Retrieving Garmin reports...'):
            for name,(path,params) in endpoints.items():
                try:
                    r=requests.get(base+path,params=params,headers={'Authorization':'Bearer '+token},timeout=30)
                    if r.ok: data[name]=r.json()
                    else: errors[name]=f'HTTP {r.status_code}'
                except Exception: errors[name]='Request or response error'
        st.session_state.garmin_snapshot=(user.id,ds,data,errors)
    snap=st.session_state.get('garmin_snapshot')
    if not snap or snap[:2]!=(user.id,ds):
        st.info('Select a date and sync to view Garmin measurements.'); return
    _,_,data,errors=snap
    for name,error in errors.items(): st.warning(f'{name}: {error}')
    def obj(v): return v if isinstance(v,dict) else {}
    def num(v): return v if isinstance(v,(int,float)) and not isinstance(v,bool) else None
    def fmt(v,suffix=''): return f'{v:g}{suffix}' if num(v) is not None else 'Unavailable'
    sleep=obj(data.get('Sleep')); sleep=obj(sleep.get('dailySleepDTO',sleep))
    hr=obj(data.get('Heart Rate')); hrv=obj(obj(data.get('HRV')).get('hrvSummary'))
    battery=data.get('Body Battery'); battery=obj(battery[0]) if isinstance(battery,list) and battery else obj(battery)
    vo=data.get('VO2 Max'); candidates=[obj(obj(x).get('generic')) for x in vo] if isinstance(vo,list) else []
    candidates=[x for x in candidates if num(x.get('vo2MaxValue')) is not None]; latest=max(candidates,key=lambda x:x.get('calendarDate') or '',default={})
    seconds=num(sleep.get('sleepTimeSeconds'))
    a,b=st.columns(2); a.metric('Sleep',f'{seconds/3600:.1f} h' if seconds is not None else 'Unavailable'); b.metric('Resting HR',fmt(hr.get('restingHeartRate'),' bpm'))
    a,b=st.columns(2); a.metric('Last night HRV',fmt(hrv.get('lastNightAvg'),' ms')); b.metric('7-day HRV',fmt(hrv.get('weeklyAvg'),' ms'))
    a,b=st.columns(2); a.metric('Body Battery charged',fmt(battery.get('charged'))); b.metric('Body Battery drained',fmt(battery.get('drained')))
    st.metric('VO2 Max',fmt(latest.get('vo2MaxValue'))); st.caption('VO2 Max date: '+str(latest.get('calendarDate') or 'Unavailable'))
    st.subheader('Recent Garmin activities')
    activities=data.get('Activities'); activities=activities if isinstance(activities,list) else []
    rows=[]
    for x in activities:
        x=obj(x); distance=num(x.get('distance')); duration=num(x.get('duration')); kind=obj(x.get('activityType')).get('typeKey','')
        miles=distance/1609.344 if distance is not None else None
        pace=duration/60/miles if duration is not None and miles and 'running' in kind else None
        rows.append({'Date':x.get('startTimeLocal'),'Activity':x.get('activityName'),'Type':kind,'Miles':round(miles,2) if miles is not None else None,'Minutes':round(duration/60,1) if duration is not None else None,'Pace min/mi':round(pace,2) if pace is not None else None,'Avg HR':x.get('averageHR'),'Sets':x.get('totalSets'),'Reps':x.get('totalReps')})
    if rows:
        st.dataframe(rows,use_container_width=True)
        i=st.selectbox('Activity details',range(len(rows)),format_func=lambda i:f"{rows[i]['Date']} — {rows[i]['Activity']}")
        x=obj(activities[i]); zones=[num(x.get(f'hrTimeInZone_{j}')) for j in range(1,6)]
        if any(v is not None for v in zones):
            st.write('Heart rate zones (reported values)'); st.bar_chart({f'Zone {j+1}':[v] for j,v in enumerate(zones) if v is not None})
    else: st.info('No recent activities returned.')
    st.caption('Distance and duration conversions assume meters and seconds; compare against Garmin Connect. Missing measurements are not zero. Recent activities are independent of the report date. Garmin data is held in this session only; manual logs remain separate.')

st.markdown('<div class="ja-brand">JACKED ATHLETE</div><div class="ja-kicker">CHRIST FIRST / TRAINING HQ · V4</div>',unsafe_allow_html=True)
pages=['Dashboard','Lift','Running','Mobility & recovery','Faith','Strength records','Program guide','Garmin','Export']
if 'page' not in st.session_state: st.session_state.page='Dashboard'
# Native controls remain usable on mobile and require no new dependency.
nav=st.radio('Navigation',pages,format_func=lambda x:{'Dashboard':'Home','Lift':'Train','Running':'Run','Mobility & recovery':'Recover','Strength records':'Stats','Program guide':'Guide'}.get(x,x),horizontal=True,key='page',label_visibility='collapsed')
week=st.sidebar.slider('Training week',1,12,1)
sessions=[s for s in P['sessions'] if s['week']==week]
if nav=='Dashboard':
    hero(f"WEEK {week:02d} / {sessions[0]['phase']}", 'BUILT WITH PURPOSE.', 'Faith. Discipline. Relentless execution.')
    completed=read('workouts','week,day',{'done':True})
    done=len(completed); wd=sum(r['week']==week for r in completed)
    a,b=st.columns(2); a.metric('Training progress',f'{done}/60'); b.metric('This week',f'{wd}/5')
    st.progress(min(1.0,done/60))
    finished={r['day'] for r in completed if r['week']==week}
    pending=next((s for s in sessions if s['day'] not in finished),None)
    if pending:
        st.markdown(f'<div class="ja-card"><div class="ja-kicker">NEXT MISSION</div><h3>{html.escape(pending["day"])}</h3>{len(pending["exercises"])} exercises</div>',unsafe_allow_html=True)
        st.button('START WORKOUT',type='primary',use_container_width=True,on_click=go,args=('Lift',pending['day']))
    else: st.success('All sessions for this week are complete.')
    st.subheader('Strength mission')
    records=read('strength_records','lift,weight,reps')
    for lift in ['Bench','Squat','Deadlift']:
        vals=[r for r in records if r['lift']==lift]
        if vals:
            best=max(vals,key=lambda r:(r['weight'],r['reps']))
            st.write(f"**{lift}** · {best['weight']:g} lb × {best['reps']}")
            st.progress(min(1.0,best['weight']/405))
        else: st.caption(f'{lift} — no saved record yet')
    st.caption('Goal: 405 lb × 5. Bars compare weight only.')
    st.subheader('Endurance mission'); st.metric('5K target','25:00')
    st.subheader('Christ First'); st.info(sessions[0]['faith'])
    with st.expander('Weekly schedule'):
        for s in sessions: st.write(('✓ ' if s['day'] in finished else '○ ')+s['day'])
    st.caption('Run Monday, Wednesday and Saturday. Follow Garmin intensity; adjust leg work after hard runs.')
elif nav=='Lift':
    options=[s['day'] for s in sessions]
    if st.session_state.get('lift_day') not in options: st.session_state.lift_day=options[0]
    day=st.selectbox('Session',options,key='lift_day'); s=next(s for s in sessions if s['day']==day)
    st.subheader(day); st.write(s['description']); st.info(s['faith'])
    old=read('workouts','date,done,logs,notes',{'week':week,'day':day}); old=tuple(old[0][k] for k in ['date','done','logs','notes']) if old else (str(date.today()),False,{},''); logs=old[2] or {}; key=f'{week}-{day}'
    labels={'CS':'Compound strength','CH':'Compound hypertrophy','IH':'Isolation hypertrophy','AP':'Athletic performance','MR':'Mobility / recovery'}
    with st.expander('Rest timer'):
        components.html("""<div style='font:16px system-ui;color:white;background:#172330;padding:12px;border-radius:12px'><select id='duration'><option value='60'>60 sec</option><option value='90'>90 sec</option><option value='120'>2 min</option><option value='180'>3 min</option><option value='240'>4 min</option></select> <button id='start'>Start</button> <button id='reset'>Reset</button><div id='clock' style='font-size:32px;color:#ff862c;margin-top:8px'>01:00</div></div><script>let end=0,t;const d=document.getElementById('duration'),c=document.getElementById('clock');function show(n){c.textContent=String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0')}function reset(){clearInterval(t);show(+d.value)}d.onchange=reset;document.getElementById('reset').onclick=reset;document.getElementById('start').onclick=()=>{clearInterval(t);end=Date.now()+1000*+d.value;function tick(){let n=Math.max(0,Math.ceil((end-Date.now())/1000));show(n);if(!n){clearInterval(t);c.textContent='REST COMPLETE'}}tick();t=setInterval(tick,200)};</script>""",height=120)
        st.caption('Timer resets when the page reloads.')
    with st.form('lift-'+key):
        d=st.date_input('Date',date.fromisoformat(old[0]),key='date-'+key); new={}
        for i,e in enumerate(s['exercises']):
            st.markdown(f"**{e['exercise']}** · {labels[e['type']]}")
            st.caption(f"{e['sets']} sets × {e['reps']} reps | Target: {e['target']}")
            new[str(i)]=st.text_area('Set log (weight × reps @ RPE)',str(logs.get(str(i),'') or ''),key=key+str(i),placeholder='Set 1: 300 × 4 @ 8\nSet 2: 300 × 4 @ 8',height=100)
        notes=st.text_area('Session notes',old[3] or '',key='notes-'+key); done=st.checkbox('Session completed',bool(old[1]),key='done-'+key); save=st.form_submit_button('Save workout')
    if save:
        write('workouts',dict(week=week,day=day,date=str(d),done=done,logs=new,notes=notes),'user_id,week,day'); st.success('Workout saved')
    st.write(s['notes'])
elif nav=='Running':
    st.subheader('Running log'); st.caption('Manual Garmin entry; no automatic synchronization.')
    with st.form('run'):
        d=st.date_input('Date'); miles=st.number_input('Miles',min_value=0.01,value=3.1); minutes=st.number_input('Elapsed minutes (decimal)',min_value=0.1,value=30.0); hr=st.number_input('Average HR (0 if unknown)',0,250,0); notes=st.text_area('Effort / notes'); save=st.form_submit_button('Save run')
    if save: write('runs',dict(date=str(d),miles=miles,minutes=minutes,hr=hr,notes=notes)); st.success('Run saved')
    st.dataframe([{'Date':d,'Miles':m,'Minutes':t,'Pace min/mi':round(t/m,2),'HR':h or None,'Notes':n} for d,m,t,h,n in [tuple(x[k] for k in ['date','miles','minutes','hr','notes']) for x in read('runs','date,miles,minutes,hr,notes',order='date')]],use_container_width=True)
elif nav=='Mobility & recovery':
    st.subheader('Daily 10-minute mobility'); d=st.date_input('Recovery date'); old=read('recovery','checks,notes',{'date':str(d)}); old=(old[0]['checks'],old[0]['notes']) if old else ([], ''); previous=old[0] or []; moves=['Ankle knee-to-wall / 1 min','90/90 hip switches / 2 min','Adductor rock-back / 1 min','Half-kneeling hip flexor / 1 min','Cat-cow / 1 min','Open book / 1 min','Wall slides / 1 min','Wrist circles / 1 min','Supported deep squat / 1 min']
    with st.form('recovery-'+str(d)):
        checks=[m for m in moves if st.checkbox(m,m in previous)]; notes=st.text_area('Sleep, soreness, range of motion and reflection',old[1]); save=st.form_submit_button('Save recovery')
    if save: write('recovery',dict(date=str(d),checks=checks,notes=notes),'user_id,date'); st.success('Recovery saved')
    for p in P['recovery'][1:]: st.markdown(p.strip())
elif nav=='Faith':
    st.info(sessions[0]['faith']); st.markdown(P['recovery'][0].strip()); st.caption('Weekly reflection can be recorded in Mobility & recovery.')
elif nav=='Strength records':
    st.caption('Starting performances: bench 365 × 2; squat 315 × 5; deadlift 385 × 2. Estimated maxes are not tested maxes.')
    with st.form('pr'):
        d=st.date_input('Date'); lift=st.selectbox('Lift',['Bench','Squat','Deadlift']); weight=st.number_input('Weight (lb)',min_value=1.0,value=135.0); reps=st.number_input('Reps',1,30,3); save=st.form_submit_button('Save lift')
    if save: write('strength_records',dict(date=str(d),lift=lift,weight=weight,reps=reps)); st.success('Lift saved')
    rows=[{'Date':d,'Lift':l,'Weight':w,'Reps':r,'Estimated 1RM':round(w*(1+r/30),1) if r>1 else w} for d,l,w,r in [tuple(x[k] for k in ['date','lift','weight','reps']) for x in reversed(read('strength_records','date,lift,weight,reps',order='date'))]]; st.dataframe(rows,use_container_width=True)
    for l in ['Bench','Squat','Deadlift']:
        vals=[r['Estimated 1RM'] for r in rows if r['Lift']==l]; st.write(l)
        if vals: st.line_chart(vals)
elif nav=='Garmin':
    garmin_dashboard()
elif nav=='Program guide':
    for p in P['overview']: st.markdown(p.strip())
else:
    st.write('Export your personal logs. Keep backups private.')
    for name, fields in {'workouts':'week,day,date,done,logs,notes','runs':'date,miles,minutes,hr,notes','recovery':'date,checks,notes','strength_records':'date,lift,weight,reps'}.items():
        out=io.StringIO()
        writer=csv.DictWriter(out,fieldnames=fields.split(','))
        writer.writeheader()
        for row in read(name,fields):
            writer.writerow({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in row.items()})
        st.download_button('Download '+name,out.getvalue(),name+'.csv','text/csv')