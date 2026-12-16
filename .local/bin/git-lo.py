#!/usr/bin/env python3

import os
import re
import subprocess
import sys

# ----

DEFAULT_JIRA_BASE_URL = 'https://myateme.atlassian.net/browse'
MR_PATTERN = re.compile(r'origin/merge-requests/([0-9]+)')
MERGE_JIRA_PATTERN = re.compile(
    r"^Merge branch '([a-zA-Z]+-[0-9]+)[^']*' into 'master'$"
)
SEPARATOR = '\x1f'
CYAN_START = '\033[36m'
COLOR_RESET = '\033[0m'


# ----


def run_git_config(key: str) -> str:
    result = subprocess.run(
        ['git', 'config', '--get', key],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return ''
    return result.stdout.strip()


def normalize_remote_url(raw_url: str) -> str:
    if not raw_url:
        return ''
    url = re.sub(r'^[a-zA-Z0-9._-]+@([^:]+):', r'https://\1/', raw_url)
    url = re.sub(r'\.git$', '', url)
    url = re.sub(r'^(https?://)[^/@]+@', r'\1', url)
    return url


def transform_line(line: str, remote_url: str, jira_base_url: str) -> str:
    if SEPARATOR not in line:
        return line

    prefix, subject = line.split(SEPARATOR, 1)
    if remote_url:
        prefix = MR_PATTERN.sub(rf'{remote_url}/-/merge_requests/\1', prefix)

    # %x1f %s ajoute un espace avant le sujet dans le format git log
    clean_subject = subject.removeprefix(' ')
    match = MERGE_JIRA_PATTERN.match(clean_subject)
    if match:
        ticket_key = match.group(1).upper()
        ticket_url = f'{jira_base_url}/{ticket_key}'
        return f'{prefix} {CYAN_START}{ticket_url}{COLOR_RESET}'

    return f'{prefix}{subject}'


def main() -> int:
    git_prefix = os.environ.get('GIT_PREFIX', '')
    if git_prefix:
        os.chdir(git_prefix)

    jira_base_url = (
        run_git_config('lo.jiraUrl') or DEFAULT_JIRA_BASE_URL
    ).rstrip('/')
    remote_url = normalize_remote_url(run_git_config('remote.origin.url'))

    git_cmd = [
        'git',
        'log',
        '--graph',
        '--decorate',
        '--color=always',
        '--format=%C(yellow)%h%C(reset)%C(auto)%d%C(reset)%x1f %s',
        *sys.argv[1:],
    ]

    git_proc = subprocess.Popen(
        git_cmd, stdout=subprocess.PIPE, text=True, errors='replace'
    )
    assert git_proc.stdout is not None

    less_proc = subprocess.Popen(
        ['less', '-R'], stdin=subprocess.PIPE, text=True, errors='replace'
    )
    assert less_proc.stdin is not None

    pager_closed = False
    try:
        for line in git_proc.stdout:
            transformed = transform_line(
                line.rstrip('\r\n'), remote_url, jira_base_url
            )
            less_proc.stdin.write(f'{transformed}\n')
    except BrokenPipeError:
        pager_closed = True
    finally:
        if pager_closed:
            git_proc.terminate()
        git_proc.stdout.close()
        try:
            less_proc.stdin.close()
        except BrokenPipeError:
            pass
        git_proc.wait()
        less_proc.wait()

    if pager_closed:
        return 0
    return git_proc.returncode or 0


if __name__ == '__main__':
    sys.exit(main())
