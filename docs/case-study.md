# Case study: AI WhatsApp Commerce Agent

## Business scenario

A small online retailer receives product questions and purchase intent over chat. The agent can prepare a cart and require explicit confirmation.

## Implementation

The tiny classifier distinguishes browse, buy, stock and status messages. Product and quantity are selected explicitly rather than hallucinated. A fixed synthetic catalog validates stock and prices; order confirmation records the demo order but does not deduct real stock, take payment or send a WhatsApp message. POST /api/runs is the simulated inbound-message endpoint, not a verified Meta webhook.

## Evaluation plan

- Run the positive sample locally, verify the expected result: **Cart ready**.
- Perform the explicit next action: **Confirm simulated order**. Verify the stored state becomes **Order recorded (simulated)**.
- Exercise the negative case and replay an already-completed action. The API must reject unauthorized or duplicate state changes.
- Review false-positive and false-negative intent classifications before considering a real deployment.

## Measurable outcomes to evaluate in a pilot (not measured here)

Compare time per request, manual correction rate, task completion rate and operator review rate against a human baseline. No real customer outcomes, savings, compliance certifications or production reliability are asserted.

## Production checklist

Add authentication, authorization, encrypted persistence, a retention policy, audit infrastructure, monitoring, input and API rate limits, and a reviewed integration with the actual system of record. Replace the tiny sample model with a validated model and domain evaluation dataset. Do not expose the demo server to the public internet as-is.
