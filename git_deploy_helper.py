import pathlib
import subprocess
import sys

repo = pathlib.Path(__file__).resolve().parent

git_path = pathlib.Path(r"C:\Users\Lenovo\AppData\Local\GitHubDesktop\app-3.5.2\resources\app\git\cmd\git.exe")
if not git_path.exists():
    print('ERROR: git executable not found at', git_path)
    sys.exit(1)

print('Using git at', git_path)

def run(args):
    print('> git', ' '.join(args))
    proc = subprocess.run([str(git_path)] + args, cwd=repo, capture_output=True, text=True)
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.stderr:
        print(proc.stderr.strip(), file=sys.stderr)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed with code {proc.returncode}")
    return proc

# Initialize repository if needed
if not (repo / '.git').exists():
    run(['init'])

# Set origin remote
try:
    remotes = run(['remote'])
    if 'origin' not in remotes.stdout.split():
        run(['remote', 'add', 'origin', 'https://github.com/trannhatgiang92-hash/DataBuddy-AI.git'])
    else:
        run(['remote', 'set-url', 'origin', 'https://github.com/trannhatgiang92-hash/DataBuddy-AI.git'])
except RuntimeError as exc:
    print('WARNING:', exc)

# Add files and commit
run(['add', '.'])
status = subprocess.run([str(git_path), 'status', '--porcelain'], cwd=repo, capture_output=True, text=True)
if status.stdout.strip():
    run(['commit', '-m', 'Prepare DataBuddy-AI for GitHub and Railway deployment'])
else:
    print('No changes to commit.')

# Ensure main branch
try:
    run(['branch', '-M', 'main'])
except RuntimeError:
    print('Branch main may already exist or branch rename failed.')

# Attempt push
try:
    run(['push', '-u', 'origin', 'main'])
    print('Push to origin/main succeeded.')
except RuntimeError as exc:
    print('Push failed:', exc)
    print('This may require GitHub authentication or an SSH key configured in the environment.')
    sys.exit(1)
