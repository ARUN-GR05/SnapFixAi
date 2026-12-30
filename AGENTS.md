# Instructions for coding agents

Read BLUEPRINT.md first. Work on one milestone at a time and stop for review after each.

- Keep one capability per module. Do not add dependencies or features listed under "Cut" without asking.
- Secrets only via backend/config.py. Never hardcode or print keys.
- Tickets are created only by POST /api/tickets after a user action, never by the model.
- user_id always comes from the JWT, never from model output or the request body.
- Tests must pass offline: `cd backend; python -m pytest`. Add a test with every change.
- Do not report accuracy for the urgency model while its data is synthetic.
