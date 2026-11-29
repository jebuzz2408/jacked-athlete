import json, sqlite3, csv, io
from pathlib import Path
from datetime import date
import streamlit as st

ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'program.json').read_text(encoding='utf-8'))
DB=ROOT/'training.sqlite3'
def sql(query, args=()):
    with sqlite3.connect(DB) as c:
        return c.execute(query,args).fetchall()
sql('CREATE TABLE IF NOT EXISTS workouts (week INTEGER, day TEXT, date TEXT, done INTEGER, logs TEXT, notes TEXT, PRIMARY KEY(week,day))')
sql('CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, date TEXT, miles REAL, minutes REAL, hr INTEGER, notes TEXT)')
sql('CREATE TABLE IF NOT EXISTS recovery (date TEXT PRIMARY KEY, checks TEXT, notes TEXT)')
sql('CREATE TABLE IF NOT EXISTS lifts (id INTEGER PRIMARY KEY, date TEXT, lift TEXT, weight REAL, reps INTEGER)')
st.set_page_config(page_title='Jacked Athlete | Christ First',page_icon='✝️',layout='wide')
st.markdown('''<style>.stApp{background:#10151c;color:#f5f5f5} [data-testid="stMetric"]{background:#202b37;border-left:4px solid #ff8b32;padding:14px;border-radius:8px} h1,h2,h3{letter-spacing:.02em} </style>''',unsafe_allow_html=True)
st.title('JACKED ATHLETE / CHRIST FIRST')
st.caption('FAITH • STRENGTH • PHYSIQUE • ENDURANCE')
nav=st.sidebar.radio('TRAINING HQ',['Dashboard','Lift','Running','Mobility & recovery','Faith','Strength records','Program guide','Export'])
week=st.sidebar.slider('Training week',1,12,1)
sessions=[s for s in P['sessions'] if s['week']==week]
if nav=='Dashboard':
    st.image(str(ROOT/'athlete.png'),width=650)
    done=sql('SELECT count(*) FROM workouts WHERE done=1')[0][0]
    wd=sql('SELECT count(*) FROM workouts WHERE done=1 AND week=?',(week,))[0][0]
    a,b,c=st.columns(3); a.metric('Sessions completed',f'{done}/60'); b.metric('This week',f'{wd}/5'); c.metric('Phase',sessions[0]['phase'])
    st.progress(done/60); st.info(sessions[0]['faith'])
    for s in sessions:
        r=sql('SELECT done FROM workouts WHERE week=? AND day=?',(week,s['day']))
        st.write(('✓ ' if r and r[0][0] else '○ ')+s['day'])
    st.caption('Run Monday, Wednesday and Saturday. Follow Garmin intensity; adjust leg work after hard runs.')
elif nav=='Lift':
    day=st.selectbox('Session',[s['day'] for s in sessions]); s=next(s for s in sessions if s['day']==day)
    st.subheader(day); st.write(s['description']); st.info(s['faith'])
    old=sql('SELECT date,done,logs,notes FROM workouts WHERE week=? AND day=?',(week,day)); old=old[0] if old else (str(date.today()),0,'{}',''); logs=json.loads(old[2]); key=f'{week}-{day}'
    labels={'CS':'Compound strength','CH':'Compound hypertrophy','IH':'Isolation hypertrophy','AP':'Athletic performance','MR':'Mobility / recovery'}
    with st.form('lift-'+key):
        d=st.date_input('Date',date.fromisoformat(old[0])); new={}
        for i,e in enumerate(s['exercises']):
            st.markdown(f"**{e['exercise']}** · {labels[e['type']]}")
            st.caption(f"{e['sets']} sets × {e['reps']} reps | Target: {e['target']}")
            new[str(i)]=st.text_input('Actual loads and reps',logs.get(str(i),''),key=key+str(i),placeholder='e.g. 300 x 4, 300 x 4')
        notes=st.text_area('Session notes',old[3]); done=st.checkbox('Session completed',bool(old[1])); save=st.form_submit_button('Save workout')
    if save:
        sql('INSERT OR REPLACE INTO workouts VALUES (?,?,?,?,?,?)',(week,day,str(d),int(done),json.dumps(new),notes)); st.success('Workout saved')
    st.write(s['notes'])
elif nav=='Running':
    st.subheader('Running log'); st.caption('Manual Garmin entry; no automatic synchronization.')
    with st.form('run'):
        d=st.date_input('Date'); miles=st.number_input('Miles',min_value=0.01,value=3.1); minutes=st.number_input('Elapsed minutes (decimal)',min_value=0.1,value=30.0); hr=st.number_input('Average HR (0 if unknown)',0,250,0); notes=st.text_area('Effort / notes'); save=st.form_submit_button('Save run')
    if save: sql('INSERT INTO runs(date,miles,minutes,hr,notes) VALUES(?,?,?,?,?)',(str(d),miles,minutes,hr,notes)); st.success('Run saved')
    st.dataframe([{'Date':d,'Miles':m,'Minutes':t,'Pace min/mi':round(t/m,2),'HR':h or None,'Notes':n} for d,m,t,h,n in sql('SELECT date,miles,minutes,hr,notes FROM runs ORDER BY date DESC,id DESC')],use_container_width=True)
elif nav=='Mobility & recovery':
    st.subheader('Daily 10-minute mobility'); d=st.date_input('Recovery date'); old=sql('SELECT checks,notes FROM recovery WHERE date=?',(str(d),)); old=old[0] if old else ('[]',''); previous=json.loads(old[0]); moves=['Ankle knee-to-wall / 1 min','90/90 hip switches / 2 min','Adductor rock-back / 1 min','Half-kneeling hip flexor / 1 min','Cat-cow / 1 min','Open book / 1 min','Wall slides / 1 min','Wrist circles / 1 min','Supported deep squat / 1 min']
    with st.form('recovery-'+str(d)):
        checks=[m for m in moves if st.checkbox(m,m in previous)]; notes=st.text_area('Sleep, soreness, range of motion and reflection',old[1]); save=st.form_submit_button('Save recovery')
    if save: sql('INSERT OR REPLACE INTO recovery VALUES(?,?,?)',(str(d),json.dumps(checks),notes)); st.success('Recovery saved')
    for p in P['recovery'][1:]: st.text(p.strip())
elif nav=='Faith':
    st.info(sessions[0]['faith']); st.text(P['recovery'][0].strip()); st.caption('Weekly reflection can be recorded in Mobility & recovery.')
elif nav=='Strength records':
    st.caption('Starting performances: bench 365 × 2; squat 315 × 5; deadlift 385 × 2. Estimated maxes are not tested maxes.')
    with st.form('pr'):
        d=st.date_input('Date'); lift=st.selectbox('Lift',['Bench','Squat','Deadlift']); weight=st.number_input('Weight (lb)',min_value=1.0,value=135.0); reps=st.number_input('Reps',1,30,3); save=st.form_submit_button('Save lift')
    if save: sql('INSERT INTO lifts(date,lift,weight,reps) VALUES(?,?,?,?)',(str(d),lift,weight,reps)); st.success('Lift saved')
    rows=[{'Date':d,'Lift':l,'Weight':w,'Reps':r,'Estimated 1RM':round(w*(1+r/30),1) if r>1 else w} for d,l,w,r in sql('SELECT date,lift,weight,reps FROM lifts ORDER BY date,id')]; st.dataframe(rows,use_container_width=True)
    for l in ['Bench','Squat','Deadlift']:
        vals=[r['Estimated 1RM'] for r in rows if r['Lift']==l]; st.write(l)
        if vals: st.line_chart(vals)
elif nav=='Program guide':
    for p in P['overview']: st.text(p.strip())
else:
    st.write('Export your personal logs. Keep backups private.')
    for table in ['workouts','runs','recovery','lifts']:
        with sqlite3.connect(DB) as c:
            cur=c.execute('SELECT * FROM '+table); out=io.StringIO(); writer=csv.writer(out); writer.writerow([x[0] for x in cur.description]); writer.writerows(cur.fetchall())
        st.download_button('Download '+table,out.getvalue(),table+'.csv','text/csv')
