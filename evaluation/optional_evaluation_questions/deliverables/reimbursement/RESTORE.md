# How to unpack the published application (OFFLINE MOCK demo)

The delivery is published as **base64 text** (`reimbursement_app_zip_b64.txt`)
because the artifact store only accepts Markdown/text documents. The text file
decodes to `reimbursement_app.zip` (app + tests + README).

## Restore the runnable zip

```
python3 -c "import base64;open('reimbursement_app.zip','wb').write(base64.b64decode(open('reimbursement_app_zip_b64.txt','rb').read()))"
python3 -c "import zipfile;zipfile.ZipFile('reimbursement_app.zip').extractall('.')"
```

On Windows PowerShell:

```
python -c "import base64;open('reimbursement_app.zip','wb').write(base64.b64decode(open('reimbursement_app_zip_b64.txt','rb').read()))"
python -c "import zipfile;zipfile.ZipFile('reimbursement_app.zip').extractall('.')"
```

## Verify and run (offline, Python 3 stdlib only)

```
python3 -m unittest discover -s tests -v     # expect: Ran 20 tests ... OK
python3 app.py                               # interactive CLI, seeds MOCK data
```

Demo accounts (all MOCK): `m1`, `m2`, `m3` (members) and `treasurer`.
Default database: `./reimbursement.db` (SQLite, created on first run).

Every seeded member and seeded claim is labelled `MOCK`; the data is fake
and for demonstration only. No network access or third-party packages are used.
