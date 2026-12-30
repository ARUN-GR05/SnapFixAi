import { ChangeEvent, DragEvent, useEffect, useState } from "react";

type Props = {
  file: File | null;
  onFile: (f: File | null) => void;
};

export default function ImageDropzone({ file, onFile }: Props) {
  const [dragging, setDragging] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function pick(e: ChangeEvent<HTMLInputElement>) {
    onFile(e.target.files?.[0] ?? null);
    e.target.value = "";
  }

  function onDrop(e: DragEvent<HTMLLabelElement>) {
    e.preventDefault();
    setDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped && dropped.type.startsWith("image/")) {
      onFile(dropped);
    }
  }

  return (
    <div className="flex flex-wrap items-center gap-2.5">
      <label
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        className={`brex-btn-secondary !py-2 !px-3.5 ${
          dragging ? "!border-[#006ef5] !bg-[#f3f3f7]" : ""
        }`}
      >
        <input type="file" accept="image/*" className="hidden" onChange={pick} />
        {previewUrl ? (
          <img
            src={previewUrl}
            alt="Selected appliance photo preview"
            className="h-5 w-5 rounded object-cover"
          />
        ) : (
          <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true">
            <rect x="2" y="3" width="12" height="10" rx="2" stroke="currentColor" strokeWidth="1.4" />
            <circle cx="5.75" cy="6.5" r="1" fill="currentColor" />
            <path
              d="M3.5 11.5L6.5 8.5L8.75 10.75L10.75 8.75L13.5 11.5"
              stroke="currentColor"
              strokeWidth="1.3"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        )}
        <span className="max-w-[200px] truncate">
          {file ? file.name : "Attach display photo"}
        </span>
      </label>

      {file && (
        <button
          type="button"
          onClick={() => onFile(null)}
          className="cursor-pointer rounded-md border-0 bg-transparent px-2 py-1 text-[12px] font-medium tracking-[-0.2px] text-[#60646c] transition-colors hover:text-[#bd0800]"
        >
          Remove
        </button>
      )}
    </div>
  );
}
