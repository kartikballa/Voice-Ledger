#!/usr/bin/env bash
# VoiceLedger - push_and_setup.sh
# Automates GitLab sync: registers remote, pushes main, and creates issues via REST API.

set -euo pipefail

# Check arguments
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <GitLab_Repo_URL> <GitLab_Private_Access_Token>"
    echo "Example: $0 https://code.swecha.org/kartik.balla/voiceledger glpat-xxxxxxxxxxxx"
    exit 1
fi

REPO_URL="$1"
PAT="$2"

# 1. Clean the repo URL and embed the credentials for authentication
# Supports formats: https://code.swecha.org/username/repo or similar
if [[ "$REPO_URL" =~ ^https://([^/]+)(.*)$ ]]; then
    DOMAIN="${BASH_REMATCH[1]}"
    PATH_PART="${BASH_REMATCH[2]}"
    AUTH_REPO_URL="https://oauth2:${PAT}@${DOMAIN}${PATH_PART}"
else
    echo "Error: Repo URL must start with https://"
    exit 1
fi

echo "Adding git remote origin..."
if git remote | grep -q "^origin$"; then
    git remote set-url origin "$AUTH_REPO_URL"
else
    git remote add origin "$AUTH_REPO_URL"
fi

echo "Pushing code to main branch..."
# Check current local branch name
CURRENT_BRANCH=$(git branch --show-current)
git push -u origin "${CURRENT_BRANCH}:main"

# 2. Extract project path for GitLab API
# Example: https://code.swecha.org/kartik.balla/voiceledger -> kartik.balla/voiceledger
# URL encode the project path (replace / with %2F)
PROJECT_PATH=$(echo "$PATH_PART" | sed 's/^\///' | sed 's/\.git$//')
ENCODED_PROJECT_PATH=$(echo "$PROJECT_PATH" | sed 's/\//%2F/g')

API_URL="https://code.swecha.org/api/v4/projects/${ENCODED_PROJECT_PATH}/issues"

echo "Creating issues on GitLab API at ${API_URL}..."

# Parse ISSUES.md to extract titles, labels, estimates, and descriptions
# Since python is guaranteed in this tech stack, we can write a quick inline parser to format API payloads perfectly.
python3 -c "
import re
import urllib.request
import urllib.parse
import json

api_url = '$API_URL'
pat = '$PAT'

with open('ISSUES.md', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all blocks separated by '---'
blocks = content.split('---')

issues = []
for block in blocks:
    if not block.strip():
        continue
    
    lines = block.strip().split('\n')
    title = ''
    label = ''
    estimate = ''
    due = '2026-06-28' # Default hackathon deadline
    desc_lines = []
    
    in_desc = False
    for line in lines:
        if line.startswith('Title:'):
            title = line.replace('Title:', '').strip()
        elif line.startswith('Label:'):
            label = line.replace('Label:', '').strip()
        elif line.startswith('Estimate:'):
            estimate = line.replace('Estimate:', '').strip()
        elif line.startswith('Due:'):
            due_raw = line.replace('Due:', '').strip()
            # simple transform to ISO format if text matches
            if 'June 28, 2026' in due_raw:
                due = '2026-06-28'
        elif line.startswith('Description:'):
            in_desc = True
            desc_lines.append(line.replace('Description:', '').strip())
        elif in_desc:
            desc_lines.append(line)
            
    if title:
        issues.append({
            'title': title,
            'labels': label,
            'description': '\n'.join(desc_lines).strip(),
            'due_date': due,
            'estimate': estimate
        })

print(f'Parsed {len(issues)} issues from ISSUES.md. Submitting to GitLab...')

for idx, issue in enumerate(issues, 1):
    # Formulate API request data
    data = {
        'title': issue['title'],
        'description': issue['description'],
        'labels': issue['labels'],
        'due_date': issue['due_date']
    }
    
    req_data = urllib.parse.urlencode(data).encode('utf-8')
    req = urllib.request.Request(api_url, data=req_data, method='POST')
    req.add_header('PRIVATE-TOKEN', pat)
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    
    try:
        with urllib.request.urlopen(req) as response:
            res_body = response.read().decode('utf-8')
            res_json = json.loads(res_body)
            print(f'[{idx}/{len(issues)}] Created Issue #{res_json.get(\"iid\")}: {issue[\"title\"]}')
            
            # If estimate is specified, set the estimate using a notes system or Quick Action comment
            # Note: GitLab Community Edition REST API uses: POST /projects/:id/issues/:issue_iid/time_estimate
            if issue['estimate']:
                iid = res_json.get('iid')
                est_url = f'{api_url}/{iid}/time_estimate'
                est_data = urllib.parse.urlencode({'duration': issue['estimate']}).encode('utf-8')
                est_req = urllib.request.Request(est_url, data=est_data, method='POST')
                est_req.add_header('PRIVATE-TOKEN', pat)
                est_req.add_header('Content-Type', 'application/x-www-form-urlencoded')
                with urllib.request.urlopen(est_req) as est_res:
                    print(f'    Applied time estimate: {issue[\"estimate\"]}')
                    
    except Exception as e:
        print(f'Error creating issue \"{issue[\"title\"]}\": {e}')
"

echo "Sync and issue creation complete!"
