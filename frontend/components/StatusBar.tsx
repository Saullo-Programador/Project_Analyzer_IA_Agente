"use client";

interface Props {
  ollamaAvailable: boolean | null;
  ollamaModel: string;
}

export default function StatusBar({ ollamaAvailable, ollamaModel }: Props) {
  if (ollamaAvailable === null) return null;

  return (
    <div className="status-pill">
      <span className={`status-dot ${ollamaAvailable ? "ok" : "bad"}`} />
      {ollamaAvailable ? (
        <span>Ollama conectado ({ollamaModel})</span>
      ) : (
        <span>
          Ollama indisponível — rode <code>ollama serve</code>
        </span>
      )}
    </div>
  );
}
