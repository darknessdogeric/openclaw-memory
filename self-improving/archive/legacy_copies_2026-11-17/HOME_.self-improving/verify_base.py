import yaml
with open(r'C:\Users\ericz\.self-improving\rules.base', encoding='utf-8') as f:
    data = yaml.safe_load(f)
print('rules.base valid YAML:')
print('  filters:', len(data.get('filters', {})))
print('  formulas:', len(data.get('formulas', {})))
print('  views:', len(data.get('views', [])))
for v in data.get('views', []):
    name = v.get('name', 'unnamed')
    vtype = v.get('type', 'unknown')
    print('    - ' + name + ' (' + vtype + ')')
