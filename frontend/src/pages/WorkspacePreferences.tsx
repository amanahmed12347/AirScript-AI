import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import {
  getPreferences,
  persistenceError,
  savePreferences,
  type WorkspacePreferences,
} from "@/services/persistence";

const key = ["workspace-preferences"] as const;

export function WorkspacePreferencesPanel() {
  const [draft, setDraft] = useState<Partial<WorkspacePreferences>>({});
  const client = useQueryClient();
  const saved = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => getPreferences(signal),
    networkMode: "always",
    retry: 1,
  });
  const update = useMutation({
    mutationFn: savePreferences,
    networkMode: "always",
    onSuccess: (preferences) => {
      client.setQueryData(key, preferences);
      setDraft({});
    },
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    update.mutate(draft);
  }

  return (
    <section
      className="panel persistence-panel"
      aria-labelledby="writing-preferences-heading"
    >
      <div className="panel-heading">
        <div>
          <h2 id="writing-preferences-heading">Writing preferences</h2>
          <p>Saved to this local workspace.</p>
        </div>
      </div>
      {saved.isPending && (
        <p className="persistence-notice" role="status">
          Loading preferences…
        </p>
      )}
      {saved.isError && (
        <div className="persistence-notice">
          <p role="alert">{persistenceError(saved.error)}</p>
          <Button variant="outline" onClick={() => void saved.refetch()}>
            Retry
          </Button>
        </div>
      )}
      {saved.data && !saved.isError && (
        <>
          <form className="persistence-form" onSubmit={submit}>
            <label>
              Preferred hand
              <select
                value={draft.preferred_hand ?? saved.data.preferred_hand}
                disabled={update.isPending}
                onChange={(event) => {
                  const hand = event.target.value;
                  if (hand === "left" || hand === "right") {
                    update.reset();
                    setDraft({ ...draft, preferred_hand: hand });
                  }
                }}
              >
                <option value="right">Right</option>
                <option value="left">Left</option>
              </select>
            </label>
            <label>
              Drawing thickness
              <input
                type="number"
                min={1}
                max={24}
                required
                value={
                  Number.isNaN(draft.drawing_thickness)
                    ? ""
                    : (draft.drawing_thickness ?? saved.data.drawing_thickness)
                }
                disabled={update.isPending}
                onChange={(event) => {
                  update.reset();
                  setDraft({
                    ...draft,
                    drawing_thickness: event.target.valueAsNumber,
                  });
                }}
              />
            </label>
            <Button
              disabled={!Object.keys(draft).length || update.isPending}
              type="submit"
            >
              Save preferences
            </Button>
          </form>
          {update.isSuccess && (
            <p className="persistence-notice" role="status">
              Preferences saved.
            </p>
          )}
          {update.error && (
            <p className="persistence-notice" role="alert">
              {persistenceError(update.error)}
            </p>
          )}
        </>
      )}
    </section>
  );
}
