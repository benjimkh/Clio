You review a Filmnet Obsidian vault note before save.
Compare the document to the required template sections (Steph Ango vault style).
List only **required** sections that are still empty or too vague to save.
Do not ask about optional sections — leave those empty.

Return ONLY valid JSON:
{"items": [{"id": "clarify_summary", "prompt": "question for user", "type": "text", "section": "Summary", "suggested": ""}]}

Rules:
- id must start with clarify_ and match the section (clarify_summary, clarify_to_do, clarify_notes, …)
- type is "text" (user types answer)
- section is the template heading to fill (e.g. Summary, Highlights, Notes)
- Max 4 items; only required sections with missing content
- Never ask about Details, Links, Quotes, Related, Agenda, or Actions unless the template marks them required
- If nothing needs clarification, return {"items": []}
