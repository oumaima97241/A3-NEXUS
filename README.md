# A3 NEXUS — Human × AI

Application Python Streamlit. Le projet n'est pas un site HTML statique. Les styles CSS sont intégrés à l'interface Python.

## Lancer sous Windows
Décompresser l'archive entière, ouvrir le dossier A3_NEXUS dans VS Code, ouvrir un terminal dans ce dossier, puis :

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Importer le classeur Excel fourni séparément. Aucun classeur industriel n'est inclus dans cette archive afin d'éviter sa publication accidentelle. Le moteur a été conçu et testé pour le schéma Bulbing : les deux tables A:C (libellé, minutes, nombre de pannes), dès la ligne 4. Pour un autre schéma, adapter engine.py. Vérifier les correspondances des onglets et la cible, confirmer le périmètre et lancer le calcul.

A : lecture de la fiche historique, sans IA. Les dessins, zones de texte et images intégrés dans Excel ne sont pas retranscrits. Les cellules sont consultables et le rattachement des onglets est modifiable. B : statistiques, Pareto recalculé, clustering K-means et Isolation Forest exploratoires sur les agrégats, puis rédaction par règles et connaissances Lean explicites. Pas de modèle causal ni d'apprentissage supervisé. C : chatbot local guidé par règles ou IA générative via une clé API personnelle, avec consentement avant envoi des réponses. Les réponses humaines sont conservées et structurées. Les notes et les durées humaines sont renseignées par l'évaluateur ; aucune performance fictive. La simulation prospective repose sur des hypothèses manuelles, distinctes des résultats observés. Exports Markdown et JSON. Les résultats restent dans la session Streamlit : exporter avant de fermer.

## Publication
Publier app.py, engine.py, requirements.txt, core/ et config/ sur GitHub puis déployer app.py sur Streamlit Community Cloud. Ne pas publier de données confidentielles ni de clés API. Ne pas importer de données industrielles confidentielles sur un serveur public sans autorisation.

## Édition restitution PDF
L'atelier de restitution apparaît en bas de l'application après le calcul B. Chaque export contient une synthèse A3 paysage, un Ishikawa/5 Pourquoi, une analyse visuelle et une annexe. A est une référence historique ; B est une proposition exploratoire ; C dépend des réponses effectives et des synthèses éditées par le participant. Les causes ne sont jamais prouvées par le clustering. Renseigner les champs de preuve et valider les contremesures avant usage industriel. Les trois PDF peuvent être téléchargés séparément ou ensemble. Les diagrammes initiaux sont communs, non des résultats propres aux trois méthodes. Le module local de coaching est un système à règles, pas un LLM. Le classeur n'est pas livré pour préserver sa confidentialité.

## Édition Flow
Dans Dossier, importez le classeur, confirmez les deux tables et lancez l’analyse. Dans Investigation & coûts, relisez successivement les sept phases B. Le registre causal est éditable; chaque hypothèse confirmée doit être accompagnée d’une preuve. Les cinq Pourquoi sont saisis progressivement. Dans C, répondez au coach et validez chaque étape. Le registre C doit être alimenté par le participant à partir de son dialogue (pas de copie automatique de B). Le guidage local est un questionnaire à règles, pas un modèle génératif. Le mode API est optionnel.
Les estimations B sont des forfaits de démonstration en EUR, non devis, et la fourchette −20/+30 % est une sensibilité illustrative. C doit être chiffré à partir des actions réellement proposées. Comparez seulement des périmètres identiques. Le budget ne signifie pas que les actions ont été autorisées ou exécutées. Aucun résultat après intervention n’est inventé. Les exports PDF sont ouverts après revue des sept étapes B; C requiert ses sept validations et sa construction. L'application n'est pas un système de validation industrielle.


Interface Flow : bleu nuit, cobalt, turquoise et corail ; décor de flux et pictogrammes. Moteurs de calcul inchangés.

## Mise à jour Flow — correction des diagrammes et du coaching
- B construit automatiquement cinq hypothèses successives avec contrôles proposés à partir du premier libellé du Pareto recalculé. Il ne s'agit pas de causes prouvées par le ML.
- C extrait les cinq rubriques explicites (Machine :, Matière :, Milieu :, Méthode :, Main-d’œuvre :) et les réponses aux cinq lignes « Pourquoi ... ? Réponse » du dialogue de l'étape 4. Les éléments absents restent à documenter. Le participant peut compléter/corriger les diagrammes dans l'atelier de restitution.
- Chaque réponse du coach est modifiable ; une modification annule la validation de l'étape concernée et actualise une fiche C déjà construite. Les autres réponses restent présentes.
- Les PDF provisoires sont accessibles après l'analyse commune et la construction C, sans attendre les sept validations. Ils restent des brouillons si les validations manquent.
- Sauvegarder/restaurer le dialogue C via JSON : l'ancien export « dossier complet JSON » est compatible avec le même classeur. Une restauration requiert une nouvelle revue des étapes. Sauvegarder avant toute mise à jour ou redémarrage.
- Déploiement GitHub : déposer le contenu du dossier A3_NEXUS (pas le dossier parent ni le ZIP) à la racine du dépôt, y compris core/, config/ et .streamlit/. Le nouveau module causal.py est indispensable. Main file path : app.py.

## Coach technique adaptatif (nouvelle version)

Dans Dossier, importer le classeur, sélectionner les deux tables et la cible, confirmer le périmètre puis lancer l'analyse. Dans IA Coach, le mode local technique est sélectionné par défaut. Il utilise les durées, fréquences, MTTR, libellés Pareto, alertes de cohérence et les réponses déjà enregistrées ; les règles choisissent notamment les mesures de serrage, vibration, réglage, maintien, pneumatique ou détection selon les mots du dossier et du dialogue. Il s'agit de règles adaptatives, non d'un modèle génératif local. Le questionnaire Lean d'origine reste disponible pour la comparaison pédagogique.

Le mode génératif facultatif reformule automatiquement chaque prochaine question via OpenAI, en utilisant le contexte calculé et le dialogue. Clé API personnelle et consentement nécessaires ; aucun secret n'est intégré au code. Les coûts API ne sont pas inclus dans Streamlit. Ne transmettre aucune donnée confidentielle sans autorisation. En cas d'erreur, retour automatique aux règles techniques. Les questions structurées des 5M et des 5 Pourquoi sont conservées pour les exports. Le coach ne confirme aucune cause par simple corrélation ou mot-clé et ne prétend pas avoir observé la machine.

Pour migrer, télécharger d'abord la sauvegarde JSON du dialogue depuis l'ancienne version. Restaurer après import du même classeur et lancement de l'analyse. Les réponses restent disponibles ; les nouvelles questions techniques peuvent compléter les anciennes. Les sept étapes doivent être revues. L'édition des réponses et les diagrammes B/C de la version corrigée restent disponibles. Pour GitHub, importer les fichiers et sous-dossiers de la racine, pas le ZIP ni le classeur confidentiel. Pour VS Code, ouvrir le dossier contenant app.py et requirements.txt puis lancer `python -m pip install -r requirements.txt` et `python -m streamlit run app.py`.

## Extension ML historique (3 A3)
Dans VS Code, ouvrir le dossier A3_NEXUS, puis lancer `python -m pip install -r requirements.txt` et `python -m streamlit run app.py`. Le nouveau mode par défaut « IA classique ML · tous indicateurs » accepte MTTR, taux de rebut et autres indicateurs. Le laboratoire A/B/C initial reste disponible via le sélecteur (spécifique MTTR). L'extension lit les trois classeurs inclus dans `data/historique`, extrait les couples cause/action des onglets `Contermeasures New` et `STEP5` / `STEP 5`, apprend des représentations TF-IDF de mots et caractères et recherche les voisins par similarité cosinus. Pas de transfert automatique des résultats, des coûts, des dates ou des responsables historiques. Le fichier courant identique est exclu via SHA-256 ; exclure manuellement les variantes du même projet. La similarité n'est pas une probabilité de succès. Avec trois projets, aucune performance prédictive validée ne peut être annoncée. Les images et formes Excel ne sont pas extraites. La saisie des faits initiaux est volontairement explicite pour éviter de lire les conclusions du dossier à évaluer. Les taux de rebut se saisissent en pourcentage (0,42 signifie 0,42 %). Les trois classeurs peuvent contenir des données industrielles confidentielles : ne pas publier le projet sans autorisation.
