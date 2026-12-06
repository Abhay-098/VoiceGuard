from pathlib import Path

p = Path("manual.json")
p.write_text('{"test": true}')
print(p.read_text())
