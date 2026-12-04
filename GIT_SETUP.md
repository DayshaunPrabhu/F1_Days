# Git workflow for FormulaDays

The project ZIP includes a local Git repository with a `main` baseline branch and an `exp6-9-auth-profile-pagination-deploy` feature branch containing the completed work. `.gitignore` excludes virtual environments, secrets, uploaded profile photos, collected static files, and the local SQLite database from Git history.

Check the branches and commits in PowerShell from the folder containing `manage.py`:

```powershell
git branch --list
git log --oneline --all
```

## Push to GitHub

Create a new **empty** repository on GitHub (do not add a README or license), then copy its HTTPS address from the repository's **Code** menu. The address looks like `https://github.com/account-name/repository-name.git`.

If you send me that address, I can connect it as `origin` and push both prepared branches. The example above is only a pattern; don't paste it into PowerShell as-is. GitHub may ask you to sign in through Git Credential Manager. Never share your password or access token here.

The feature branch is the one to select for review/submission when the assignment requires work on a subbranch. Merge it into `main` only when you want the main branch to contain the upgrades.
