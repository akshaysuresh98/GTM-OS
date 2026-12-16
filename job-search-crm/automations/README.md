# Automations

The migration installs one database automation: changing an application's stage to `Applied` or `Referral Requested` creates an open follow-up task due five days later. It runs for updates from any client and does not send messages.

An open-task partial unique index makes it safe to repeat the same transition without creating duplicates. Once a task is completed, a later transition into either stage can create another follow-up.

The app's **Today** and **Tasks** views surface these tasks. Review each one and contact the person manually. Do not connect a sender or turn on a job-board webhook without a separate review of the destination, data fields, limits and failure handling.

