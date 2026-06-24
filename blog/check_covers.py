import os
covers = os.listdir("E:\\WorkSpace\\OpenCodeFiles\\blog\\static\\images\\covers")
print(f"封面文件数: {len(covers)}")
for f in sorted(covers)[:5]:
    print(f"  {f}")
print(f"  ...")
for f in sorted(covers)[-3:]:
    print(f"  {f}")