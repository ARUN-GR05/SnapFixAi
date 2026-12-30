import { useRef, useState } from "react";

type Props = {
  hasAudio?: boolean;
  onAudio: (b: Blob | null) => void;
};

export default function VoiceRecorder({ hasAudio, onAudio }: Props) {
  const [recording, setRecording] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const recRef = useRef<MediaRecorder | null>(null);

  async function toggle() {
    if (recording) {
      recRef.current?.stop();
      setRecording(false);
      return;
    }

    setError(null);
    if (!navigator.mediaDevices?.getUserMedia) {
      setError("Microphone access is not available in this browser.");
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      const chunks: BlobPart[] = [];
      rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
      rec.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        onAudio(new Blob(chunks, { type: "audio/webm" }));
      };
      recRef.current = rec;
      rec.start();
      setRecording(true);
    } catch {
      setError("Microphone permission was denied.");
    }
  }

  return (
    <div className="flex flex-wrap items-center gap-2">
      <button
        type="button"
        onClick={toggle}
        className={`brex-btn-secondary !py-2 !px-3.5 ${
          recording ? "!border-[#bd0800] !bg-[#fef2f2] !text-[#bd0800]" : ""
        }`}
      >
        <span
          className={`h-2 w-2 rounded-full ${
            recording ? "animate-pulse bg-[#bd0800]" : hasAudio ? "bg-[#047857]" : "bg-[#777e8b]"
          }`}
        />
        <span>{recording ? "Stop recording" : hasAudio ? "Voice clip ready" : "Record voice"}</span>
      </button>

      {hasAudio && !recording && (
        <button
          type="button"
          onClick={() => onAudio(null)}
          className="cursor-pointer rounded-md border-0 bg-transparent px-2 py-1 text-[12px] font-medium tracking-[-0.2px] text-[#60646c] transition-colors hover:text-[#bd0800]"
        >
          Clear
        </button>
      )}

      {error && <span className="text-[12px] text-[#bd0800]">{error}</span>}
    </div>
  );
}
