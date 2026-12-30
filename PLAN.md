# 14-day plan

Give your agent one block at a time. Every prompt: "Read AGENTS.md and BLUEPRINT.md first. Explain what you changed and how to test it, then stop."
Tick a box only after you have tested it yourself.

| Done | Days | Prompt for the agent | Check |
| --- | --- | --- | --- |
| [ ] | 1–2 | Help me set up the project on Windows using README.md and fix any errors. | Log in and diagnose in demo mode |
| [ ] | 3–4 | Connect my provider using .env. Test chat, vision, transcription and embeddings one at a time. | Text, photo and voice work |
| [ ] | 5–6 | Help me upload my manual and replace the fictional codes and parts in seed.py with ones from it. Delete the old database so it reseeds. | Answers cite the right page |
| [ ] | 7–8 | Train the urgency model from a CSV of complaints I label, with a train/test split. | Recall on Critical is reported |
| [ ] | 9–10 | Polish the UI and show warranty and part details on the result. | Whole flow works in the browser |
| [ ] | 11 | Handle model provider errors clearly and make manual upload admin-only. | A bad API key shows a clear message |
| [ ] | 12 | Fix the problems my tester found. | Tester completes the flow unaided |
| [ ] | 13 | Update README.md with screenshots and help me script a demo. | A fresh setup works from the README |
| [ ] | 14 | Buffer. No new features. | All tests pass |

**Behind schedule?** Drop voice, then step badges, then model retraining (call it a demonstration on synthetic data).
