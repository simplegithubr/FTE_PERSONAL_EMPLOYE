#!/bin/bash
# ========================================
# Quick Test Script - Platinum Tier
# ========================================
# Tests all Platinum components locally before cloud deployment

set +e

echo "=========================================="
echo "Platinum Tier - Local Testing"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

VAULT_PATH="AI_Employee_Vault"
PASSED=0
FAILED=0

# Test function
test_component() {
    local name=$1
    local command=$2

    echo -n "Testing $name... "
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}PASS${NC}"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}FAIL${NC}"
        ((FAILED++))
        return 1
    fi
}

echo "1. Checking folder structure..."
test_component "Needs_Action/email" "[ -d $VAULT_PATH/Needs_Action/email ]"
test_component "Needs_Action/social" "[ -d $VAULT_PATH/Needs_Action/social ]"
test_component "Needs_Action/accounting" "[ -d $VAULT_PATH/Needs_Action/accounting ]"
test_component "In_Progress/cloud_agent" "[ -d $VAULT_PATH/In_Progress/cloud_agent ]"
test_component "In_Progress/local_agent" "[ -d $VAULT_PATH/In_Progress/local_agent ]"
test_component "Pending_Approval/email" "[ -d $VAULT_PATH/Pending_Approval/email ]"
test_component "Updates folder" "[ -d $VAULT_PATH/Updates ]"

echo ""
echo "2. Checking code files..."
test_component "cloud_agent.py" "[ -f cloud_agent.py ]"
test_component "local_agent.py" "[ -f local_agent.py ]"
test_component "health_monitor.py" "[ -f health_monitor.py ]"

echo ""
echo "3. Checking environment files..."
test_component ".env.cloud" "[ -f .env.cloud ]"
test_component ".env.local" "[ -f .env.local ]"

echo ""
echo "4. Checking documentation..."
test_component "PLATINUM_ARCHITECTURE.md" "[ -f docs/PLATINUM_ARCHITECTURE.md ]"
test_component "ORACLE_DEPLOYMENT_GUIDE.md" "[ -f docs/ORACLE_DEPLOYMENT_GUIDE.md ]"
test_component "PLATINUM_TESTING_GUIDE.md" "[ -f docs/PLATINUM_TESTING_GUIDE.md ]"
test_component "SECRETS_GUIDE.md" "[ -f docs/SECRETS_GUIDE.md ]"

echo ""
echo "5. Testing Python syntax..."
test_component "cloud_agent.py syntax" "python -m py_compile cloud_agent.py"
test_component "local_agent.py syntax" "python -m py_compile local_agent.py"
test_component "health_monitor.py syntax" "python -m py_compile health_monitor.py"

echo ""
echo "6. Testing imports..."
test_component "cloud_agent imports" "python -c 'import cloud_agent'"
test_component "local_agent imports" "python -c 'import local_agent'"
test_component "health_monitor imports" "python -c 'import health_monitor'"

echo ""
echo "7. Checking security..."
if grep -q "ALLOW_EMAIL_SEND=false" .env.cloud; then
    echo -e "Cloud agent restrictions... ${GREEN}PASS${NC}"
    ((PASSED++))
else
    echo -e "Cloud agent restrictions... ${RED}FAIL${NC}"
    ((FAILED++))
fi

if grep -q "ALLOW_EMAIL_SEND=true" .env.local; then
    echo -e "Local agent permissions... ${GREEN}PASS${NC}"
    ((PASSED++))
else
    echo -e "Local agent permissions... ${RED}FAIL${NC}"
    ((FAILED++))
fi

echo ""
echo "=========================================="
echo "Test Results"
echo "=========================================="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed! Ready for deployment.${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Follow docs/ORACLE_DEPLOYMENT_GUIDE.md"
    echo "2. Create Oracle Cloud account"
    echo "3. Run deploy_to_cloud.sh on VM"
    echo "4. Test with docs/PLATINUM_TESTING_GUIDE.md"
    exit 0
else
    echo -e "${RED}❌ Some tests failed. Fix issues before deployment.${NC}"
    exit 1
fi
