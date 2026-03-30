#!/usr/bin/env bash
# ── Test the vault leak scanner ───────────────────────────────────────────────
# Creates a temp git repo, stages a file with a fake secret, and confirms the
# pre-commit hook blocks it. Then stages a clean file and confirms it passes.
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TMPDIR=$(mktemp -d)
trap "rm -rf $TMPDIR" EXIT

echo "=== Vault Leak Scanner Test ==="
echo "  Temp repo: $TMPDIR"

# Set up temp repo
cd "$TMPDIR"
git init -q
git config user.email "test@nextaura.com"
git config user.name "Test"

# Install hooks
bash "$SCRIPT_DIR/install-hooks.sh" "$TMPDIR"

# ── Test 1: Fake Stripe key should be BLOCKED ────────────────────────────────
echo ""
echo "Test 1: Staging file with fake Stripe key..."
echo 'STRIPE_KEY=sk_test_51TDDFakeKeyThatShouldBeBlocked1234567890abcdef' > leaked.txt
git add leaked.txt
if git commit -m "test leak" 2>&1 | grep -q "BLOCKED"; then
    echo -e "  ${GREEN}PASS${NC} — Commit blocked (Stripe key detected)"
    TEST1="PASS"
else
    echo -e "  ${RED}FAIL${NC} — Commit was NOT blocked"
    TEST1="FAIL"
fi

# ── Test 2: Fake AWS key should be BLOCKED ────────────────────────────────────
echo ""
echo "Test 2: Staging file with fake AWS key..."
git reset HEAD leaked.txt 2>/dev/null || true
rm -f leaked.txt
echo 'AWS_KEY=AKIAIOSFODNN7EXAMPLE' > aws_leaked.txt
git add aws_leaked.txt
if git commit -m "test aws leak" 2>&1 | grep -q "BLOCKED"; then
    echo -e "  ${GREEN}PASS${NC} — Commit blocked (AWS key detected)"
    TEST2="PASS"
else
    echo -e "  ${RED}FAIL${NC} — Commit was NOT blocked"
    TEST2="FAIL"
fi

# ── Test 3: Fake private key should be BLOCKED ────────────────────────────────
echo ""
echo "Test 3: Staging file with private key header..."
git reset HEAD aws_leaked.txt 2>/dev/null || true
rm -f aws_leaked.txt
printf '-----BEGIN PRIVATE KEY-----\nfakekeydata\n-----END PRIVATE KEY-----\n' > secret.pem
git add secret.pem
if git commit -m "test pem leak" 2>&1 | grep -q "BLOCKED"; then
    echo -e "  ${GREEN}PASS${NC} — Commit blocked (private key detected)"
    TEST3="PASS"
else
    echo -e "  ${RED}FAIL${NC} — Commit was NOT blocked"
    TEST3="FAIL"
fi

# ── Test 4: Clean file should PASS ────────────────────────────────────────────
echo ""
echo "Test 4: Staging clean file (no secrets)..."
git reset HEAD secret.pem 2>/dev/null || true
rm -f secret.pem
echo 'Hello, this is a clean file with no secrets.' > clean.txt
git add clean.txt
if git commit -m "clean commit" 2>&1 | grep -q "No credential leaks"; then
    echo -e "  ${GREEN}PASS${NC} — Clean commit allowed"
    TEST4="PASS"
else
    echo -e "  ${RED}FAIL${NC} — Clean commit was blocked incorrectly"
    TEST4="FAIL"
fi

# ── Test 5: .env file should be BLOCKED by filename ──────────────────────────
echo ""
echo "Test 5: Staging .env file..."
echo 'SAFE_VAR=hello' > .env
git add -f .env
if git commit -m "test env file" 2>&1 | grep -q "BLOCKED"; then
    echo -e "  ${GREEN}PASS${NC} — .env file commit blocked"
    TEST5="PASS"
else
    echo -e "  ${RED}FAIL${NC} — .env file was NOT blocked"
    TEST5="FAIL"
fi

echo ""
echo "=== Results ==="
echo "  Test 1 (Stripe key):    $TEST1"
echo "  Test 2 (AWS key):       $TEST2"
echo "  Test 3 (Private key):   $TEST3"
echo "  Test 4 (Clean file):    $TEST4"
echo "  Test 5 (.env file):     $TEST5"

PASSED=0
for t in "$TEST1" "$TEST2" "$TEST3" "$TEST4" "$TEST5"; do
    [ "$t" = "PASS" ] && ((PASSED++))
done
echo "  $PASSED/5 passed"

[ "$PASSED" -eq 5 ] && exit 0 || exit 1
