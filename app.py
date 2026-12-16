import time, hashlib, json, io
from html import escape
import streamlit as st
import pandas as pd
import altair as alt
from engine import read_book, analyse
from core.ml_a3 import corpus, retrieve, augment
@st.cache_data(show_spinner=False)
def historical_augmentation(sections,subject,d,key):
 rows=corpus(); query=subject+" "+" ".join(d.Libellé.head(3).astype(str)); hits=retrieve(rows,query,excluded_hash=key,excluded_names=[r["source"] for r in rows if r["family"]=="MTTR"]); return augment(sections,hits),hits
from core.a3 import SECTIONS,CLES,TITRES,est_remplie
from core.fiche_classique import construire_sections,deviner_section
from core.coach import question_suivante_banque,question_suivante_ia,generer_fiche_C_auto
from core.llm import OPENAI
from core.terrain import context as terrain_context, adaptive_question
from causal import classic_diagrams, coach_diagrams
from investigation import proposals, empty_actions, budget, describe, cost_text, FIELDS
st.set_page_config(page_title='A3 NEXUS • Human × AI',page_icon=':material/insights:',layout='wide')
st.markdown("""<style>
:root{--ink:#13264a;--blue:#315ee9;--teal:#007e83;--coral:#b34e35}
[data-testid=stAppViewContainer]{background:radial-gradient(ellipse at 95% 0%,#dce8ff 0%,transparent 38%),radial-gradient(ellipse at 0% 65%,#e2f5ef 0%,transparent 36%),#f7f8fc;color:var(--ink)}
[data-testid=stHeader]{background:#f7f8fcee}.block-container{max-width:1500px;padding:3rem 2.5rem 4rem} h1,h2,h3{color:var(--ink);font-family:Inter,Segoe UI,sans-serif;letter-spacing:-.035em}
.hero{position:relative;isolation:isolate;overflow:hidden;background:linear-gradient(115deg,#101d42 0%,#193e91 65%,#076b83 100%);padding:42px 38px;border-radius:24px;color:white;box-shadow:0 18px 40px #203c7030;margin-bottom:20px;min-height:220px}.hero h1{color:white;font-size:clamp(38px,5vw,65px);line-height:1.03;margin:13px 0;font-weight:760}.hero p{color:#dbe9ff;font-size:17px;max-width:54%;line-height:1.5}.eyebrow{font-size:11px;letter-spacing:2.5px;color:#8df3df;font-weight:700}.hero .copy{position:relative;z-index:1}.hero svg{position:absolute;right:0;top:0;width:48%;height:100%;pointer-events:none}.hero .tagline{display:inline-block;padding:7px 12px;border:1px solid #ffffff55;border-radius:30px;color:#e1f5ff;font-size:11px;letter-spacing:1px}
.method{position:relative;overflow:hidden;isolation:isolate;padding:22px;border:1px solid #dce5f1;border-radius:18px;background:white;box-shadow:0 7px 22px #18366b0c;min-height:158px;transition:transform .2s,box-shadow .2s}.method:hover{transform:translateY(-3px);box-shadow:0 12px 25px #18366b20}.method:after{content:'';position:absolute;width:150px;height:150px;border-radius:50%;right:-65px;bottom:-80px;background:var(--tint);box-shadow:0 0 0 12px var(--tint);z-index:-1}.method b{font-size:24px;letter-spacing:-.035em;color:#13264a}.method small{letter-spacing:1.8px;font-weight:700}.method p{color:#52627a;font-size:14px;max-width:90%}.method .symbol{float:right;background:var(--tint);color:var(--accent);padding:10px;border-radius:13px}.symbol svg{display:block;width:25px;height:25px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.stTabs [data-baseweb=tab-list]{gap:6px;background:white;border:1px solid #e0e6f0;border-radius:15px;padding:6px;flex-wrap:wrap}.stTabs [data-baseweb=tab]{padding:12px 17px;border-radius:10px;font-weight:600;color:#405473}.stTabs [aria-selected=true]{background:#18386f;color:white!important}.stTabs [aria-selected=true] p{color:white!important}.stTabs [data-baseweb=tab-highlight]{display:none}
.stButton button,.stDownloadButton button{border-radius:12px;font-weight:650}.stButton button[kind=primary],.stDownloadButton button{background:linear-gradient(110deg,#2349bc,#315ee9)!important;color:white!important;border:0;box-shadow:0 5px 14px #315ee922}.stButton button:hover,.stDownloadButton button:hover{filter:brightness(1.07)}[data-testid=stVerticalBlockBorderWrapper],[data-testid=stExpander]{background:#ffffff;border-radius:15px;border-color:#dce5f1!important}[data-testid=stMetric]{background:#fff;border:1px solid #dce5f1;border-top:3px solid #315ee9;border-radius:16px;padding:18px;box-shadow:0 6px 20px #152e760b}[data-testid=stMetricValue]{color:#13264a;font-weight:750}[data-testid=stFileUploaderDropzone]{background:#eef5ff;border:1px dashed #7599d7;border-radius:14px}.footer{color:#64748b;font-size:12px;text-align:center;margin-top:30px}
@media(max-width:700px){.block-container{padding:3rem 1rem}.hero{padding:24px}.hero p{max-width:100%}.hero svg{opacity:.22}}@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style>""",unsafe_allow_html=True)
st.markdown("""<div class="hero"><svg viewBox="0 0 520 260" fill="none" aria-hidden="true"><defs><linearGradient id="flow" x1="0" x2="1"><stop stop-color="#73a4ff"/><stop offset="1" stop-color="#6cf5d5"/></linearGradient></defs><g stroke="url(#flow)" stroke-width="2" opacity=".55"><path d="M-20 230 C90 230 105 60 222 60 S340 220 550 30"/><path d="M-20 248 C90 248 125 81 222 81 S340 240 550 51"/><path d="M-20 266 C90 266 145 102 222 102 S340 260 550 72"/></g><g fill="#102c60" stroke="#85e9e5" stroke-width="1.5"><rect x="105" y="150" width="82" height="46" rx="12"/><rect x="220" y="38" width="82" height="46" rx="12"/><rect x="355" y="126" width="106" height="46" rx="12"/></g><g fill="#effbff" font-family="sans-serif" font-size="12" font-weight="600" text-anchor="middle"><text x="146" y="178">Observer</text><text x="261" y="66">Analyser</text><text x="408" y="154">Améliorer</text></g><g fill="#8df3df"><circle cx="105" cy="173" r="4"/><circle cx="302" cy="61" r="4"/><circle cx="461" cy="149" r="4"/></g></svg><div class="copy"><div class="eyebrow">INDUSTRIAL INTELLIGENCE · HUMAN × AI</div><h1>A3 NEXUS <span style="color:#8df3df">Flow.</span></h1><p>Trois intelligences, une démarche de progrès.<br>Des faits aux décisions, des décisions aux preuves.</p><span class="tagline">LEAN LAB / PDCA</span></div></div>""",unsafe_allow_html=True)
icons={'A':'<circle cx="12" cy="7" r="4"/><path d="M4 21v-3a8 8 0 0 1 16 0v3"/>','B':'<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4m6-4v4M9 18v4m6-4v4M2 9h4m-4 6h4m12-6h4m-4 6h4"/><circle cx="12" cy="12" r="2"/>','C':'<path d="M3 4h14v11H8l-5 4zM19 9h2v13l-4-4h-6"/>'}
for col,(letter,title,desc,color,tint) in zip(st.columns(3),[('A','Expert humain','Fiche historique importée, sans génération.','#315ee9','#e8efff'),('B','IA classique','Analyse statistique, ML et propositions techniques.','#007e83','#dff5ef'),('C','IA coach','Dialogue guidé et synthèse des réponses humaines.','#b34e35','#ffede5')]):
 col.markdown(f'<div class="method" style="--accent:{color};--tint:{tint};border-top:4px solid {color}"><span class="symbol"><svg viewBox="0 0 24 24">{icons[letter]}</svg></span><small style="color:{color}">MÉTHODE {letter}</small><br><b>{title}</b><p>{desc}</p></div>',unsafe_allow_html=True)
mode_platform=st.radio('Espace de travail',['IA classique ML · tous indicateurs','Laboratoire original A/B/C · MTTR'],horizontal=True)
if mode_platform.startswith('IA classique'):
 from core.ml_ui import run
 run()
 st.stop()
up=st.file_uploader('01 / Importer le classeur A3 (.xlsx)',type=['xlsx'])
if not up: st.info('Importez votre fichier Excel pour ouvrir le laboratoire. Aucune donnée industrielle n’est préchargée.'); st.stop()
key=hashlib.sha256(up.getvalue()).hexdigest()
@st.cache_data(show_spinner=False)
def load(data): return read_book(data)
try: raw,display=load(up.getvalue())
except Exception as e: st.error(f'Lecture impossible : {e}'); st.stop()
if st.session_state.get('case')!=key:
 for k in list(st.session_state):
  if k.startswith(('case_','score_','note_','edit_','chat_','lab_','cost_','why_')): del st.session_state[k]
 st.session_state.update(case=key,case_B={},case_C={},case_log=[],case_elapsed=None)
ss=st.session_state
pages=st.tabs(['01 · Dossier','02 · A3 humain','03 · IA classique','04 · IA coach','05 · Comparaison','06 · Investigation & coûts'])
with pages[0]:
 st.header('Dossier d’étude'); a,b,c=st.columns(3); a.metric('Onglets',len(raw)); b.metric('Cellules renseignées',sum(map(len,raw.values()))); c.metric('Méthodes',3)
 subject=st.text_input('Problème étudié',value=str(raw.get('Grille A3',{}).get('L3',up.name)),key='case_subject')
 st.warning('Comparaison rétrospective : le fichier contient déjà des analyses humaines et des résultats. B reçoit uniquement les tables sélectionnées ci-dessous ; ne pas utiliser les résultats futurs pour une évaluation prospective.')
 names=list(raw); gap=st.selectbox('Table de situation mensuelle (A:C, ligne 4+)',names,index=names.index('Gap analysis') if 'Gap analysis' in names else 0,key='case_gap'); pareto=st.selectbox('Table des causes (A:C, ligne 4+)',names,index=names.index('Pareto des causes') if 'Pareto des causes' in names else 0,key='case_pareto')
 target=st.number_input('Objectif MTTR commun (minutes)',min_value=.1,value=30.,key='case_target')
 with st.expander('Inspecter les cellules originales'):
  sh=st.selectbox('Onglet',names); st.dataframe(pd.DataFrame(list(display[sh].items()),columns=['Cellule','Valeur']),hide_index=True)
 mapping={}
 with st.expander('Rattachement des onglets aux rubriques A3'):
  for i,n in enumerate(names):
   default=deviner_section(n)
   if n=='STEP -7': default='etape_7'
   if n=='Feuil2': default='financier'
   if n=='5M': default='etape_4'
   if n=='Le mois le plus impacté': default='etape_2'
   if n=='Feuil1': default='etape_2'
   if n=='target setting': default='etape_5' # planning, pas objectif numérique
   if n.startswith('STEP2-Verification'): default='etape_4'
   if n.endswith('(2)'): default='ignorer' # variantes, à confirmer
   opts=['ignorer']+CLES; mapping[n]=st.selectbox(n,opts,index=opts.index(default),format_func=lambda k:TITRES.get(k,'Exclure'),key=f'case_map_{i}')
 A=construire_sections(display,mapping)
 if 'Gap analysis' in raw and mapping.get('Gap analysis')=='etape_2':
  g=raw['Gap analysis']; A['etape_3']=f"Objectif figurant dans Gap analysis!I6 : {g.get('I6','non renseigné')} min ; situation initiale H6 : {g.get('H6','non renseigné')} min.\n\n"+A['etape_3']
 st.caption('Les variantes (2) sont exclues par défaut ; les images et formes Excel ne sont pas transcrites. Vérifiez le rattachement.')
 confirm=st.checkbox('Je confirme que les deux tables et l’objectif correspondent au même cas et au périmètre étudié.',key='case_confirm')
 config_sig=(subject,gap,pareto,target,confirm)
 if ss.get('case_config')!=config_sig:
  ss.case_B={}; ss.case_C={}; ss.case_log=[]; ss.case_elapsed=None; ss.case_config=config_sig
  for x in list(ss):
   if x.startswith(("lab_","cost_","why_")): del ss[x]
  for x in list(ss):
   if x.startswith(('score_','note_','edit_','case_question_')): del ss[x]
 if confirm and st.button('Lancer l’analyse comparative',type='primary',key='case_launch',disabled=bool(ss.case_B)):
  t=time.perf_counter()
  try: ss.case_M,ss.case_D,ss.case_B,ss.case_warnings=analyse(raw,gap,pareto,target,subject); ss.case_B,ss.case_ml_hits=historical_augmentation(ss.case_B,subject,ss.case_D,key); ss.case_elapsed=time.perf_counter()-t; ss.lab_stage=1; ss.lab_B=proposals(ss.case_D); ss.lab_C=empty_actions(); ss.lab_valid=[]; ss.lab_coach_done=[]; st.success('A importé et B calculé. C attend les réponses du participant.')
  except Exception as e: st.error(str(e))
with pages[1]:
 st.header('A / Référence humaine'); st.caption('Transcription des cellules de la fiche historique, sans ajout automatique de causes ou résultats.')
 for k,title in SECTIONS:
  with st.expander(title,expanded=k=='etape_1'): st.text(A[k])
with pages[2]:
 st.header('B / Analyse autonome')
 if not ss.case_B: st.info('Confirmez le périmètre et lancez l’analyse dans Dossier.')
 else:
  for warning in ss.case_warnings: st.warning(warning)
  m,d=ss.case_M,ss.case_D
  a,b,c=st.columns(3); a.metric('Arrêts mensuels (min)',f'{m["Arrêts (min)"].sum():,.0f}'); b.metric('Pannes',int(m.Pannes.sum())); c.metric('MTTR pondéré',f'{m["Arrêts (min)"].sum()/m.Pannes.sum():.2f} min')
  a,b=st.columns(2)
  with a: st.altair_chart(alt.Chart(m).mark_bar(color='#315ee9',cornerRadiusTopLeft=5,cornerRadiusTopRight=5).encode(x=alt.X('Période:N',sort=None),y='MTTR (min):Q',tooltip=list(m.columns))+alt.Chart(pd.DataFrame({'cible':[target]})).mark_rule(color='#d34c54',strokeDash=[5,4]).encode(y='cible:Q'),use_container_width=True)
  with b: st.altair_chart(alt.Chart(d.head(12)).mark_bar(color='#007e83',cornerRadiusEnd=4).encode(y=alt.Y('Libellé:N',sort='-x'),x='Arrêts (min):Q',tooltip=['Libellé','Arrêts (min)','Part (%)','Cumul (%)']),use_container_width=True)
  with st.expander('Résultats ML et Pareto complet'): st.dataframe(d,hide_index=True); st.caption('Anomalies statistiques et groupes exploratoires, pas de mesure de précision ni preuve de cause.')
  for i,(k,title) in enumerate(SECTIONS,1):
   if i<=ss.get('lab_stage',1):
    with st.container(border=True): st.markdown('**'+title+'**'); st.markdown(ss.case_B[k])
  st.info('Poursuivez dans Investigation & coûts pour documenter les preuves et libérer les étapes suivantes.')
with pages[3]:
 st.header('C / Coaching collaboratif'); st.caption('Le coach questionne ; le participant produit les réponses. Aucun résultat fictif ne remplit la fiche.')
 mode=st.radio('Moteur de dialogue',['Coach technique adaptatif (local, sans API)','Coach technique génératif via OpenAI','Questionnaire Lean standard'],horizontal=True,key='case_mode')
 config=None
 if mode.startswith('Coach technique génératif'):
  api=st.text_input('Clé API (session uniquement)',type='password'); model=st.text_input('Identifiant du modèle API',value='gpt-4o-mini'); consent=st.checkbox('J’autorise l’envoi au service API du contexte technique (indicateurs, libellés Pareto, références de cellules et dialogue). Ne pas activer pour des données confidentielles sans autorisation.')
  if api and consent: config={'fournisseur':OPENAI,'modele':model,'api_key':api,'timeout':45}
  else: st.info('Sans clé et consentement, le coaching technique local reste actif.')
 coach_signature=(mode, config['modele'] if config else None, hashlib.sha256(config['api_key'].encode()).hexdigest() if config else None)
 if ss.get('case_coach_mode')!=coach_signature:
  ss.case_coach_mode=coach_signature
  for k in list(ss):
   if k.startswith('case_question_'): del ss[k]
 if not ss.case_B: st.info('Lancez d’abord le dossier commun.')
 else:
  ctx=terrain_context(subject,ss.case_M,ss.case_D,target,ss.case_warnings,gap,pareto)
  with st.expander('Contexte technique exploité par le coach',expanded=True):
   st.caption('Données du périmètre commun uniquement. Les libellés et anomalies ML ne prouvent pas une cause.')
   st.dataframe(pd.DataFrame(ctx['priorities']),hide_index=True)
   st.write(f"{ctx['peak']} : {ctx['minutes']:g} min / {ctx['count']} pannes · MTTR {ctx['mttr']:.2f} min · cible {target:g} min")
 def build_coach_sheet():
  return {k:'\n'.join('• '+e['reponse'].strip() for e in ss.case_log if e['etape']==k) or 'Non traité pendant le coaching' for k in CLES} | {'financier': '\n'.join('• '+e['reponse'].strip() for e in ss.case_log if e['etape']=='financier' or (e['etape'] in ('etape_5','etape_6') and any(x in e['reponse'].lower() for x in ('€','mad','coût','cout','gain','budget','bénéfice')))) or 'Non traité pendant le coaching'}
 with st.expander('Sauvegarder / restaurer le dialogue C'):
  st.download_button('Sauvegarder mes réponses (JSON)',json.dumps({'sha256':key,'dialogue':ss.case_log},ensure_ascii=False,indent=2),'A3_dialogue_C.json','application/json',key='chat_backup')
  backup=st.file_uploader('Restaurer un dossier JSON A3 ou une sauvegarde du dialogue',type=['json'],key='chat_backup_upload')
  if backup and st.button('Restaurer les réponses',key='chat_restore'):
   try:
    obj=json.loads(backup.getvalue()); entries=obj['dialogue']
    if not ss.case_B: raise ValueError('Lancez d’abord l’analyse du dossier.')
    if obj.get('sha256')!=key: raise ValueError('Ce fichier ne correspond pas au classeur actuel.')
    if not isinstance(entries,list) or not all(isinstance(e,dict) and e.get('etape') in CLES and isinstance(e.get('question'),str) and isinstance(e.get('reponse'),str) for e in entries): raise ValueError('Format de dialogue invalide.')
    ss.case_log=[dict(etape=e['etape'],question=e['question'],reponse=e['reponse'],question_banque=e.get('question_banque',''),type=e.get('type','question')) for e in entries]
    ss.lab_coach_done=[]; ss.case_C=build_coach_sheet() if entries else {}
    for k in list(ss):
     if k.startswith(('case_question_','edit_C_','edit_fish_C_','edit_why_C_','chat_edit_')): del ss[k]
    st.rerun()
   except Exception as exc: st.error(f'Restauration impossible : {exc}')
 completed=ss.get('lab_coach_done',[])
 allowed=CLES[:min(max([CLES.index(k)+1 for k in completed]+[0])+1,len(CLES))]
 for e in ss.case_log:
  if e["etape"] in CLES and e["etape"] not in allowed: allowed=CLES[:CLES.index(e["etape"])+1]
 st.caption(f"Étapes validées : {len(set(completed)&set(CLES[:7]))}/7")
 step=st.selectbox('Étape du coaching',allowed,format_func=lambda k:TITRES[k],key='case_step')
 hist=[e for e in ss.case_log if e['etape']==step]
 for idx,e in [(i,e) for i,e in enumerate(ss.case_log) if e["etape"]==step]:
  with st.chat_message('assistant'): st.write(e['question'])
  with st.chat_message('user'):
   st.write(e['reponse'])
   with st.expander('Modifier cette réponse'):
    rev=hashlib.sha256(e['reponse'].encode()).hexdigest()[:12]
    changed=st.text_area('Réponse corrigée',e['reponse'],key=f'chat_edit_{idx}_{rev}')
    if st.button('Enregistrer la correction',key=f'chat_save_{idx}'):
     if not changed.strip(): st.warning('La réponse ne peut pas être vide.')
     else:
      ss.case_log[idx]={**e,'reponse':changed.strip()}
      for k in list(ss):
       if k.startswith('case_question_'): del ss[k]
      if ss.case_C: ss.case_C=build_coach_sheet()
      ss.lab_coach_done=[k for k in completed if k!=step]
      for k in list(ss):
       if k.startswith(('edit_C_','edit_fish_C_','edit_why_C_')): del ss[k]
      st.rerun()
 qkey='case_question_'+step
 if not ss.case_B:
  q={'type':'etape_couverte','motif':'Analyse requise'}
 elif qkey in ss: q=ss[qkey]
 else:
  if mode=='Questionnaire Lean standard':
   q=question_suivante_banque(step,hist) if step!='financier' else ({'type':'question','question_banque':'finance','question':'Quels coûts, bénéfices et justificatifs avez-vous mesurés ?'} if not hist else {'type':'etape_couverte'})
  else:
   with st.spinner('Préparation de la question technique…'):
    q=adaptive_question(config,step,ctx,hist,ss.case_log)
  ss[qkey]=q
 if ss.case_B and q.get('motif'): st.caption(q['motif'])
 if ss.case_B and q['type']!='etape_couverte':
  with st.chat_message('assistant'): st.write(q['question'])
  answer=st.chat_input('Votre réponse factuelle (ou données manquantes)',key='chat_answer')
  if answer:
   ss.case_log.append(dict(etape=step,question=q['question'],question_banque=q.get('question_banque',''),type=q['type'],reponse=answer)); ss.pop(qkey,None); ss.lab_coach_done=[k for k in completed if k!=step]; ss.case_C=build_coach_sheet() if ss.case_C else {}; st.rerun()
 elif ss.case_B:
  st.success('Questions terminées. Relisez les réponses et identifiez les preuves manquantes.')
  if step not in completed and st.button('Valider la synthèse de cette étape',key='lab_coach_validate_'+step):
   ss.lab_coach_done=completed+[step]; st.rerun()
 if st.button('Construire la fiche C à partir des réponses',type='primary',disabled=not bool(ss.case_log)):
  ss.case_C=build_coach_sheet()
 if ss.case_C:
  st.caption('Fiche définitive après validation des sept étapes ; sinon brouillon provisoire.')
  cf,cw=coach_diagrams(ss.case_log)
  with st.expander('Analyse causale extraite du dialogue C'):
   st.write(cf); st.write(cw)
 for k,title in SECTIONS:
  if ss.case_C:
   with st.expander(title): st.markdown(ss.case_C[k])
with pages[4]:
 st.header('Comparaison / même grille, mêmes exigences'); st.caption('Évaluation humaine explicite : aucune note ni durée humaine n’est inventée. Les propositions et résultats historiques ne sont pas équivalents.')
 versions={'A':A,'B':ss.case_B if ss.get('lab_stage',1)>=8 else {},'C':ss.case_C}
 cols=st.columns(3)
 for col,(v,sections) in zip(cols,versions.items()): col.metric(f'{v} · rubriques renseignées',f'{sum(est_remplie(x) for x in sections.values())}/8')
 for k,title in SECTIONS:
  with st.expander(title):
   for col,(v,sections) in zip(st.columns(3),versions.items()):
    col.markdown('**Méthode '+v+'**'); col.markdown(sections.get(k,'Non généré'))
 st.subheader('Simulation prospective · hypothèses communes')
 st.caption('Ce calcul de sensibilité n’est pas un résultat observé ni une prédiction de la performance des méthodes.')
 if ss.case_B:
  baseline=float(ss.case_M['Arrêts (min)'].sum()/ss.case_M.Pannes.sum()); nb=int(ss.case_M.Pannes.sum()); scenario=[]
  for v,col in zip(versions,st.columns(3)):
   reduction=col.number_input(f'{v} · réduction MTTR supposée (%)',min_value=0.,max_value=100.,value=0.,step=1.,key='case_sim_'+v)
   mttr=baseline*(1-reduction/100); scenario.append({'Méthode':v,'MTTR simulé (min)':mttr,'Arrêts évités (min)':nb*(baseline-mttr),'Objectif atteint':mttr<=target})
  st.dataframe(pd.DataFrame(scenario),hide_index=True)
 else: scenario=[]; st.info('Lancez le calcul B pour disposer d’une situation de départ chiffrée.')
 st.subheader('Grille d’évaluation indépendante')
 st.caption('0 = absent/incorrect ; 1 = très faible ; 2 = partiel ; 3 = acceptable ; 4 = solide ; 5 = complet et justifié. Non évalué exclut le critère.')
 rows=[]
 for crit in ['Qualité : cohérence et preuves','Faisabilité : actions applicables','Fiabilité : chiffres et traçabilité']:
  st.write(crit)
  for col,(v,sections) in zip(st.columns(3),versions.items()):
   val=col.selectbox(v,['Non évalué',0,1,2,3,4,5],key=f'score_{crit}_{v}',disabled=not sections); note=col.text_input('Justification',key=f'note_{crit}_{v}',disabled=not sections); rows.append({'Méthode':v,'Critère':crit,'Note':val if sections else 'Non évalué','Justification':note if sections else ''})
 st.dataframe(pd.DataFrame(rows),hide_index=True)
 st.subheader('Temps et traçabilité'); st.write('Temps machine B mesuré : '+(f'{ss.case_elapsed:.3f} s' if ss.case_elapsed is not None else 'non mesuré')+' (calcul uniquement, hors validation).')
 durations={}
 for v,col in zip(['A','B','C'],st.columns(3)):
  durations[v]=col.text_input(f'{v} · temps humain total (min)',placeholder='Non mesuré',key='case_time_'+v)
 conclusion=st.text_area('Conclusion de l’évaluateur',key='case_conclusion')
 export={'probleme':subject,'fichier':up.name,'sha256':key,'objectif':target,'tables':[gap,pareto],'fiches':versions,'notes':rows,'simulation_hypothetique':scenario,'temps_humain_min':durations,'calcul_B_secondes':ss.case_elapsed,'dialogue':ss.case_log,'conclusion':conclusion,'avertissements':ss.get('case_warnings',[]) if ss.case_B else []}
 st.download_button('Exporter le dossier complet JSON',json.dumps(export,ensure_ascii=False,indent=2,default=str),'A3_NEXUS.json','application/json')
 for v,col in zip(versions,st.columns(3)):
  col.download_button('Exporter A3 '+v,'# A3 '+v+' — '+subject+'\n\n'+'\n\n'.join('## '+title+'\n\n'+versions[v].get(k,'Non généré') for k,title in SECTIONS),f'A3_{v}.md',disabled=not versions[v])
 if ss.case_B:
  st.subheader('Coût des contremesures · EUR')
  st.caption('Budget direct conditionnel, non coût d’arrêt évité. Même périmètre et convention à confirmer. Aucun classement automatique.')
  compare=[]
  for v in ['A','B','C']:
   if v=='A':
    known=st.checkbox('A · coût historique vérifié et comparable',key='cost_A_ok')
    value=st.number_input('A · coût direct (EUR)',min_value=0.,value=0.,key='cost_A_value') if known else None
    if 'Feuil2' in raw: st.caption(f"Feuil2!F8 = {raw['Feuil2'].get('F8','—')} ; F20 = {raw['Feuil2'].get('F20','—')}. Deux variantes, ne pas additionner sans validation du périmètre et de la devise.")
    compare.append({'Méthode':v,'Bas (€)':value,'Central (€)':value,'Haut (€)':value,'Nature':'Historique saisi' if known else 'Non validé'})
   else:
    lo,mid,hi=budget(ss.get('lab_'+v,empty_actions()));compare.append({'Méthode':v,'Bas (€)':lo,'Central (€)':mid,'Haut (€)':hi,'Nature':'Estimation conditionnelle' if mid is not None else 'Non chiffré'})
  st.dataframe(pd.DataFrame(compare),hide_index=True)
  chart=pd.DataFrame(compare).dropna(subset=['Central (€)'])
  if len(chart): st.altair_chart(alt.Chart(chart).mark_bar(color='#315ee9').encode(x='Méthode:N',y='Central (€):Q',tooltip=list(chart.columns)),use_container_width=True)
with pages[5]:
 st.header('Atelier d’investigation · de la preuve au budget')
 if not ss.case_B: st.info('Lancez l’analyse commune dans Dossier.')
 else:
  stage=ss.get('lab_stage',1)
  st.progress(min(stage-1,7)/7,text=f'Phase {min(stage,7)} / 7 · {"Restitution ouverte" if stage>=8 else TITRES[CLES[stage-1]]}')
  st.caption('Valider une étape signifie que son contenu a été relu, pas que les hypothèses sont démontrées.')
  if stage<=7:
   st.markdown(ss.case_B[CLES[stage-1]])
   if stage!=4 and stage!=5:
    st.text_area('Observations / réserves de validation',key='lab_review_'+str(stage))
  if stage>=4:
   for v in ['B','C']:
    st.subheader('Méthode '+v+' · registre causal et contremesures conditionnelles')
    if v=='C': st.caption('Saisissez uniquement les hypothèses et actions issues du dialogue C. Aucun transfert automatique depuis B.')
    df=ss.get('lab_'+v,empty_actions())
    # Keep a stable input snapshot; widget edits are applied to the snapshot rather than fed back into it.
    initial=ss.setdefault('lab_initial_'+v,df.copy())
    cfg={k:st.column_config.TextColumn(k) for k in FIELDS if k not in ['Pièces (€)','Heures','Taux €/h','Autres (€)','Statut']}
    cfg.update({k:st.column_config.NumberColumn(k,min_value=0.,format='%.2f') for k in ['Pièces (€)','Heures','Taux €/h','Autres (€)']})
    cfg['Statut']=st.column_config.SelectboxColumn('Statut',options=['À vérifier','Confirmée par humain','Rejetée'],default='À vérifier',required=True)
    edited=st.data_editor(initial,num_rows='dynamic',column_config=cfg,key='lab_editor_'+v,hide_index=True,use_container_width=True).fillna('')
    invalid=edited[(edited['Statut']=='Confirmée par humain') & (edited['Preuve'].astype(str).str.strip()=='')]
    if len(invalid):
     st.warning('Une confirmation sans preuve est non valide. Complétez les références de mesure.')
     edited.loc[invalid.index,'Statut']='À vérifier'
    ss['lab_'+v]=edited
    with st.expander('5 Pourquoi · chaîne progressive',expanded=False):
     selected=st.selectbox('Phénomène étudié', ['']+edited['Phénomène'].astype(str).tolist(),key='why_focus_'+v)
     chain=[]
     for i in range(5):
      if i and not chain[-1]: break
      q=st.text_input(f'Pourquoi {i+1} ? Réponse / mécanisme',key=f'why_{v}_{i}_{selected}') if selected else ''
      chain.append(q)
      if q: st.text_input('Preuve ou essai à réaliser',key=f'why_proof_{v}_{i}_{selected}')
     ss['lab_chain_'+v]=[f'{x} | preuve : {ss.get(f"why_proof_{v}_{i}_{selected}","") or "à établir"}' for i,x in enumerate(chain) if x]
    lo,mid,hi=budget(edited)
    st.caption('Hypothèses budgétaires initiales B : forfaits illustratifs, 25 EUR/h et frais indicatifs; remplacez par devis / taux internes. Sensibilité arbitraire −20 % / +30 %, non intervalle statistique.')
    if mid is not None:
     a,b,c=st.columns(3);a.metric('Bas',f'{lo:,.2f} €');b.metric('Central',f'{mid:,.2f} €');c.metric('Haut',f'{hi:,.2f} €')
    else: st.info('Budget incomplet ou absent.')
  if stage<=7:
   ok=st.checkbox('Je valide la revue de cette phase et accepte les réserves documentées.',key='lab_check_'+str(stage))
   if st.button('Passer à la phase suivante',disabled=not ok,key='lab_next_'+str(stage),type='primary'):
    ss.lab_stage=stage+1;st.rerun()
  else: st.success('Les sept phases B ont été relues. Les exports restent des dossiers de travail si les preuves sont incomplètes.')
st.markdown('<div class="footer">A3 NEXUS · Laboratoire expérimental · Validation humaine obligatoire</div>',unsafe_allow_html=True)

# Documents de restitution : même format et mêmes indicateurs initiaux.
from report import export_pdf, human_summary
import zipfile

st.divider()
st.header('06 / Atelier de restitution A3')
st.caption('Fiches A3 paysage, diagrammes et annexes. Les graphiques initiaux sont communs ; les résultats futurs ne sont pas attribués aux méthodes B ou C.')
if ss.case_B:
 st.caption('Exports disponibles en cours de travail ; les preuves et validations restent nécessaires.')
 summaries={'A':human_summary(raw,A),'B':ss.case_B.copy(),'C':ss.case_C.copy()}
 for v in ['B','C']:
  if summaries[v]:
   df=ss.get('lab_'+v,empty_actions())
   summaries[v]['etape_4']+='\n'+describe(df)
   summaries[v]['etape_5']+='\n'+'\n'.join(f"{r['ID']} : {r['Action conditionnelle']} (hypothèse {r['Statut']})" for _,r in df.iterrows())
   if not df.empty: summaries[v]['financier']+='\n'+cost_text(df)
   if v=='C' and not set(CLES[:7])<=set(ss.get('lab_coach_done',[])): summaries[v]['etape_1']='BROUILLON — coaching non intégralement validé.\n'+summaries[v]['etape_1']
   if v=='B' and ss.get('lab_stage',1)<8: summaries[v]['etape_1']='BROUILLON — revue non terminée.\n'+summaries[v]['etape_1']
 if ss.get('cost_A_ok'): summaries['A']['financier']+=f"\nCoût historique saisi et déclaré comparable : {ss.get('cost_A_value',0):.2f} EUR."

 pdfs={}
 for v,col in zip(summaries,st.columns(3)):
  with col:
   st.subheader({'A':'A · Humain','B':'B · IA classique','C':'C · IA coach'}[v])
   if not summaries[v]: st.info('Construire la fiche avant export.');continue
   with st.expander('Préparer la synthèse et les preuves'):
    edited={}
    for k,title in SECTIONS:
     initial=summaries[v].get(k,'Non renseigné')
     sig=hashlib.sha256(initial.encode()).hexdigest()[:12]
     edited[k]=st.text_area(title,initial,key=f'edit_{v}_{k}_{sig}',height=120,disabled=v=='A')
    fish={}; whys=[]
    auto_fish,auto_whys=classic_diagrams(ss.case_D) if v=='B' else coach_diagrams(ss.case_log) if v=='C' else ({},[])
    if v in ['B','C']:
     df=ss.get('lab_'+v,empty_actions())
     for name in auto_fish:
      extra=' ; '.join(f"{r['Hypothèse']} ({r['Statut']})" for _,r in df.iterrows() if r['M']==name and str(r['Hypothèse']).strip())
      if extra: auto_fish[name]+=' ; Registre : '+extra
     manual=ss.get('lab_chain_'+v,[])
     for i,x in enumerate(manual[:5]): auto_whys[i]=x
    for name in ['Machine','Matière','Milieu','Méthode','Main-d’œuvre']:
     default=auto_fish.get(name,'À vérifier')
     if v=='A' and '5M' in raw:
      letter={'Machine':'B','Matière':'C','Milieu':'D','Méthode':'E','Main-d’œuvre':'F'}[name];default=' ; '.join(str(raw['5M'].get(letter+str(i))) for i in range(3,19) if raw['5M'].get(letter+str(i))) or 'À vérifier'
     sig=hashlib.sha256(default.encode()).hexdigest()[:12]
     fish[name]=st.text_area('5M · '+name,default,key=f'edit_fish_{v}_{name}_{sig}',disabled=v=='A')
    for i in range(5):
     default=auto_whys[i] if i<len(auto_whys) else 'Non établi - à vérifier'
     sig=hashlib.sha256(default.encode()).hexdigest()[:12]
     whys.append(st.text_area(f'Pourquoi {i+1} · réponse / preuve',default,key=f'edit_why_{v}_{i}_{sig}',disabled=v=='A'))
   pdfs[v]=export_pdf(v,subject,edited,ss.case_M,ss.case_D,target,ss.case_warnings,fish,whys,actions=ss.get('lab_'+v) if v!='A' else None,annex=A if v=='A' else None)
   st.download_button('Télécharger A3 '+v+' (PDF)',pdfs[v],f'A3_{v}_NEXUS.pdf','application/pdf',key='pdf_'+v,type='primary')
 if len(pdfs)==3:
  buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
   for v,data in pdfs.items():z.writestr(f'A3_{v}_NEXUS.pdf',data)
  st.download_button('Télécharger les trois A3 (ZIP)',buf.getvalue(),'A3_NEXUS_3_fiches.zip','application/zip')
else: st.info('Lancez l’analyse du dossier pour préparer les exports.')
