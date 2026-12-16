"""Apprentissage par analogie : TF-IDF + voisins proches sur les couples cause/action réels.
Aucun LLM, aucune extrapolation de gains, aucun résultat futur utilisé comme entrée.
"""
from pathlib import Path
from hashlib import sha256
import re, unicodedata, io
from openpyxl import load_workbook
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import FeatureUnion
from core.a3 import CLES

ROOT = Path(__file__).resolve().parents[1] / 'data' / 'historique'

def normalise(text):
    s = ''.join(c for c in unicodedata.normalize('NFKD',str(text).lower()) if not unicodedata.combining(c))
    # Enrichissement bilingue déterministe, avant apprentissage des poids TF-IDF.
    terms = {'scrap':'rebut dechet','broken':'casse rupture','connector':'connecteur','tube holder':'support tube maintien','flaring':'evasement','worn':'use usure','setup':'reglage set-up','set-up':'reglage setup','alignment':'alignement coaxialite','clearance':'jeu geometrie','temperature':'chauffage thermique','barrel':'cavite moule','bulbing':'bulbe formage','slippage':'glissement','clamp':'pince serrage','spring':'ressort','preventive':'preventif maintenance','vibration':'vibrations','downtime':'arret panne mttr','counterpart':'contrepartie','visual aid':'aide visuelle','geometry':'geometrie','defect':'defaut','length':'longueur','assembly':'assemblage','tool':'outil outillage','screws':'vis','nuts':'ecrous','cylinder':'verin'}
    for a,b in terms.items():
        if re.search(r'\b'+re.escape(a)+r'\b',s): s+=' '+b
        elif any(re.search(r'\b'+re.escape(w)+r'\b',s) for w in b.split()): s+=' '+a
    return s

def extract_case(data, name):
    wb=load_workbook(io.BytesIO(data),read_only=True,data_only=True)
    records=[]; digest=sha256(data).hexdigest()
    try:
        for ws in wb:
            key=re.sub(r'\s+','',ws.title.lower())
            if key=='contermeasuresnew': start=5; problem,root,action=3,5,6; family='MTTR'
            elif key=='step5':
                start=3; problem=2; root=2; family='Scrap'
                action=next((i for i in (3,4) if 'countermeasure' in str(ws.cell(1,i).value).lower()),None)
                if action is None: continue
            else: continue
            for i,row in enumerate(ws.iter_rows(min_row=start,max_col=max(problem,root,action),values_only=True),start):
                p,r,a=(row[j-1] for j in (problem,root,action))
                if not all(isinstance(x,str) and x.strip() for x in (p,r,a)): continue
                records.append(dict(source=name,sha256=digest,sheet=ws.title,row=i,problem=p.strip(),cause=r.strip(),action=a.strip(),family=family))
    finally: wb.close()
    return records

def corpus():
    return [r for path in sorted(ROOT.glob('*.xlsx')) for r in extract_case(path.read_bytes(),path.name)]

def retrieve(records, query, excluded_hash=None, excluded_names=(), k=4, min_score=.12):
    rows=[r for r in records if r['sha256']!=excluded_hash and r['source'] not in excluded_names]
    if not rows or not query.strip(): return []
    vector=FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)),('char',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True))])
    X=vector.fit_transform([normalise(r['problem']+' '+r['cause']) for r in rows])
    q=vector.transform([normalise(query)])
    if not q.nnz: return []
    model=NearestNeighbors(metric='cosine',algorithm='brute').fit(X)
    dist,idx=model.kneighbors(q,n_neighbors=min(k,len(rows)))
    return [dict(rows[i],score=max(0.,1-float(d))) for d,i in zip(dist[0],idx[0]) if 1-d>=min_score]

def reference(r): return f"{r['source']} | {r['sheet']} | ligne {r['row']}"

def augment(sections,hits):
    sections=sections.copy()
    if not hits:
        sections['etape_4']+='\n\nML historique : aucune analogie suffisamment proche ; investigation terrain nécessaire.'
        return sections
    sections['etape_4']+='\n\n**Hypothèses par analogie ML (non confirmées)**\n'+'\n'.join(f"- {r['cause']} — similarité {r['score']:.2f} ; source : {reference(r)}." for r in hits)
    sections['etape_5']+='\n\n**Contremesures historiques à adapter et valider**\n'+'\n'.join(f"- Étudier la pertinence de : {r['action']} (source : {reference(r)}). Vérifier spécifications, sécurité, faisabilité et preuves ; responsable/date/coût à définir." for r in hits)
    return sections

def generate(records, subject, facts, metric, unit, baseline, target, excluded_hash=None, excluded_names=(), k=4, min_score=.12):
    hits=retrieve(records,subject+' '+facts,excluded_hash,excluded_names,k,min_score)
    base={k:'' for k in CLES}
    base['etape_1']=f'**Problème :** {subject}\n\n**Observations saisies :** {facts}\n\nConfinement proposé : identifier le périmètre, tracer les écarts et faire valider les mesures de protection par le site.'
    base['etape_2']=f'Indicateur initial déclaré : {metric} = {baseline:g} {unit}. Les volumes, périodes et conditions de mesure restent à documenter si non renseignés.'
    base['etape_3']=f'Cible déclarée : {target:g} {unit}. Écart absolu à réduire : {max(0,baseline-target):g} {unit}. Réduction relative nécessaire : {max(0,1-target/baseline)*100:.2f} %.' if baseline>0 else f'Cible : {target:g} {unit}. Réduction relative non calculable (base nulle).'
    base['etape_4']='Analyser les causes candidates par observation, 5 pourquoi et essais ; ne pas considérer une analogie comme une preuve.'
    base['etape_5']='Prioriser les hypothèses selon leur pertinence locale. Définir un pilote, un responsable, une échéance et les critères d’acceptation après validation technique.'
    base['etape_6']=f'Mesurer {metric} après pilote selon le même périmètre et la même méthode. Comparer à la cible {target:g} {unit}. Résultat non observé.'
    base['etape_7']='Si efficacité démontrée : mettre à jour les standards, former les opérateurs, organiser un audit et un suivi périodique.'
    base['financier']='Non chiffré : renseigner les coûts et les gains réellement mesurés, dans la même devise et sur le même horizon. B/C = gains / coûts si coûts > 0.'
    return augment(base,hits),hits
