# Automations

Run the checks on a schedule and send the result to a person, never to the ad account.

- **Each morning during a test:** export yesterday's ad results, run `ad_decision.py verdict`, and post the proposals to your team channel. A person makes every change in the ad platform.
- **During a sale:** run `ad_decision.py guard` before each budget step, launch or email. In a shell or CI step, stop the pipeline when it exits 1.
- **Monthly:** run `creator_price.py` on the next round of creator offers before anyone replies to them.

Add each scheduled check to an [agent-teams](../../agent-teams/) job list (kind `read`, output `report`) so the morning report shows when one was missed.
