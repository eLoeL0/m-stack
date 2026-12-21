-- Past SK tickets like this one. Copy to .claude/tmp/history-<n>.sql, edit the two marked
-- lines, run: .claude/ticket-query.sh /Users/martinhatlas/Projects/eFaktura/.claude/tmp/history-<n>.sql
-- Words: short stems, no endings, with AND without diacritics ('filtr', 'upomien', 'upomienk').
WITH kw(w) AS (VALUES ('filtr'), ('edoklad')),            -- EDIT: 2-5 stems
this_ticket(nr) AS (VALUES (0)),                         -- EDIT: current ticket number
scored AS (
  SELECT t.id, t.ticket_number, t.subject, t.status, t.resolution, t.created_at,
         count(DISTINCT kw.w) AS hits
  FROM support_tickets t
  JOIN support_ticket_messages m ON m.ticket_id = t.id AND m.author_type = 'customer'
  JOIN kw ON t.subject ILIKE '%' || kw.w || '%' OR m.body ILIKE '%' || kw.w || '%'
  WHERE t.ticket_number <> (SELECT nr FROM this_ticket)
  GROUP BY t.id
)
SELECT s.ticket_number AS nr,
       to_char(s.created_at, 'DD.MM.YYYY') AS opened,
       s.status || coalesce('/' || s.resolution, '') AS state,
       s.hits,
       left(s.subject, 70) AS subject,
       to_char(r.created_at, 'DD.MM.YYYY') AS our_reply_on,
       coalesce(u.full_name, u.email, '?') AS by,
       left(regexp_replace(r.body, '\s+', ' ', 'g'), 500) AS our_last_reply
FROM scored s
LEFT JOIN LATERAL (
  SELECT m.body, m.created_at, m.author_user_id
  FROM support_ticket_messages m
  WHERE m.ticket_id = s.id AND m.author_type = 'agent' AND m.visibility = 'public'
  ORDER BY m.created_at DESC
  LIMIT 1
) r ON true
LEFT JOIN users u ON u.id = r.author_user_id
ORDER BY s.hits DESC, s.created_at DESC
LIMIT 12;
