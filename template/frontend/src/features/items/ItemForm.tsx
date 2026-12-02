import { useState } from 'react';

import type { ItemInput } from '../../api/items';

interface ItemFormProps {
  initial?: ItemInput;
  submitLabel: string;
  /** Renvoie true si l'enregistrement a réussi. */
  onSubmit: (input: ItemInput) => Promise<boolean>;
  onCancel?: () => void;
}

export function ItemForm({ initial, submitLabel, onSubmit, onCancel }: ItemFormProps) {
  const [name, setName] = useState(initial?.name ?? '');
  const [description, setDescription] = useState(initial?.description ?? '');
  const [submitting, setSubmitting] = useState(false);

  async function submit() {
    setSubmitting(true);
    const ok = await onSubmit({ name: name.trim(), description: description.trim() || null });
    setSubmitting(false);
    if (ok && !initial) {
      setName('');
      setDescription('');
    }
  }

  return (
    <form
      className="item-form"
      onSubmit={(event) => {
        event.preventDefault();
        void submit();
      }}
    >
      <input
        aria-label="Nom"
        placeholder="Nom"
        value={name}
        maxLength={100}
        required
        onChange={(event) => setName(event.target.value)}
      />
      <input
        aria-label="Description"
        placeholder="Description (optionnelle)"
        value={description}
        maxLength={1000}
        onChange={(event) => setDescription(event.target.value)}
      />
      <button type="submit" disabled={submitting || name.trim() === ''}>
        {submitLabel}
      </button>
      {onCancel && (
        <button type="button" className="secondary" onClick={onCancel}>
          Annuler
        </button>
      )}
    </form>
  );
}
