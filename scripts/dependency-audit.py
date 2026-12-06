#!/usr/bin/env python3
"""Check the frozen Astro dependencies against the site's reviewed advisories."""

import datetime
import json
from pathlib import Path
import subprocess
import tomllib


def accepted_advisories(app):
    policy = app / 'security-remediations.toml'
    if policy.is_symlink() or not policy.is_file() or policy.stat().st_size > 65536:
        raise ValueError('Advisory policy must be a bounded regular TOML file')
    with policy.open('rb') as stream:
        document = tomllib.load(stream)

    accepted = {}
    for entry in document['remediations']:
        if entry['kind'] != 'accepted' or not entry['owner'] or len(entry['rationale'].strip()) < 40:
            raise ValueError('Each advisory acceptance must have an owner and rationale')
        deadline = datetime.date.fromisoformat(entry['review_date'])
        if deadline < datetime.date.today():
            raise ValueError(f'Advisory acceptance for {entry["package"]} expired on {deadline}')
        for advisory in entry['advisories']:
            key = (entry['package'], advisory)
            if key in accepted:
                raise ValueError(f'Duplicate advisory acceptance for {key}')
            accepted[key] = (entry['version'], deadline)
    return accepted


def main():
    app = Path(__file__).resolve().parents[1] / 'app'
    accepted = accepted_advisories(app)
    result = subprocess.run(['bun', 'audit', '--json'], cwd=app,
                            text=True, capture_output=True, timeout=180)
    if result.returncode not in (0, 1):
        raise SystemExit('Online dependency audit could not complete')
    report = json.loads(result.stdout)
    if not isinstance(report, dict) or (result.returncode and not report):
        raise SystemExit('Online dependency audit returned an invalid report')

    unresolved = []
    for package, findings in report.items():
        for finding in findings:
            advisory = finding['url'].rsplit('/', 1)[-1]
            review = accepted.get((package, advisory))
            manifest = app / 'node_modules' / package / 'package.json'
            if review and manifest.is_file():
                version, deadline = review
                with manifest.open() as stream:
                    pinned = json.load(stream)['version'] == version
                if pinned:
                    print(f'Accepted for {package} {version} through {deadline}: {advisory}')
                    continue
            unresolved.append(f'{package}: {finding["severity"]}: {finding["url"]}')
    if unresolved:
        raise SystemExit('Unresolved dependency findings:\n' + '\n'.join(unresolved))
    print('Dependency audit passed.')


if __name__ == '__main__':
    main()
