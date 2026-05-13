# Deployer le devoir Streamlit avec un lien public

Le lien `http://localhost:8503/` marche seulement sur ton ordinateur. Pour que le professeur ou d'autres personnes puissent ouvrir l'application, il faut la deployer en ligne.

## Option recommandee: Streamlit Community Cloud

1. Cree un compte GitHub si tu n'en as pas.
2. Cree un nouveau repository GitHub, par exemple `visualisation-finance`.
3. Ajoute ces fichiers dans le repository:
   - `visualisation_streamlit.py`
   - `requirements.txt`
   - `explication_projet_resultats.md`
4. Va sur https://share.streamlit.io/
5. Connecte-toi avec GitHub.
6. Clique sur `Create app`.
7. Choisis:
   - Repository: ton repository GitHub
   - Branch: `main`
   - Main file path: `visualisation_streamlit.py`
8. Dans `Advanced settings`, choisis une version Python stable, par exemple Python 3.12.
9. Clique sur `Deploy`.

Streamlit va te donner un lien public du type:

```text
https://ton-nom-ton-projet.streamlit.app/
```

C'est ce lien qu'il faut rendre pour le devoir.

## Important

- Ne rends pas `localhost`, car les autres ne peuvent pas l'ouvrir.
- Garde le repository GitHub public si ton professeur doit voir le code.
- Si tu modifies le code sur GitHub, Streamlit Cloud redeploie l'application automatiquement.
