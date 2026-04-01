#!/bin/bash
# Quick Test Script - Verify Duplicate Prevention

echo "=========================================="
echo "QUICK TEST - Duplicate Prevention"
echo "=========================================="
echo ""

# Create test invoice email
TEST_FILE="AI_Employee_Vault/Needs_Action/TEST_invoice_$(date +%s).md"

cat > "$TEST_FILE" << 'EOF'
---
type: email
from: test@example.com
subject: Invoice Request
created: 2026-03-27T12:00:00
status: needs_action
---

## Email from test@example.com

### Subject
Invoice Request

### Preview
Please send me an invoice for $500 for consulting services.

test@example.com
EOF

echo "✓ Created test file: $TEST_FILE"
echo ""
echo "Now watch the orchestrator logs:"
echo "1. It should process the file ONCE"
echo "2. File should move to Done/"
echo "3. On next cycle (2 min), it should SKIP the file"
echo ""
echo "Expected log output:"
echo "  🔍 Processing: TEST_invoice_*.md"
echo "  📌 Task type: invoice_request"
echo "  ✅ AUTO-APPROVED"
echo "  💰 Creating invoice..."
echo "  ✅ Moved to Done"
echo ""
echo "  [2 minutes later]"
echo "  ⏭️ SKIPPED (already processed): TEST_invoice_*.md"
echo ""
echo "=========================================="
echo "Test file created. Start orchestrator to test."
echo "=========================================="
