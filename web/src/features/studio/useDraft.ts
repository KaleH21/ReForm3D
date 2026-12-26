import { useQueryClient } from '@tanstack/react-query';
import { useCallback, useEffect, useRef, useState } from 'react';
import {
  ApiError,
  api,
  explain,
  type Project,
  projects,
  type Spec,
} from '../../shared/api/projects';
import type { components } from '../../shared/api/schema';

export function useDraft(initial: Project) {
  const client = useQueryClient();
  const [spec, set] = useState(initial.draft);
  const [busy, saving] = useState(false);
  const [error, fail] = useState<Error>();
  const [version, updateVersion] = useState(initial.draftVersion);
  const [saved, mark] = useState(initial.draft);
  const history = useRef<{ past: Spec[]; future: Spec[] }>({ past: [], future: [] });
  const dirty = spec !== saved;
  const undo = useCallback(
    (redo = false) => {
      const { past, future } = history.current;
      const previous = (redo ? future : past).pop();
      if (previous) {
        (redo ? past : future).push(spec);
        set(previous);
      }
    },
    [spec],
  );
  function change(next: Spec) {
    const { past } = history.current;
    past.push(spec);
    if (past.length > 60) past.shift();
    history.current.future = [];
    set(next);
  }
  useEffect(() => {
    const shortcut = (event: KeyboardEvent) => {
      if (!(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== 'z' || event.isComposing)
        return;
      if (
        event.target instanceof HTMLElement &&
        event.target.closest('input,textarea,select,[contenteditable]')
      )
        return;
      event.preventDefault();
      undo(event.shiftKey);
    };
    window.addEventListener('keydown', shortcut);
    return () => window.removeEventListener('keydown', shortcut);
  }, [undo]);
  useEffect(() => {
    if (!dirty || busy || error) return;
    const timer = window.setTimeout(async () => {
      saving(true);
      try {
        const result = await projects.update(initial.id, { draftVersion: version, spec });
        updateVersion(result.draftVersion);
        mark(spec);
        client.setQueryData(['project', initial.id], result);
        client.invalidateQueries({ queryKey: ['projects'] });
      } catch (e) {
        fail(e instanceof Error ? e : new Error());
      } finally {
        saving(false);
      }
    }, 360);
    return () => clearTimeout(timer);
  }, [busy, dirty, spec, initial.id, client, error, version]);
  useEffect(() => {
    if (!dirty && !busy) return;
    const warn = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = true;
    };
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [busy, dirty]);
  async function branch() {
    try {
      const request: components['schemas']['SaveRevision'] = {
        branch: spec,
        parentId: initial.currentRevisionId,
        draftVersion: version,
        label: 'Bản riêng',
      };
      await api(`/projects/${initial.id}/revisions`, 'POST', request);
      mark(spec);
      window.setTimeout(() => location.reload(), 80);
    } catch (e) {
      fail(e instanceof Error ? e : new Error());
    }
  }
  return {
    spec,
    version,
    change,
    dirty: dirty || busy,
    undo,
    canUndo: !!history.current.past.length,
    canRedo: !!history.current.future.length,
    error: error ? explain(error) : '',
    conflict: error instanceof ApiError && error.code === 'DRAFT_CONFLICT',
    retry: () => fail(undefined),
    branch,
  };
}
