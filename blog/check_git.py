"""使用subprocess运行git命令"""
import subprocess, sys

def run_git(*args):
    env = {**dict(subprocess.os.environ), "GIT_TERMINAL_PROMPT": "0", "HOME": "C:\\Users\\lenovo", "GIT_PAGER": "cat"}
    r = subprocess.run(["git"] + list(args), capture_output=True, text=True, timeout=15, env=env, cwd="E:\\WorkSpace\\OpenCodeFiles")
    return r.stdout + r.stderr

print("=== git remote ===")
print(run_git("remote", "-v"))

print("\n=== git status ===")
print(run_git("status", "--porcelain")[:500])

print("\n=== git log ===")
print(run_git("log", "--oneline", "-5"))

print("\n=== git branch ===")
print(run_git("branch"))

print("\n=== git config user.name ===")
print(run_git("config", "--global", "user.name"))

print("\n=== git config user.email ===")
print(run_git("config", "--global", "user.email"))