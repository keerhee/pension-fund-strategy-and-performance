# 저장소 최상위 폴더에서 실행: python check_setup.py
import sys, importlib
from pathlib import Path

print("Python", sys.version.split()[0])
for pkg in ["numpy", "pandas", "pyarrow", "matplotlib", "statsmodels"]:
    try:
        m = importlib.import_module(pkg); print(f"  [OK] {pkg} {m.__version__}")
    except ImportError:
        print(f"  [없음] {pkg}  →  pip install {pkg}")

root = Path.cwd()
for sub in ["qdl", "data/chars", "data/factors"]:
    print(f"  [{'OK' if (root / sub).exists() else '없음'}] {sub}/")

for f in sorted((root / "data").rglob("*")):
    if f.is_file():
        print(f"    {f.relative_to(root)}  {f.stat().st_size / 1e6:,.1f} MB")

from qdl.facade import QDL
q = QDL()
df = q.load_char_dataset(country="kor", vintage="2020-", columns=["me", "be_me"], strict=False)
print("특성 자료:", df.shape, df["eom"].min(), "~", df["eom"].max())
fac = q.load_factors(country="kor", dataset="factor", weighting="vw",
                     factors=["market_equity", "be_me"], strict=False)
print("팩터 자료:", fac.shape, fac.index.min(), "~", fac.index.max())
print("설정 완료")
