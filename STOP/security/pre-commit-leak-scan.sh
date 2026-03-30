#!/usr/bin/env bash
# ── NextAura Pre-Commit Vault Leak Scanner ────────────────────────────────────
# Blocks any commit that contains patterns matching API keys, tokens, or secrets.
# Install: cp pre-commit-leak-scan.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

echo "🔒 NextAura Vault Leak Scanner — scanning staged files..."

LEAKED=0

# ── Whitelisted paths (security test infrastructure — contain FAKE keys only) ─
WHITELIST=(
    "security/test_leak_scanner.sh"
    "security/pre-commit-leak-scan.sh"
    "cloud/test_cloud.py"
    ".env.template"
    ".env.example"
    "env_loader.py"
)

is_whitelisted() {
    local file="$1"
    for wl in "${WHITELIST[@]}"; do
        if [[ "$file" == *"$wl" ]]; then
            return 0
        fi
    done
    return 1
}

# Patterns that should NEVER appear in committed code
PATTERNS=(
    'sk_live_[a-zA-Z0-9]{20,}'
    'sk_test_[a-zA-Z0-9]{20,}'
    'pk_live_[a-zA-Z0-9]{20,}'
    'pk_test_[a-zA-Z0-9]{20,}'
    'rk_test_[a-zA-Z0-9]{20,}'
    'whsec_[a-zA-Z0-9]{20,}'
    'LTAI[a-zA-Z0-9]{16,}'
    'cfat_[a-zA-Z0-9]{20,}'
    'sbp_[a-zA-Z0-9]{20,}'
    'sb_secret_[a-zA-Z0-9]{10,}'
    'sb_publishable_[a-zA-Z0-9]{10,}'
    'vcp_[a-zA-Z0-9]{20,}'
    'eyJhbGciOi[a-zA-Z0-9_\.\-]{50,}'
    'AIzaSy[a-zA-Z0-9_\-]{30,}'
    'BEGIN PRIVATE KEY'
    'BEGIN RSA PRIVATE KEY'
    'BEGIN OPENSSH PRIVATE KEY'
    'AKIA[0-9A-Z]{16}'
    'ghp_[a-zA-Z0-9]{36}'
    'gho_[a-zA-Z0-9]{36}'
    'github_pat_[a-zA-Z0-9]{22}_[a-zA-Z0-9]{59}'
)

# Files that should NEVER be committed (exact basename match)
BANNED_BASENAMES=(
    '.env'
    '.env.local'
    '.env.production'
    '.env.staging'
    'NXTAUra'
    'id_rsa'
    'id_ed25519'
)

# Check staged file names against banned basenames
STAGED_ALL=$(git diff --cached --name-only)
for file in $STAGED_ALL; do
    basename=$(basename "$file")
    for banned in "${BANNED_BASENAMES[@]}"; do
        if [[ "$basename" == "$banned" ]]; then
            if ! is_whitelisted "$file"; then
                echo -e "${RED}BLOCKED${NC} — Banned file staged: $file"
                LEAKED=1
            fi
        fi
    done
    # Block .pem and .key files
    if [[ "$basename" == *.pem || "$basename" == *.key ]]; then
        echo -e "${RED}BLOCKED${NC} — Private key file staged: $file"
        LEAKED=1
    fi
done

# Check staged file contents for secret patterns
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)
if [ -n "$STAGED_FILES" ]; then
    for pattern in "${PATTERNS[@]}"; do
        MATCHES=$(echo "$STAGED_FILES" | xargs grep -lE "$pattern" 2>/dev/null || true)
        if [ -n "$MATCHES" ]; then
            for f in $MATCHES; do
                if ! is_whitelisted "$f"; then
                    LINE=$(grep -nE "$pattern" "$f" | head -1 | cut -d: -f1)
                    echo -e "${RED}BLOCKED${NC} — Secret pattern '${pattern:0:20}...' in: $f:$LINE"
                    LEAKED=1
                fi
            done
        fi
    done
fi

if [ "$LEAKED" -eq 1 ]; then
    echo ""
    echo -e "${RED}═══════════════════════════════════════════════════════════${NC}"
    echo -e "${RED}  COMMIT BLOCKED — Potential credential leak detected.${NC}"
    echo -e "${RED}  Remove secrets from staged files before committing.${NC}"
    echo -e "${RED}  Use .env files (gitignored) for all credentials.${NC}"
    echo -e "${RED}═══════════════════════════════════════════════════════════${NC}"
    exit 1
else
    echo -e "${GREEN}✓ No credential leaks detected — commit is safe.${NC}"
    exit 0
fi
