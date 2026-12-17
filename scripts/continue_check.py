"""Optional schema check against an installed Continue extension."""
from pathlib import Path
import json
import yaml
import jsonschema

schema=next((Path.home()/".vscode/extensions").glob("continue.continue-*/config-yaml-schema.json"))
config=yaml.safe_load(Path("examples/continue.yaml").read_text())
jsonschema.Draft7Validator(json.loads(schema.read_text(encoding="utf8"))).validate(config)
print(schema.parent.name,"schema passed")
