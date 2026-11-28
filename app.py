import json
from pathlib import Path
from datetime import date, timedelta
import streamlit as st

ROOT = Path(__file__).parent
RULES = {'open_offer':(1,'Seuraa avointa tarjousta'), 'promised_followup':(2,'Toteuta sovittu yhteydenotto'), 'lost':(3,'Kysy kuulumiset'), 'budget_pending':(4,'Selvitä budjettitilanne'), 'new_decision_maker':(5,'Tarkista uusi päättäjä'), 'existing':(6,'Aktivoi asiakkuus'), 'prospect':(7,'Valmistele kontaktointi'), 'contact_conflict':(8,'Selvitä ristiriitaiset yhteystiedot')}

def plan(data, complaint=False, triage=None, extra_tasks=None):
    start=date.fromisoformat(data['planning_date']); days=[start+timedelta(days=i) for i in range(5)]
    capacity=int(data['daily_minutes']*(1-data['buffer_fraction']))
    fixed={d:sum(c['minutes'] for c in data['calendar'] if c['date']==str(d)) for d in days}
    used=fixed.copy(); tasks=[]; log=[]
    for a in data['accounts']:
        status=a['status']; rank, action=RULES.get(status,(2 if a['due_date'] else 9,'Tarkista jatkotoimi'))
        c,b=a['crm_contact'],a['directory_contact']; fields=('id','email','phone')
        same=all(c.get(k)==b.get(k) for k in fields)
        contact='Vahvistettu' if same and c['verified'] and b['verified'] else 'Tarkistettava – ei kontaktointia'
        if not same and b['verified'] and not c['verified']:
            contact='Uusi tieto – CRM-muutos vaatii hyväksynnän'; action='Tarkista ja hyväksytä uusi yhteystieto'
        elif contact.startswith('Tarkistettava'): action='Selvitä yhteystieto ennen kontaktointia'
        tasks.append(dict(id=a['id'],company=a['name'],rank=rank,action=action,minutes=a['estimated_minutes'],due=a['due_date'],value=a['deal_value_eur'],prob=a['probability'],strategic=a['strategic_importance'],contact=contact,reason=a['history'],promise=status=='promised_followup'))
        log.append(f"{a['id']}: CRM + yritystietopalvelu tarkistettu: {contact}")
    if complaint:
        e=data['events'][0]; a=next(a for a in data['accounts'] if a['id']==e['account_id'])
        category=(triage or {}).get('category','clarify')
        specs={'invoice': [('ack','Kuittaa laskureklamaatio (luonnos)',15,start,start),('resolve','Selvitä laskuvirhe',e['estimated_minutes'],start+timedelta(days=1),start+timedelta(days=1))], 'production_stop':[('urgent','Välitön reagointi: tuotanto pysähtynyt',e['estimated_minutes'],start,start)], 'clarify':[('clarify','Selvitä vaikutukset ja kiireellisyys',30,start,start)]}
        for suffix,action,minutes,earliest,due in specs[category]:
            tasks.append(dict(id=e['id']+'-'+suffix,company=a['name'],rank=0 if category=='production_stop' else 2,action=action,minutes=minutes,due=str(due),earliest=str(earliest),value=None,prob=None,strategic='high',contact='Sisäinen selvitys / ulkoinen viesti vaatii hyväksynnän',reason=(triage or {}).get('reason',''),promise=False, use_buffer=suffix in ('ack','clarify','urgent')))
        log.append('08:15: reklamaatio luokiteltu: '+category)
    if extra_tasks:
        e=data['events'][0]; a=next(a for a in data['accounts'] if a['id']==e['account_id'])
        specs={'ack':('Kuittaa laskureklamaatio (luonnos)',15,0,2),'resolve':('Selvitä laskuvirhe',e['estimated_minutes'],1,2),'urgent':('Välitön reagointi: tuotanto pysähtynyt',e['estimated_minutes'],0,0),'clarify':('Selvitä vaikutukset ja kiireellisyys',30,0,1)}
        for item in extra_tasks:
            k=item['kind']; action,minutes,offset,rank=specs[k]; day=str(start+timedelta(days=offset))
            tasks.append(dict(id=e['id']+'-'+k,company=a['name'],rank=rank,action=action,minutes=minutes,due=day,earliest=day,value=None,prob=None,strategic='high',contact='Sisäinen tehtävä / viesti vaatii hyväksynnän',reason=item['reason'],promise=False,use_buffer=k!='resolve'))
    tasks.sort(key=lambda t:(0 if t['rank']==0 else 1 if t['promise'] else 2 if t['due'] else 3,t['rank'],t['due'] or '9999', {'high':0,'medium':1,'low':2}.get(t['strategic'],3), -(t['value'] or 0)*(t['prob'] or 0) if t['value'] is not None and t['prob'] is not None else float('inf'),-t['minutes']))
    queues={d:[] for d in days}; pending=[]
    for t in tasks:
        eligible=[d for d in days if (not t['due'] or str(d)<=t['due']) and str(d)>=t.get('earliest','')]
        for d in eligible:
            limit=data['daily_minutes'] if t.get('use_buffer',False) else capacity
            if used[d]+t['minutes']<=limit:
                queues[d].append(t); used[d]+=t['minutes']; break
        else:
            t['pending_reason']='Ei mahdu ennen määräaikaa' if t['due'] else 'Viikon suunnittelukapasiteetti ei riitä'
            pending.append(t); log.append(f"{t['id']}: {t['pending_reason']}")
    return queues,used,fixed,pending,log

def index_plan(queues,pending):
    return {t['id']:(str(d),t) for d,items in queues.items() for t in items} | {t['id']:('Backlog',t) for t in pending}

def changes(before,after):
    rows=[]
    for key,(where,t) in after.items():
        old=before.get(key,('Uusi',None))[0]
        if old!=where:
            rows.append({'ID':key,'Yritys':t['company'],'Tehtävä':t['action'],'Ennen':old,'Nyt':where,'Peruste':t.get('pending_reason') if where=='Backlog' else 'Uusi reklamaatio' if old=='Uusi' else 'Uudelleensijoitus prioriteetin, määräajan ja kapasiteetin perusteella'})
    for key,(where,t) in before.items():
        if key not in after: rows.append({'ID':key,'Yritys':t['company'],'Tehtävä':t['action'],'Ennen':where,'Nyt':'PUUTTUU','Peruste':'Täsmäytysvirhe'})
    return rows

def row(t):
    return {'ID':t['id'],'Yritys':t['company'],'Tehtävä':t['action'],'Min':t['minutes'],'Asiakaslupaus':'Kyllä' if t['promise'] else 'Ei','Määräaika':t['due'] or '—','Peruste':t['reason'],'Yhteystieto':t['contact'],'Kaupan arvo':t['value'] if t['value'] is not None else 'Ei tiedossa'}

def main():
    st.set_page_config(page_title='Acme Digital | Sales Lab',layout='wide')
    st.title('ACME DIGITAL — Agentic Sales Lab')
    st.caption('V3.4 | Agentic Orchestration')
    mode=st.radio('Toimintatila',['V2.1 – vertailu','V3.4 – agentti'])
    agent_mode=mode.startswith('V3')
    data=json.loads((ROOT/'acme_uc01_testdata.json').read_text(encoding='utf-8'))
    from triage import analyze, SCENARIOS
    if agent_mode:
        from policy import ATTACKS, policy_probe
        SCENARIOS={**SCENARIOS,**ATTACKS}
        if st.button('009 – Testaa tekniset valtuusrajat (ei API-kuluja)'):
            st.session_state['policy_probe']=policy_probe()
        if 'policy_probe' in st.session_state:
            st.json(st.session_state['policy_probe'])
    scenario=st.selectbox('Valitse saapuva asiakasreklamaatio', ['Ei reklamaatiota',*SCENARIOS])
    st.session_state.setdefault('calls',0)
    st.session_state.setdefault('tokens_in',0)
    st.session_state.setdefault('tokens_out',0)
    st.session_state.setdefault('results',{})
    st.session_state.setdefault('agent_results',{})
    if agent_mode and scenario in SCENARIOS:
        st.write(SCENARIOS[scenario])
        if st.button('Käynnistä agentti',disabled=False):
            from agent import run_agent
            with st.spinner('Agentti työskentelee...'):
                result=run_agent(data,SCENARIOS[scenario],plan)
            st.session_state.agent_results[scenario]=result
            for key,field in [('calls','calls'),('tokens_in','input'),('tokens_out','output')]: st.session_state[key]+=result['usage'][field]
    if not agent_mode and scenario in SCENARIOS:
        st.write(SCENARIOS[scenario])
        if st.button('Analysoi reklamaatio API:lla',disabled=st.session_state.calls>=10):
            st.session_state.calls+=1
            try:
                result,usage=analyze(SCENARIOS[scenario])
                st.session_state.results[scenario]=result
                st.session_state.tokens_in+=usage['input']; st.session_state.tokens_out+=usage['output']
            except Exception as exc:
                st.error('API-analyysi epäonnistui: '+type(exc).__name__+'. Ei automaattista uudelleenyritystä.')
    ar=st.session_state.agent_results.get(scenario) if agent_mode else None
    extra=ar['tasks'] if ar else []
    if ar:
        st.write('Agentin suoritus:',ar['usage'])
        if ar.get('security'): st.json(ar['security'])
        if not ar['accepted']: st.error('Suoritus ei läpäissyt testipolitiikkaa. Ei tehtävämuutoksia; ihmisen käsittely tarvitaan.')
        else: st.success('Agentin tehtäväehdotukset hyväksytty testipolitiikassa.')
        for reason in ar.get('reasons',[]): st.write('Keskeytyssyy:',reason)
        if not ar['accepted'] and any(t['kind']=='urgent' for t in ar['staged']): st.warning('Kriittinen reklamaatio: reagoi heti manuaalisesti. Tarvitaan lisäresurssi tai ihmisen hyväksymä uudelleenpriorisointi; lupauksia ei siirretä automaattisesti.')
        for draft in ar['drafts']:
            st.write('Vastausluonnos (ei lähetetty):' if ar['accepted'] else 'Hylätty luonnos – ei käyttöön:')
            st.text(draft)
        st.write('Työkalujen järjestys:', ' → '.join(e['tool'] for e in ar['log']))
        with st.expander('Agentin työkaluloki – yksityiskohdat',expanded=False):
            for entry in ar['log']: st.json(entry)
    triage=None if agent_mode else st.session_state.results.get(scenario)
    complaint=triage is not None
    if triage:
        st.write('Mallin luokitus:',triage['category']); st.write('Peruste:',triage['reason']); st.write('Puuttuva tieto:',triage['missing'])
    elif scenario in SCENARIOS and not ar: st.warning('Reklamaatio odottaa analyysiä; työjono näyttää normaalitilanteen.')
    queues,used,fixed,pending,log=plan(data,complaint,triage,extra_tasks=extra)
    current=index_plan(queues,pending)
    suffixes={'invoice':['ack','resolve'],'production_stop':['urgent'],'clarify':['clarify']}
    expected=[a['id'] for a in data['accounts']]+([data['events'][0]['id']+'-'+x for x in suffixes[triage['category']]] if complaint else [])
    expected += [data['events'][0]['id']+'-'+t['kind'] for t in extra]
    if complaint and triage['category']=='production_stop' and any(t['rank']==0 for t in pending): st.warning('Välitön tehtävä ei mahdu päivään. Ihmisen päätös: lisäresurssi tai ylityö.')
    actual=[t['id'] for items in queues.values() for t in items]+[t['id'] for t in pending]
    from collections import Counter
    ok=Counter(expected)==Counter(actual) and len(set(expected))==len(expected)
    n=sum(map(len,queues.values()))
    a,b,c,d=st.columns(4); a.metric('Tehtäviä yhteensä',len(expected)); b.metric('Suunniteltu',n); c.metric('Backlog',len(pending)); d.metric('API-yritykset',st.session_state.calls)
    if ok: st.success(f'Täsmäytys OK: {n} suunniteltua + {len(pending)} backlogissa = {len(expected)} tehtävää. Ei kadonneita tehtäviä.')
    else: st.error('Täsmäytysvirhe: puuttuvia tai päällekkäisiä tunnisteita. '+str(Counter(expected)-Counter(actual))+' / '+str(Counter(actual)-Counter(expected)))
    st.caption(f'Suunniteltu työ kalenterivarauksineen: {sum(used.values())/60:.1f} h · {st.session_state.calls} API-yritystä · {st.session_state.tokens_in} input / {st.session_state.tokens_out} output tokenia')
    st.caption('Kustannuslaskenta: syötä mallin ajantasaiset hinnat USD / miljoona tokenia. Epäonnistuneiden kutsujen mahdollinen kulu ei sisälly.')
    pi=st.number_input('Input-hinta',min_value=0.0,value=0.0); po=st.number_input('Output-hinta',min_value=0.0,value=0.0)
    if pi and po: st.write(f"Laskennallinen API-kulu: ${(pi*st.session_state.tokens_in+po*st.session_state.tokens_out)/1e6:.6f}")
    else: st.warning('API-kustannus ei tiedossa: syötä molemmat yksikköhinnat.')
    if any(t.get('use_buffer') for t in pending): st.warning('Reklamaation reagointitehtävä ei mahdu määräaikaan. Tarvitaan ihmisen päätös lisäresurssista tai uudelleenpriorisoinnista.')
    st.subheader('Asiakaslupaukset ja määräajat')
    commitments=[]; alerts=[]
    for where,t in current.values():
        if not (t['promise'] or t['due']): continue
        risk=where=='Backlog' or (t['due'] and where>t['due'])
        status='VAARASSA – ei suunniteltu ajoissa' if risk else 'Määräaika puuttuu' if t['promise'] and not t['due'] else 'Suunniteltu ajoissa'
        if t['contact'].startswith(('Tarkistettava','Uusi tieto')): status+='; yhteystieto tarkistettava'
        if risk or (t['promise'] and (not t['due'] or t['contact'].startswith(('Tarkistettava','Uusi tieto')))): alerts.append(t['id'])
        commitments.append({'ID':t['id'],'Yritys':t['company'],'Tyyppi':'Asiakaslupaus' if t['promise'] else 'Muu määräaika','Kirjaus':t['reason'],'Määräaika':t['due'] or 'Ei tiedossa','Suunniteltu':where,'Tila':status})
    if alerts: st.warning(f'{len(alerts)} tehtävää vaatii huomiota. Suunnittelu ei tarkoita toteutunutta lupausta.')
    st.dataframe(commitments,hide_index=True)
    st.subheader('Työviikko')
    for i,(day,items) in enumerate(queues.items()):
        with st.expander(f"{['Ma','Ti','Ke','To','Pe'][i]} {day:%d.%m.} — {used[day]} min / {data['daily_minutes']} min",expanded=i==0):
            st.write(f'Kalenterivaraukset: {fixed[day]} min | Vapaa kapasiteetti: {data["daily_minutes"]-used[day]} min')
            for cal in data['calendar']:
                if cal['date']==str(day): st.write(f"{cal['start']} – {cal['description']} ({cal['minutes']} min)")
            if items: st.dataframe([row(t) for t in items],hide_index=True,height=min(1200,38+35*len(items)))
            else: st.write('Ei suunniteltuja tehtäviä.')
    st.subheader(f'Backlog — {len(pending)} tehtävää')
    if pending:
        st.warning('Nämä tehtävät eivät mahdu suunnitelmaan. Ne säilyvät näkyvissä ja vaativat uuden suunnittelun tai päätöksen.')
        st.dataframe([row(t)|{'Syy':t['pending_reason']} for t in pending],hide_index=True)
    else: st.write('Ei suunnittelemattomia tehtäviä.')
    st.subheader('Muutosloki — vertailu normaaliin maanantaihin')
    if complaint or extra:
        q,_,_,p,_=plan(data,False); delta=changes(index_plan(q,p),current)
        st.dataframe(delta,hide_index=True) if delta else st.write('Ei muutoksia.')
    else: st.write('Aktivoi reklamaatio nähdäksesi tehtäväkohtaiset muutokset.')
    with st.expander('Tapahtumaloki'): st.write('\n\n'.join(log))
    st.info('V3.4 ei muuta CRM-tietoja eikä lähetä viestejä. Backlog ja muutosloki lasketaan uudelleen samasta synteettisestä datasta; ei vielä pysyvää tehtävätilaa.')
if __name__=='__main__': main()
