# Deploy the Streamlit assignment with a public link

The link `http://localhost:8503/` only works on your computer. To allow the professor or other people to open the application, you need to deploy it online.

## Recommended option: Streamlit Community Cloud

1. Create a GitHub account if you don't have one.
2. Create a new GitHub repository, for example `visualisation-finance`.
3. Add these files to the repository:
   - `visualisation_streamlit.py`
   - `requirements.txt`
   - `explication_projet_resultats.md`
4. Go to https://share.streamlit.io/
5. Log in with GitHub.
6. Click on `Create app`.
7. Choose:
   - Repository: your GitHub repository
   - Branch: `main`
   - Main file path: `visualisation_streamlit.py`
8. In `Advanced settings`, choose a stable Python version, for example Python 3.12.
9. Click on `Deploy`.

Streamlit will give you a public link like:

```text
https://your-name-your-project.streamlit.app/
```

This is the link you need to submit for the assignment.

## Important

- Do not submit `localhost`, as others cannot open it.
- Keep the GitHub repository public if your professor needs to see the code.
- If you modify the code on GitHub, Streamlit Cloud redeploys the application automatically.
