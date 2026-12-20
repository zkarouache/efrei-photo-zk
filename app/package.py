"""Create a deployment ZIP from this extracted source folder."""
from pathlib import Path
import argparse, tempfile, shutil, subprocess, sys
from zipfile import ZipFile, ZIP_DEFLATED
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('cloud', choices=['aws','azure'])
a=p.parse_args()
root=Path(__file__).resolve().parent
out=root/'dist'; out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    build=Path(tmp)
    for f in root.iterdir():
        if f.is_file() and f.name!='package.py' and (f.suffix in {'.py','.html','.txt','.json'} or f.name.startswith('Dockerfile') or f.name=='.dockerignore'):
            shutil.copy2(f, build/f.name)
    if a.cloud=='aws':
        subprocess.run([sys.executable,'-m','pip','install','-r',str(root/'requirements-aws.txt'),'--platform','manylinux_2_28_x86_64','--platform','manylinux2014_x86_64','--implementation','cp','--python-version','3.12','--abi','cp312','--only-binary=:all:','--target',str(build),'--upgrade'],check=True)
        for name in ['function_app.py','host.json']: (build/name).unlink(missing_ok=True)
    dest=out/(a.cloud+'-v1-'+('deploy.zip' if a.cloud=='aws' else 'source.zip'))
    with ZipFile(dest,'w',ZIP_DEFLATED) as z:
        for f in sorted(build.rglob('*')):
            if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.pyc': z.write(f,f.relative_to(build))
    with ZipFile(dest) as z: assert z.testzip() is None
    print(dest)
