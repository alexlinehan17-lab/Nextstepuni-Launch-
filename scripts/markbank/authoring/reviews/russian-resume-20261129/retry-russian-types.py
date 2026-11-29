from pathlib import Path
import json, shutil, subprocess
root=Path.cwd()
assert root.name == "Nextstepuni-Russian-Release-20261119"
out=root/"tmp/russian-release/batch-5-20261129"
results=[]
for name, command in [
 ("typecheck-retry", ["npm", "run", "typecheck"]),
 ("typecheck-test-retry", ["npm", "run", "typecheck:test"]),
 ("build-retry", ["npm", "run", "build"]),
 ("integration-lint", ["node", "node_modules/eslint/bin/eslint.js", "test/russianVisibleGuidance.test.tsx", "test/russian2018ConfidenceIntegration.test.tsx", "--max-warnings", "0"])
]:
 assert shutil.disk_usage(root).free >= 8*1024**3, "Free disk below 8 GiB"
 with (out/f"{name}.log").open("w") as f:
  rc=subprocess.run(command, stdout=f, stderr=subprocess.STDOUT).returncode
 if name == "build-retry": shutil.rmtree(root/"dist", ignore_errors=True)
 results.append({"check":name,"exitCode":rc})
 print(name,rc,flush=True)
 if rc: print((out/f"{name}.log").read_text()[-3500:],flush=True)
(out/"retry-results.json").write_text(json.dumps(results,indent=2)+"\n")
raise SystemExit(any(x["exitCode"] for x in results))
