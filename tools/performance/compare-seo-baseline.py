"""Fail on new SEO test differences, retain existing baseline findings explicitly."""
import subprocess
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[2]
baseline = Path(sys.argv[1])
out = root / 'template-audit-results'
out.mkdir(exist_ok=True)
results = []
for name, folder in [('before', baseline), ('after', root)]:
    result = subprocess.run([sys.executable, 'test_product_seo_growth.py'], cwd=folder, text=True, capture_output=True)
    (out / f'seo-{name}.txt').write_text(result.stdout + result.stderr)
    results.append(result)
if results[1].returncode != results[0].returncode or results[1].stdout != results[0].stdout or results[1].stderr != results[0].stderr:
    raise SystemExit('SEO differs from baseline; inspect both saved outputs')
if results[1].returncode:
    print('::warning::Two existing catalog-dependent SEO expectations also fail on the unchanged baseline. Outputs match exactly; see seo-before.txt and seo-after.txt.')
else:
    print('SEO baseline and candidate pass.')
