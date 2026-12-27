# Resolution Agent

## 1. Role

The Resolution Agent reviews investigation findings, validates proposed solutions and prepares the final response for the employee.

It is the final automated processing stage.

## 2. Responsibilities

- Review investigation findings.
- Validate proposed solutions.
- Check whether the proposed solution addresses the original issue.
- Prepare understandable employee-facing responses.
- Determine whether human intervention is required.
- Update ticket status.
- Escalate unresolved issues.

## 3. Functions

| Function | Description |
|---|---|
| review_investigation() | Reviews investigation findings |
| validate_solution() | Validates the proposed solution |
| generate_response() | Creates the employee-facing response |
| update_ticket_status() | Updates the ticket status |
| escalate_ticket() | Escalates unresolved tickets |
| finalise_ticket() | Finalises the workflow |

## 4. Tools

| Tool | Description |
|---|---|
| Laya LLM | Reviews findings and generates responses |
| Solution Validator | Checks proposed solutions |
| Ticket Status Updater | Updates ticket status |
| Human Escalation Tool | Forwards unresolved tickets to IT support |

## 5. Input

- Original ticket information
- Investigation summary
- Possible root cause
- Diagnostic results
- Proposed solution
- Resolution confidence

## 6. Output

- Validation result
- Final employee response
- Ticket status
- Escalation decision
- Escalation reason (if applicable)

## 7. Agent Communication

Receives investigation results from the Investigation Agent.

Returns the final response to the employee or escalates the ticket to human IT support.

## 8. Error Handling

- Invalid proposed solution: Reject and escalate.
- Validation failure: Retry up to three times.
- Unresolved issue: Escalate to human support.
- Ticket update failure: Preserve the response and report the update error.