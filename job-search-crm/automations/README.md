# Automations

The migrations install these database automations. They run for writes from any client and none of them sends a message.

- **Follow-up task:** creating an application at, or moving it to, `Applied` or `Referral Requested` creates an open follow-up task due five days later, unless the ad says to use the form only. Moving it to `Offer` or `Rejected` closes that task.
- **Stage dates and history:** every stage change sets `stage_entered_at`, records a row in `application_stage_history`, and the first move to `Applied` sets `applied_at`.
- **Draft approval:** changing a draft's text puts it back to `Draft`. Moving to `Applied` marks an approved draft `Sent`. This records what you did; it sends nothing.
- **Last contacted:** logging an `email`, `call` or `interview` in `activity_log` moves the application's `last_contacted_at` forward (never back).

An open-task partial unique index makes it safe to repeat the same transition without creating duplicates. Once a task is completed, a later transition into either stage can create another follow-up.

The app's **Today** and **Tasks** views surface these tasks. Review each one and contact the person manually. Do not connect a sender or turn on a job-board webhook without a separate review of the destination, data fields, limits and failure handling.


On the sheet path, `skills/job-search-crm/scripts/jobcrm.py plan` lists the follow-up tasks the same rules call for, plus a thank-you after each interview. It reads your exported files only and writes nothing back. On the local path `jobsearch.py` applies the same rules when it writes to your folder.
