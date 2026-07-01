# Pitchboard — Project Plan

A platform where students post project/startup ideas, get upvoted/downvoted, comment in threaded discussions, and build a public score/title based on community reception.

**Goal:** learning project. Priority = finish a working full-stack app, practice backend depth (auth, relational modeling, computed scores, recursive comments). Not optimizing for real users.

**Stack:** FastAPI + SQLAlchemy (async) + PostgreSQL + Alembic (migrations) + `fastapi_users` (auth)

---

## 1. Core Entities

- **User** — via `fastapi_users` base + extensions: `username`, `bio`, `avatar_url`, `score` (cached), `created_at`
- **Pitch** — `title`, `description` (markdown), `author_id`, `score` (cached), `created_at`, `is_deleted`
- **Tag** — `name` (predefined list: AI, Web, Mobile, Hardware, Game, Other)
- **PitchTag** — join table (Pitch ↔ Tag, many-to-many)
- **Vote** — `user_id`, `pitch_id`, `value` (+1/-1), unique constraint on (user_id, pitch_id) — one active vote per user per pitch, updatable
- **Comment** — `pitch_id`, `author_id`, `parent_comment_id` (nullable, self-referencing FK), `body`, `created_at`, `is_deleted`
- **Attachment** — `pitch_id`, `file_url`, `file_type` — max 4 per pitch, images only (jpg/png/webp)
- **Report** (minimal) — `target_type` (pitch/comment), `target_id`, `reporter_id`, `reason`

## 2. Functional Requirements

**Auth**
- Sign up / login / logout / password reset (fastapi_users)
- Public profile page: bio, score, title, list of user's pitches

**Pitches**
- CRUD (own pitch only for edit/delete; soft delete)
- Tags (multi-select on create/edit)
- Image attachments (max 4, validated type/size)
- Feed: paginated, sort by Newest / Top (score) / Most Discussed, filter by tag
- Basic search (title/description, `ILIKE` to start)

**Voting**
- Upvote/downvote per pitch, one active vote per user, changeable anytime
- Pitch `score` is denormalized — recalculated on vote write, not computed live on read

**Comments**
- Create / edit / delete (own only)
- Threaded replies via `parent_comment_id` (nullable)
- UI caps visible nesting at ~3 levels even if data allows deeper
- Soft delete: show "[deleted]" if comment has children, hard delete if leaf node

**Scoring & Titles**
- User `score` = aggregate of their pitches' scores (+ optional small weight for comment activity)
- Recalculated on relevant write events (new vote, new pitch), not live per request
- 8–10 title tiers mapped to score thresholds (Newbie → ... → Founder) — set thresholds after seeing real score distributions, don't guess upfront

**Moderation (minimal)**
- Report pitch/comment (stored only, no auto-action)
- `is_admin` flag on User for manual cleanup

**Out of scope for v1:** real-time/websockets, notifications, comment voting, OAuth, full-text search.

## 3. Build Order

1. Project skeleton + Alembic wired up
2. Auth (fastapi_users) — signup/login working end-to-end
3. Pitch CRUD (no tags/images yet) — prove the core loop
4. Voting + score calculation
5. Comments (flat, no nesting)
6. Nested comments (parent_comment_id + depth cap in UI)
7. Tags + filtering
8. Image upload (local disk dev → swappable storage interface)
9. Titles + profile polish
10. (Stretch) notifications table, comment voting

Each step should leave the app in a runnable, demo-able state — don't move to step *n+1* with step *n* half-working.

## 4. Key Design Notes

- **Migrations:** Alembic, `--autogenerate` + manual review every time (autogenerate mishandles renames). Early on, OK to nuke/recreate dev DB instead of preserving data across messy migrations.
- **Scores are cached fields, not live aggregates** — recompute on write (vote, new pitch), not on every page read. Avoids expensive aggregation queries on every feed load.
- **Soft delete everywhere** pitches/comments touch — hard deletes orphan child comments and break vote history.
- **Comment storage:** store `parent_comment_id` only; children are derived via query (`WHERE parent_comment_id = X`). No need to store child lists.

## 5. Stretch Ideas (post-v1, only if core is solid)
- Real-time vote counts (WebSockets)
- Notifications (new comment/reply, title-up)
- Comment voting + "top comments" sort
- Full-text search (Postgres `tsvector`)
- OAuth login