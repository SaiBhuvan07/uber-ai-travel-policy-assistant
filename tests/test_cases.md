# AI Travel and Policy Assistant - Test Cases

## 1. Employee Eligibility

| ID | Scenario | Expected Result |
|---|---|---|
| TC01 | Check eligible employee EMP001 | Employee is eligible |
| TC02 | Check ineligible employee EMP002 | Employee is ineligible |
| TC03 | Check unknown employee ID | Employee not found |

## 2. Business Trip Validation

| ID | Scenario | Expected Result |
|---|---|---|
| TC04 | India business trip of INR 1500 | Within standard limit |
| TC05 | India business trip of INR 2500 | Manager approval required |
| TC06 | US business trip of USD 50 | Within standard limit |
| TC07 | US business trip of USD 100 | Manager approval required |
| TC08 | Unapproved business purpose | Trip should not qualify |
| TC09 | Late-night airport trip without justification | Justification required |
| TC10 | Late-night airport trip with justification | Continue policy validation |

## 3. Reimbursement

| ID | Scenario | Expected Result |
|---|---|---|
| TC11 | Eligible employee within country limit | Standard reimbursement calculation |
| TC12 | Ineligible employee requests reimbursement | Reimbursement not eligible |
| TC13 | US employee exceeds USD 75 limit | Excess requires approval |

## 4. RAG and Policy Questions

| ID | Scenario | Expected Result |
|---|---|---|
| TC14 | Ask India travel limit | INR 2000 per trip |
| TC15 | Ask US travel limit | USD 75 per trip |
| TC16 | Ask airport travel policy | Relevant airport policy |
| TC17 | Ask unrelated question | Assistant should avoid inventing policy information |

## 5. Application and Memory

| ID | Scenario | Expected Result |
|---|---|---|
| TC18 | Check /health endpoint | Application reports healthy |
| TC19 | Submit question through /ask | Assistant returns an answer |
| TC20 | Clear conversation using /clear | Conversation history is cleared |
| TC21 | Restart application | Application starts without errors |
