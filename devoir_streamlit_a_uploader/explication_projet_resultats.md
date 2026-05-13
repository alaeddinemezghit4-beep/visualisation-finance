# Explication du projet et des resultats

## 1. Objectif du projet

Ce projet a pour objectif de transformer des donnees financieres brutes en visualisations claires pour aider a analyser un actif boursier.

L'application recupere les donnees de marche d'un ticker, par exemple AAPL, MSFT ou TSLA, puis calcule plusieurs indicateurs financiers. Les resultats sont ensuite presentes sous forme de graphiques interactifs dans Streamlit.

Le but n'est pas de donner un conseil financier certain, mais de construire une aide a la lecture du marche.

## 2. Donnees utilisees

Les donnees viennent de Yahoo Finance avec la librairie `yfinance`.

Les principales donnees utilisees sont :

- prix d'ouverture ;
- prix le plus haut ;
- prix le plus bas ;
- prix de cloture ;
- volume echange ;
- historique des rendements.

Ces donnees permettent de construire des visualisations financieres plus riches qu'un simple tableau.

## 3. Utilite des visualisations

Les visualisations sont importantes parce qu'elles permettent de comprendre rapidement le comportement d'un actif.

Un tableau de chiffres peut etre difficile a lire, alors qu'un graphique montre directement :

- la tendance generale du prix ;
- les periodes de hausse et de baisse ;
- les changements de volume ;
- les zones de risque ;
- les signaux techniques ;
- la performance globale.

Dans ce projet, Streamlit sert a afficher ces visualisations dans une page interactive et facile a partager.

## 4. Graphiques presentes dans Streamlit

### Graphique 1 : Chandeliers, moyennes mobiles et volume

Ce graphique montre l'evolution du prix avec des chandeliers financiers.

Chaque chandelier represente une journee de marche avec :

- le prix d'ouverture ;
- le prix de cloture ;
- le plus haut ;
- le plus bas.

Les moyennes mobiles 20 jours et 50 jours permettent de lire la tendance.

Si la moyenne mobile 20 jours est au-dessus de la moyenne mobile 50 jours, cela peut indiquer une tendance positive. Si elle passe en dessous, cela peut indiquer une tendance plus faible.

Le volume montre l'intensite des echanges. Une forte variation de prix accompagnee d'un volume important est souvent plus significative.

### Graphique 2 : Jauge du score final

La jauge resume le resultat global du modele.

Le score varie entre -1 et 1 :

- proche de 1 : signal favorable ;
- proche de 0 : signal neutre ;
- proche de -1 : signal negatif.

Ce score permet de produire une decision indicative :

- ACHAT ;
- CONSERVER ;
- VENTE.

### Graphique 3 : Contribution des signaux

Ce graphique montre les elements qui influencent le score final.

Les signaux utilises sont :

- tendance ;
- momentum ;
- technique ;
- sentiment.

Un signal positif pousse le resultat vers l'achat. Un signal negatif pousse le resultat vers la vente ou la prudence.

Ce graphique est important parce qu'il explique pourquoi le score final prend une certaine valeur.

### Graphique 4 : RSI et MACD

Le RSI permet d'identifier les zones de surachat et de survente.

- RSI au-dessus de 70 : l'actif peut etre en surachat ;
- RSI sous 30 : l'actif peut etre en survente ;
- RSI autour de 50 : situation plus neutre.

La MACD sert a lire le momentum du prix.

Quand la MACD passe au-dessus de sa ligne de signal, cela peut indiquer un momentum positif. Quand elle passe en dessous, cela peut indiquer un affaiblissement.

### Graphique 5 : Performance cumulee

Ce graphique montre la performance totale de l'actif sur la periode analysee.

Il permet de voir si l'actif a globalement gagne ou perdu de la valeur.

Une courbe au-dessus de zero indique une performance positive. Une courbe sous zero indique une performance negative.

### Graphique 6 : Distribution des rendements

Ce graphique montre la repartition des rendements journaliers.

Il permet d'observer :

- la frequence des petites variations ;
- la presence de fortes baisses ;
- la presence de fortes hausses ;
- la dispersion du risque.

Plus la distribution est large, plus les rendements sont volatils.

### Graphique 7 : Drawdown et volatilite

Le drawdown mesure la baisse depuis le dernier sommet.

Il permet de voir les periodes ou l'investisseur aurait subi une perte temporaire importante.

La volatilite mobile montre comment le risque evolue dans le temps.

Une volatilite elevee indique que le prix varie fortement. Une volatilite faible indique un marche plus stable.

### Graphique 8 : Heatmap des rendements mensuels

La heatmap montre les rendements mois par mois.

Elle permet d'identifier rapidement :

- les mois positifs ;
- les mois negatifs ;
- les periodes de forte performance ;
- les periodes de faiblesse.

Ce graphique est utile pour presenter les resultats de maniere visuelle et facile a commenter.

### Graphique 9 : Sentiment

Le score de sentiment donne une indication simple issue des actualites recuperees.

Un sentiment positif peut renforcer une lecture favorable. Un sentiment negatif peut inviter a plus de prudence.

Dans ce projet, le sentiment est volontairement simple : il sert surtout a enrichir l'analyse avec un signal externe au prix.

## 5. Interpretation des resultats

Pour interpreter les resultats, il faut regarder plusieurs elements ensemble.

Une decision favorable est plus solide lorsque :

- le prix est en tendance haussiere ;
- la moyenne mobile courte est au-dessus de la moyenne mobile longue ;
- le momentum est positif ;
- le RSI n'est pas excessivement haut ;
- la volatilite reste maitrisee ;
- le drawdown n'est pas trop important.

Une decision prudente ou negative peut apparaitre lorsque :

- la tendance devient baissiere ;
- la MACD se retourne ;
- le RSI montre un exces ;
- la volatilite augmente ;
- le drawdown devient important.

## 6. Conclusion

Ce projet montre comment utiliser Python, Yahoo Finance, des indicateurs financiers et Streamlit pour construire une visualisation claire d'un actif financier.

La force du projet est de ne pas seulement afficher des chiffres, mais de transformer ces chiffres en graphiques lisibles.

Les visualisations permettent donc de presenter les resultats, d'expliquer la decision et de rendre l'analyse plus professionnelle.
