"use client";

import { useId, useState } from "react";

export function ShowMore({
  text,
  previewChars = 220,
  className,
}: {
  text: string;
  previewChars?: number;
  className?: string;
}) {
  const [open, setOpen] = useState(false);
  const id = useId();
  const needsToggle = text.length > previewChars;
  const preview = needsToggle ? `${text.slice(0, previewChars).replace(/\s+\S*$/, "").trimEnd()}…` : text;

  return (
    <p className={className} id={id}>
      {open || !needsToggle ? text : preview}
      {needsToggle ? (
        <>
          {" "}
          <button
            type="button"
            className="show-more"
            aria-expanded={open}
            aria-controls={id}
            onClick={() => setOpen((value) => !value)}
          >
            {open ? "Show less" : "Show more"}
          </button>
        </>
      ) : null}
    </p>
  );
}
