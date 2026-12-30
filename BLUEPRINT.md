# SnapFix AI: washing machine diagnosis assistant

## Goal
A user describes a fault by text, photo or voice and gets safe troubleshooting steps cited from the manual,
an urgency level, warranty status, likely part price, and can raise a service ticket.

One appliance type only. All codes, serials and prices in the seed data are fictional.

## Constraints
- CPU-only Windows PC. All model calls go to an OpenAI-compatible endpoint configured in `.env`.
- Must run and pass tests with no API key (demo mode).
- Dark AMOLED UI (true black), React + Tailwind.

## Scope
| Keep | Cut (revisit after v1) |
| --- | --- |
| Email + password login, JWT | Technician role, Supabase, PostgreSQL |
| Text, photo, voice input | Live SSE trace (trace returns with the response) |
| FAISS RAG with one query rewrite | Two rewrite retries, chat memory (MemorySaver) |
| ML urgency + keyword safety override | ML cost tier (price comes from the parts table) |
| 3 MCP tools, in-process client | Separate MCP server process |
| Ticket after user confirms | Automatic ticket on Critical |

## Flow
`input_parser → ml_triage → rag_retrieve → grade_documents → (rewrite_query once) → mcp_tools → synthesize`

## API
| Method | Path | Auth |
| --- | --- | --- |
| POST | /api/auth/register, /api/auth/login | no |
| GET | /api/auth/me | yes |
| POST | /api/diagnose (multipart: text, image, audio) | yes |
| POST | /api/manuals/upload (PDF) | yes |
| GET, POST | /api/tickets | yes |

## Milestones (each is done only when its check passes)
1. **Run the starter.** Tests pass, UI logs in and diagnoses in demo mode.
2. **Real models.** Fill `.env`. Check each separately: chat, vision JSON output, transcription, embeddings.
   Done when a photo of an error display returns the right code.
3. **Manual RAG.** Upload one manual. Write 15 questions with the expected page. Done when 12 retrieve it.
4. **Better triage.** Collect or hand-label 200+ complaints; train/test split; report recall on Critical.
5. **UI polish.** Ticket history page, drag and drop, photo preview, step badges.
6. **Hardening.** Admin-only manual upload, login rate limit, friendly errors when a model call fails.

## Known gaps in the starter
- LLM, vision, speech and embedding paths have not been run against a real provider.
- No handling for provider errors (they surface as HTTP 500).
- Any logged-in user can upload a manual.
- Urgency model is trained on a few dozen synthetic sentences; it only demonstrates the pipeline.
- The keyword safety rule is crude (no negation handling, limited words, English only).
- Token is kept in sessionStorage; consider an httpOnly cookie before deployment.
