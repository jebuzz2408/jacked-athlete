import json, csv, io
from pathlib import Path
from datetime import date
import streamlit as st

ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'program.json').read_text(encoding='utf-8'))
from supabase import create_client
st.set_page_config(page_title='Jacked Athlete | Christ First',page_icon='✝️',layout='wide')
if 'db_client' not in st.session_state:
    st.session_state.db_client=create_client(st.secrets['supabase']['url'],st.secrets['supabase']['key'])
db=st.session_state.db_client
if not st.session_state.get('signed_in'):
    st.title('JACKED ATHLETE / CHRIST FIRST')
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
st.markdown('''<style>.stApp{background:#10151c;color:#f5f5f5} [data-testid="stMetric"]{background:#202b37;border-left:4px solid #ff8b32;padding:14px;border-radius:8px} h1,h2,h3{letter-spacing:.02em} </style>''',unsafe_allow_html=True)
st.title('JACKED ATHLETE / CHRIST FIRST')
st.caption('FAITH • STRENGTH • PHYSIQUE • ENDURANCE')
nav=st.sidebar.radio('TRAINING HQ',['Dashboard','Lift','Running','Mobility & recovery','Faith','Strength records','Program guide','Export'])
week=st.sidebar.slider('Training week',1,12,1)
sessions=[s for s in P['sessions'] if s['week']==week]
if nav=='Dashboard':
    st.image(str(ROOT/'athlete.png'),width=650)
    done=len(read('workouts','id',{'done':True}))
    wd=len(read('workouts','id',{'done':True,'week':week}))
    a,b,c=st.columns(3); a.metric('Sessions completed',f'{done}/60'); b.metric('This week',f'{wd}/5'); c.metric('Phase',sessions[0]['phase'])
    st.progress(min(1.0,done/60)); st.info(sessions[0]['faith'])
    for s in sessions:
        r=read('workouts','done',{'week':week,'day':s['day']})
        st.write(('✓ ' if r and r[0]['done'] else '○ ')+s['day'])
    st.caption('Run Monday, Wednesday and Saturday. Follow Garmin intensity; adjust leg work after hard runs.')
elif nav=='Lift':
    day=st.selectbox('Session',[s['day'] for s in sessions]); s=next(s for s in sessions if s['day']==day)
    st.subheader(day); st.write(s['description']); st.info(s['faith'])
    old=read('workouts','date,done,logs,notes',{'week':week,'day':day}); old=tuple(old[0][k] for k in ['date','done','logs','notes']) if old else (str(date.today()),False,{},''); logs=old[2] or {}; key=f'{week}-{day}'
    labels={'CS':'Compound strength','CH':'Compound hypertrophy','IH':'Isolation hypertrophy','AP':'Athletic performance','MR':'Mobility / recovery'}
    with st.form('lift-'+key):
        d=st.date_input('Date',date.fromisoformat(old[0])); new={}
        for i,e in enumerate(s['exercises']):
            st.markdown(f"**{e['exercise']}** · {labels[e['type']]}")
            st.caption(f"{e['sets']} sets × {e['reps']} reps | Target: {e['target']}")
            new[str(i)]=st.text_input('Actual loads and reps',logs.get(str(i),''),key=key+str(i),placeholder='e.g. 300 x 4, 300 x 4')
        notes=st.text_area('Session notes',old[3]); done=st.checkbox('Session completed',bool(old[1])); save=st.form_submit_button('Save workout')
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
    for p in P['recovery'][1:]: st.text(p.strip())
elif nav=='Faith':
    st.info(sessions[0]['faith']); st.text(P['recovery'][0].strip()); st.caption('Weekly reflection can be recorded in Mobility & recovery.')
elif nav=='Strength records':
    st.caption('Starting performances: bench 365 × 2; squat 315 × 5; deadlift 385 × 2. Estimated maxes are not tested maxes.')
    with st.form('pr'):
        d=st.date_input('Date'); lift=st.selectbox('Lift',['Bench','Squat','Deadlift']); weight=st.number_input('Weight (lb)',min_value=1.0,value=135.0); reps=st.number_input('Reps',1,30,3); save=st.form_submit_button('Save lift')
    if save: write('strength_records',dict(date=str(d),lift=lift,weight=weight,reps=reps)); st.success('Lift saved')
    rows=[{'Date':d,'Lift':l,'Weight':w,'Reps':r,'Estimated 1RM':round(w*(1+r/30),1) if r>1 else w} for d,l,w,r in [tuple(x[k] for k in ['date','lift','weight','reps']) for x in reversed(read('strength_records','date,lift,weight,reps',order='date'))]]; st.dataframe(rows,use_container_width=True)
    for l in ['Bench','Squat','Deadlift']:
        vals=[r['Estimated 1RM'] for r in rows if r['Lift']==l]; st.write(l)
        if vals: st.line_chart(vals)
elif nav=='Program guide':
    for p in P['overview']: st.text(p.strip())
else:
    st.write('Export your personal logs. Keep backups private.')
    for name, fields in {'workouts':'week,day,date,done,logs,notes','runs':'date,miles,minutes,hr,notes','recovery':'date,checks,notes','strength_records':'date,lift,weight,reps'}.items():
        out=io.StringIO()
        writer=csv.DictWriter(out,fieldnames=fields.split(','))
        writer.writeheader()
        for row in read(name,fields):
            writer.writerow({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in row.items()})
        st.download_button('Download '+name,out.getvalue(),name+'.csv','text/csv')
