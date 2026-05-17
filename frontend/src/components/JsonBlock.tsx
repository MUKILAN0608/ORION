interface Props {
  data: unknown;
  maxHeight?: number;
}

export function JsonBlock({ data, maxHeight = 420 }: Props) {
  return (
    <pre className="json-view" style={{ maxHeight }}>
      {JSON.stringify(data, null, 2)}
    </pre>
  );
}
