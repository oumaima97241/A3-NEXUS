import io,json,hashlib,time
import pandas as pd
import streamlit as st
from core.a3 import SECTIONS
from core.ml_a3 import corpus,generate,reference
from core.fiche_classique import construire_sections,deviner_section,lire_affichage

@st.cache_data(show_spinner=False)
def load_corpus(): return corpus()

def run():
    st.header('B / Atelier ML historique · tous indicateurs')
    st.caption('Apprentissage par analogie (TF-IDF + k plus proches voisins). Fonctionnement local, sans API. Les propositions restent à valider.')
    rows=load_corpus(); sources=sorted({r['source'] for r in rows})
    a,b,c=st.columns(3); a.metric('A3 historiques',len(sources)); b.metric('Couples cause / action',len(rows)); c.metric('Moteur','TF-IDF / kNN')
    with st.expander('Corpus et provenance'):
        st.dataframe(pd.DataFrame(rows).drop(columns=['sha256']),hide_index=True)
    upload=st.file_uploader('Classeur actuel (facultatif ; référence humaine A)',type=['xlsx'],key='ml_current')
    digest=hashlib.sha256(upload.getvalue()).hexdigest() if upload else None
    excluded=st.multiselect('Exclure les dossiers du même cas (obligatoire pour une évaluation indépendante)',sources,default=[s for s in sources if any(r['source']==s and r['sha256']==digest for r in rows)])
    st.caption('Le fichier exact est aussi exclu automatiquement par SHA-256. Excluez manuellement les variantes du même dossier. Aucune mesure de précision n’est déduite des trois projets.')
    subject=st.text_input('Intitulé du problème',key='ml_subject')
    facts=st.text_area('Observations AVANT intervention : défauts, symptômes, contexte technique',key='ml_facts',placeholder='Ex. Défaut de géométrie du tube, glissement au serrage, variation du réglage...')
    metric=st.selectbox('Indicateur',['Taux de rebut','MTTR','Autre']); unit='%' if metric=='Taux de rebut' else 'min' if metric=='MTTR' else st.text_input('Unité',value='unités')
    a,b=st.columns(2); initial=a.number_input('Valeur initiale (en '+unit+')',min_value=0.,format='%.4f',key='ml_initial'); target=b.number_input('Objectif (en '+unit+')',min_value=0.,format='%.4f',key='ml_target')
    k=st.slider('Nombre maximal d’analogies',1,8,4); threshold=st.slider('Similarité minimale (heuristique)',0.05,0.80,0.12,0.01)
    signature=hashlib.sha256(repr((digest,excluded,subject,facts,metric,unit,initial,target,k,threshold)).encode()).hexdigest()
    if st.button('Générer automatiquement A3 B',type='primary',disabled=not(subject.strip() and facts.strip() and rows)):
        if metric=='Taux de rebut' and (initial>100 or target>100): st.error('Saisissez les taux en pourcentage entre 0 et 100.')
        else:
            t=time.perf_counter(); sections,hits=generate(rows,subject,facts,metric,unit,initial,target,digest,excluded,k,threshold)
            st.session_state['ml_result']=(signature,sections,hits,time.perf_counter()-t)
    result=st.session_state.get('ml_result')
    if not result or result[0]!=signature: return
    _,sections,hits,elapsed=result
    st.metric('Temps de calcul B (hors validation)',f'{elapsed:.3f} s')
    if hits:
        st.subheader('Analogies apprises et traçables'); st.dataframe(pd.DataFrame([{'Source':reference(r),'Similarité':round(r['score'],3),'Cause historique':r['cause'],'Action historique':r['action']} for r in hits]),hide_index=True)
    else: st.warning('Aucune analogie retenue. Le brouillon contient seulement des démarches de vérification.')
    A={}
    if upload:
        with st.expander('A · Fiche humaine importée (hors apprentissage du cas)'):
            display=lire_affichage(io.BytesIO(upload.getvalue())); A=construire_sections(display,{s:deviner_section(s) for s in display})
            for key,title in SECTIONS: st.write(title,A[key])
    st.subheader('B · Fiche A3 générée, modifiable')
    edited={}; validated={}
    for key,title in SECTIONS:
        with st.expander(title,expanded=True):
            edited[key]=st.text_area('Contenu',sections[key],key=f'ml_edit_{signature}_{key}',height=180)
            validated[key]=st.checkbox('Rubrique relue (ne vaut pas preuve)',key=f'ml_ok_{signature}_{key}')
    doc='# A3 B — '+subject+'\n\nStatut : brouillon à valider sur le terrain\n\n'+'\n\n'.join('## '+title+'\n\n'+edited[key] for key,title in SECTIONS)
    st.download_button('Exporter A3 B (Markdown)',doc,'A3_B_ML.md','text/markdown')
    st.download_button('Exporter dossier et provenance (JSON)',json.dumps({'subject':subject,'A':A,'B':edited,'analogies':hits,'reviewed':validated,'elapsed_seconds':elapsed,'excluded':excluded,'input':{'observations':facts,'metric':metric,'unit':unit,'baseline':initial,'target':target}},ensure_ascii=False,indent=2),'A3_B_ML.json','application/json')
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.pagesizes import A3,landscape
    from xml.sax.saxutils import escape
    buf=io.BytesIO(); styles=getSampleStyleSheet(); story=[Paragraph(escape('A3 B · '+subject),styles['Title']),Paragraph('Brouillon ML — validation terrain obligatoire',styles['Normal'])]
    for key,title in SECTIONS:
        story.append(Paragraph(escape(title),styles['Heading2']))
        for line in edited[key].splitlines():
            if line.strip(): story.append(Paragraph(escape(line.replace('**','')),styles['BodyText']))
        story.append(Spacer(1,8))
    SimpleDocTemplate(buf,pagesize=landscape(A3)).build(story)
    st.download_button('Exporter A3 B (PDF paysage)',buf.getvalue(),'A3_B_ML.pdf','application/pdf')
