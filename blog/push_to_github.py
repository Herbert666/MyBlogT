"""推送代码到GitHub"""
import subprocess, os

ROOT = "E:\\WorkSpace\\OpenCodeFiles"
GIT = "git"

def git(*args, timeout=60):
    env = {**dict(subprocess.os.environ), "GIT_TERMINAL_PROMPT": "0", "HOME": "C:\\Users\\lenovo", "GIT_PAGER": "cat", "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([GIT] + list(args), capture_output=True, text=True, timeout=timeout, env=env, cwd=ROOT, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0:
        print(f"  FAIL: {out.strip()[:200]}")
        return None
    print(f"  OK: {out.strip()[:200]}")
    return out

# 1. 设置git用户
print("=== 设置git用户 ===")
git("config", "user.name", "Herbert666")
git("config", "user.email", "1356098045@qq.com")

# 2. 创建.gitignore（先删除旧的）
gitignore_path = os.path.join(ROOT, ".gitignore")
with open(gitignore_path, "w", encoding="utf-8") as f:
    f.write("""__pycache__/
*.pyc
*.pyo
*.db
*.db-journal
*.db-wal
*.db-shm
.env
venv/
.venv/
*.egg-info/
dist/
build/
.DS_Store
Thumbs.db
status_report.txt
status_report2.txt
*.docx
分析数据*.*
""")
print("  .gitignore created")

# 3. 初始化仓库（如果没有）
import subprocess as sp
r = sp.run([GIT, "rev-parse", "--git-dir"], capture_output=True, text=True, cwd=ROOT, timeout=10)
if r.returncode != 0:
    print("  初始化git仓库...")
    git("init")

# 4. 添加所有文件
print("\n=== git add blog/ ===")
git("add", "blog/", timeout=120)

print("\n=== git add root files ===")
for f in os.listdir(ROOT):
    if f == "blog" or f.startswith("."):
        continue
    fp = os.path.join(ROOT, f)
    if os.path.isfile(fp):
        git("add", f, timeout=10)

# 5. 添加强制图片
print("\n=== git add cover images ===")
covers = os.path.join(ROOT, "blog", "static", "images", "covers")
if os.path.isdir(covers):
    for f in os.listdir(covers):
        if f.endswith(".jpg") or f.endswith(".svg"):
            git("add", "-f", os.path.join("blog", "static", "images", "covers", f), timeout=10)

# 6. 提交
print("\n=== git commit ===")
git("commit", "-m", "Initial commit: personal blog with FastAPI + SQLite, 198 articles, i18n, newsletter, RSS, image lightbox, related posts")

# 7. 添加远程仓库
print("\n=== git remote ===")
git("remote", "remove", "origin")
git("remote", "add", "origin", "https://github.com/Herbert666/MyBlogT.git")

# 8. 推送
print("\n=== git push ===")
git("branch", "-M", "main")
result = git("push", "-u", "origin", "main", timeout=120)
if result is None:
    print("\n推送需要认证。请运行以下命令手动推送：")
    print("  cd E:\\WorkSpace\\OpenCodeFiles")
    print("  git remote set-url origin https://<token>@github.com/Herbert666/MyBlogT.git")
    print("  git push -u origin main")
else:
    print("\n✅ 推送成功！")