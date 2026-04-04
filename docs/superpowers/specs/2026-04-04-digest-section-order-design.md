# Digest Section Order Design

## Goal

Adjust only the `今日摘要 / Digest` page so its section order and per-section item counts match the editorial priority:

1. `community`
2. `github`
3. `news`
4. `papers`

With section-level display limits:

- `community`: 6 items
- `github`: 4 items
- `news`: 5 items
- `papers`: 3 items

This change must not affect the main feed ordering or section sizing outside the digest view.

## Scope

In scope:

- Reorder digest sections in backend digest response generation
- Limit displayed digest items per section in backend digest response generation
- Preserve each section's original total `count`
- Keep frontend digest page as a pure renderer of backend-provided section order
- Add regression coverage for API order and counts

Out of scope:

- Changing main feed section order
- Changing digest page visual language
- Changing scoring or source ingestion behavior

## Approach

The digest page is already a separate view backed by `digest_service`. The correct place for editorial ordering is the backend response builder, not the frontend.

Implementation details:

- Add a digest-only section configuration in `backend/app/services/digest_service.py`
- Emit sections in the configured order `community -> github -> news -> papers`
- Slice each section's `items` list to the configured display limit
- Keep `count` equal to the full bucket size before slicing so the UI still communicates total volume

Frontend impact:

- No ranking logic in the UI
- `web/components/daily-digest-page.tsx` continues rendering the API order directly

## Data Flow

1. Digest loads stored digest item ids.
2. Items are grouped by section in `digest_service`.
3. Each section bucket retains its full size for `count`.
4. Each section emits only the configured number of items for `items`.
5. Frontend renders returned sections in order.

## Error Handling

- Missing sections are skipped without placeholder cards.
- If a section has fewer items than its configured cap, all available items are returned.
- Unknown sections are ignored for digest ordering because this page is opinionated and limited to the four current editorial lanes.

## Testing

Backend:

- Verify digest section order is `community`, `github`, `news`, `papers`
- Verify `news` returns at most `5` items
- Verify `papers` returns at most `3` items
- Verify `count` remains the unsliced total

Frontend:

- Verify digest page renders sections in backend-provided order
- Verify existing digest rendering tests stay green

