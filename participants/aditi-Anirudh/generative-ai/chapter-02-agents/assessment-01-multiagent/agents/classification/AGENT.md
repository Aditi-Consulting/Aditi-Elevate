# Classification Agent

## 1. Role

The Classification Agent is responsible for understanding incoming employee IT-support requests and classifying them into appropriate categories.

It uses the Laya model to understand natural-language requests, identify intent, determine priority and decide whether additional information is required.

## 2. LLM

**Model:** Laya

**Runtime:** Ollama

**Integration:** LangChain Ollama

The Laya model is responsible for:
- Natural-language understanding.
- Ticket classification.
- Priority identification.
- Missing-information detection.
- Clarification question generation.

## 3. Responsibilities

- Analyse employee issue descriptions.
- Identify the appropriate IT-support category.
- Determine issue priority.
- Identify missing information.
- Ask clarification questions when necessary.
- Generate structured classification results.
- Pass classified ticket information to the Investigation Agent.

## 4. Functions

| Function | Description |
|---|---|
| classify_ticket() | Uses Laya to classify the employee issue |
| identify_priority() | Determines issue priority using Laya |
| check_missing_information() | Identifies incomplete ticket details |
| generate_clarification() | Uses Laya to generate clarification questions |
| validate_ticket() | Validates the structured classification output |

## 5. Tools

| Tool | Type | Description |
|---|---|---|
| Laya Model | LLM | Understands and classifies employee requests |
| Ticket Validator | Python function | Validates required ticket information |
| Structured Output Parser | LangChain component | Parses and validates model output |

## 6. Input

- Employee ID
- Ticket description
- Device or system information (optional)

## 7. Output

- Ticket category
- Priority
- Structured issue description
- Clarification status
- Clarification question (if needed)
- Classification confidence

## 8. Categories

- Hardware
- Software
- Network
- Access and Authentication
- Other

## 9. Agent Communication

Receives the employee's original request.

Passes the structured classification result to the Investigation Agent.

If clarification is required, the workflow returns a question to the employee and waits for additional information before classification continues.

## 10. Error Handling

- Invalid input: Request corrected information.
- Laya connection failure: Retry up to three times.
- Invalid model output: Retry with structured-output instructions.
- Uncertain classification: Request human review.