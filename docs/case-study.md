# Case study: AI Employee Onboarding Agent

## Business scenario

A fictional company needs consistent administrative checklists when a new employee joins. The demo coordinates People Operations, IT and managers after an HR review.

## Implementation

Role and work mode are explicit user-selected template inputs. A small local classifier adds a relevant equipment, orientation or training request when sufficiently confident; otherwise the request is queued for manual review. HR approval is required before local assignments. This demo is not a hiring, candidate screening, employee performance, eligibility or access-control decision system. It never reads real identity documents, sends emails, creates accounts or connects to an HRIS.

## Evaluation plan

- Run the positive sample locally, verify the expected result: **Checklist ready**.
- Perform the explicit next action: **Approve onboarding plan**. Verify the stored state becomes **Plan approved (demo)**.
- Exercise the negative case and replay an already-completed action. The API must reject unauthorized or duplicate state changes.
- Review false-positive and false-negative intent classifications before considering a real deployment.

## Measurable outcomes to evaluate in a pilot (not measured here)

Compare time per request, manual correction rate, task completion rate and operator review rate against a human baseline. No real customer outcomes, savings, compliance certifications or production reliability are asserted.

## Production checklist

Add authentication, authorization, encrypted persistence, a retention policy, audit infrastructure, monitoring, input and API rate limits, and a reviewed integration with the actual system of record. Replace the tiny sample model with a validated model and domain evaluation dataset. Do not expose the demo server to the public internet as-is.
