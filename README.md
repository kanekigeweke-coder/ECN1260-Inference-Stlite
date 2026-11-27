# ECN1260 V6
Python 3.10+. Dans ce dossier : `py -m pip install -r requirements.txt`, puis `py -m streamlit run app.py`. Sur Streamlit Cloud, choisir app.py. Les trois modules ont des paramètres indépendants. Le thème clair est le défaut, les métriques utilisent le style natif. Les expériences d'IC maintiennent les autres paramètres fixes. Les solutions sont repliables.

V3 : solutions selon le TP8, hypothèses en système, quantiles explicites, calculs détaillés et conclusions adaptées à chaque alternative. La page p-value utilise sa propre règle de décision. Le non-rejet ne démontre pas l'égalité ni l'inégalité inverse.

V5 : calcul détaillé des p-values (normale, Student, khi-deux), notation asymptotique avec n vers infini. Calculs sans arrondi intermédiaire ; décision avec p-value <= alpha.

V6 : variance avec moyenne connue ou inconnue, choix graphique et méthode de résolution indépendants, p-value bilatérale par complément.

## V7
- Statistique du khi-deux notée Q, observation Q_obs.
- Résumé des données en haut des cinq pages d’inférence ; distinction entre dispersion empirique et connue.
- Observations individuelles également disponibles pour la variance.
- IC de variance : substitutions alignées, carrés, produits et bornes.
- Compilation et neuf tests existants réussis ; rendu Streamlit non vérifié.

## V8
- Page puissance : modèle normal à sigma connu, trois alternatives, seuil alpha fixe ou bornes de rejet fixes, courbes et solutions, exemple éolienne par défaut.
- Explorations supplémentaires : comparaison normale/Student et simulation de 100 ou 200 IC sous normalité.
- Détail des statistiques empiriques pour observations individuelles.
- Export LaTeX et mode exercice reportés. Rendu navigateur non vérifié.

V9 : deux cas bilatéraux simultanés, valeurs alternatives indépendantes et échelle commune.

## V10
Navigation par paramètre : moyenne, variance et écart-type, proportion. Le module proportion utilise le test score normal asymptotique et l’IC de Wald, avec avertissement si les effectifs sont inférieurs à 10. Exemple TP8 par défaut : n=545, x=117, p0=0,25, alpha=10 %. Régression reportée. Les tests et IC de moyenne, Student et explorations sont conservés.

## V15
Rédaction commune des décisions et conclusions pour moyenne, proportion et variance, via decision.py.

## V16
Comparaisons numériques strictes lorsque les valeurs diffèrent, égalité explicite aux frontières ; suppression des zéros décimaux superflus dans les solutions. Les inégalités des hypothèses et des marges d’erreur restent inchangées.

## V17
CSS : espace vertical supplémentaire autour des équations KaTeX, conteneurs sans hauteur maximale. Format LaTeX partagé, quatre décimales par défaut, six pour certaines erreurs-types, notation scientifique si nécessaire. Rendu navigateur à vérifier localement.

### V18
Degrés de liberté explicites pour Student et khi-deux, dans les tests et intervalles de confiance. Moyenne connue : n degrés de liberté.

### V19
Exploration Student interactive : curseur 1–1000, saisie directe 1–1000000, axes fixes, comparaison multiple conservée.

## V20
- Correction des commandes d’appartenance LaTeX et des délimiteurs des IC unilatéraux.
- Pourcentages en français, comparaison multiple Student ouverte par défaut.

### V21
Formulation commune des conclusions : « statistiquement (ou significativement) », y compris pour les tests par intervalle de confiance.

## V22
Test par IC : niveau de confiance numérique et bornes finales uniquement, conclusion harmonisée.
