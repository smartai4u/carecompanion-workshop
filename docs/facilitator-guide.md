# Facilitator guide

## Audience and length
AI engineers, data engineers and cloud professionals with basic Python. About 4 hours, or a full day with discussion.

## Agenda
| Time | Topic |
|---|---|
| 0:00 | Welcome, scenario, architecture |
| 0:15 | Lab 0: setup |
| 0:45 | Labs 1-2: model call, agent with memory |
| 1:15 | Lab 3: function calling |
| 1:45 | Break |
| 2:00 | Labs 4-5: retrieval (5 is optional) |
| 2:45 | Lab 6: documents |
| 3:10 | Lab 7: multi-agent |
| 3:40 | Labs 8-10: MCP, safety, evaluation |
| 4:30 | Optional Lab 11: a partner's agent over A2A (30 minutes) |
| 5:00 | Cleanup and discussion |

## Lab 12 (Fabric ontology)
Run it as a separate 2-3 hour session. Beforehand: a Fabric administrator enables the tenant settings, a paid F2 or higher capacity is ready, and you have completed the lab once yourself, because it uses preview features.

## One week before
- [ ] Each attendee has a subscription where they can create role assignments.
- [ ] Check model quota in your region. Quota is shared by everyone in one subscription.
- [ ] Run all labs yourself end to end. Azure services and SDKs change.
- [ ] Check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). `gpt-5.4-mini` was listed to retire on 2027-09-21.

## On the day
- Ask attendees to start the deployment (Lab 0) **before** the introduction. Provisioning can take well over 10 minutes.
- Keep one deployed environment of your own as a backup.
- End with everyone running the teardown script.

## Discussion questions
1. Which safety rules belong in code and which in instructions?
2. When is a fixed pipeline better than a coordinator?
3. What would you need before this touched real patient data?

## Sharing one environment
To run a demo-only session, deploy once and give attendees **Foundry User** and **Cognitive Services User** on the Foundry resource. They share agent names and the vector store, so expect new agent versions from each person.
