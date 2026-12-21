import json
from pathlib import Path


def main():
    manifest = Path(__file__).resolve().parents[2] / 'modules' / 'manifest.json'
    config = json.loads(manifest.read_text(encoding='utf-8'))
    print('AI00 foundation: no live automation enabled')
    for module in config['modules']:
        print(f"{module['id']}: {module['status']}")


if __name__ == '__main__':
    main()
