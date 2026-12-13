import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import {
  createSession,
  getSessions,
  persistenceError,
} from "@/services/persistence";

const key = ["writing-sessions"] as const;
const date = new Intl.DateTimeFormat(undefined, {
  dateStyle: "medium",
  timeStyle: "short",
});

export function SessionPanel() {
  const [page, setPage] = useState(1);
  const [title, setTitle] = useState("");
  const client = useQueryClient();
  const sessions = useQuery({
    queryKey: [...key, page],
    queryFn: ({ signal }) => getSessions(page, signal),
    networkMode: "always",
    retry: 1,
  });
  const create = useMutation({
    mutationFn: createSession,
    networkMode: "always",
    onSuccess: async () => {
      setTitle("");
      setPage(1);
      await client.invalidateQueries({ queryKey: key });
    },
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (title.trim()) create.mutate(title.trim());
  }

  return (
    <section
      className="panel persistence-panel"
      aria-labelledby="session-heading"
    >
      <div className="panel-heading">
        <div>
          <h2 id="session-heading">Writing sessions</h2>
          <p>Save a session title for local record keeping.</p>
        </div>
      </div>
      {sessions.isPending && (
        <p className="persistence-notice" role="status">
          Loading sessions…
        </p>
      )}
      {sessions.isError && (
        <div className="persistence-notice">
          <p role="alert">{persistenceError(sessions.error)}</p>
          <Button variant="outline" onClick={() => void sessions.refetch()}>
            Retry
          </Button>
        </div>
      )}
      {sessions.data && !sessions.isError && (
        <>
          <form className="persistence-form" onSubmit={submit}>
            <label>
              Session title
              <input
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                required
                maxLength={160}
              />
            </label>
            <Button disabled={!title.trim() || create.isPending} type="submit">
              Create session
            </Button>
          </form>
          {create.error && (
            <p className="persistence-notice" role="alert">
              {persistenceError(create.error)}
            </p>
          )}
          {sessions.data.results.length === 0 ? (
            <p className="persistence-notice">No writing sessions saved.</p>
          ) : (
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Title</th>
                    <th scope="col">Status</th>
                    <th scope="col">Created</th>
                  </tr>
                </thead>
                <tbody>
                  {sessions.data.results.map((session) => (
                    <tr key={session.public_id}>
                      <th scope="row">{session.title}</th>
                      <td className="session-status">{session.status}</td>
                      <td>
                        <time dateTime={session.created_at}>
                          {date.format(new Date(session.created_at))}
                        </time>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {(sessions.data.previous || sessions.data.next) && (
            <div className="persistence-pagination">
              <Button
                variant="outline"
                disabled={!sessions.data.previous}
                onClick={() => setPage(page - 1)}
              >
                Previous
              </Button>
              <span>Page {page}</span>
              <Button
                variant="outline"
                disabled={!sessions.data.next}
                onClick={() => setPage(page + 1)}
              >
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </section>
  );
}
