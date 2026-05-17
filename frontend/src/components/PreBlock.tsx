interface Props {
  text: string;
  maxHeight?: number;
}

export function PreBlock({ text, maxHeight = 480 }: Props) {
  if (!text?.trim()) return <p className="empty-state">None.</p>;
  return <pre className="pre-block" style={{ maxHeight }}>{text}</pre>;
}
