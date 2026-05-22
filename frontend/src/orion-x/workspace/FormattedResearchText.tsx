import { useMemo } from "react";
import { sanitizeResearchText } from "../../utils/sanitizeReport";

type Block =
  | { type: "h2"; text: string }
  | { type: "h3"; text: string }
  | { type: "p"; text: string }
  | { type: "li"; text: string };

function parseBlocks(raw: string): Block[] {
  const text = sanitizeResearchText(raw);
  if (!text) return [];
  const blocks: Block[] = [];
  for (const chunk of text.split(/\n{2,}/)) {
    const lines = chunk.split(/\n/).map((l) => l.trim()).filter(Boolean);
    for (const line of lines) {
      if (/^#{1,2}\s+/.test(line)) {
        blocks.push({ type: "h2", text: line.replace(/^#+\s+/, "") });
      } else if (/^#{3,4}\s+/.test(line)) {
        blocks.push({ type: "h3", text: line.replace(/^#+\s+/, "") });
      } else if (/^[-*•]\s+/.test(line)) {
        blocks.push({ type: "li", text: line.replace(/^[-*•]\s+/, "") });
      } else if (/^\d+[\).]\s+/.test(line)) {
        blocks.push({ type: "li", text: line.replace(/^\d+[\).]\s+/, "") });
      } else {
        blocks.push({ type: "p", text: line });
      }
    }
  }
  return blocks;
}

type Props = { text: string; className?: string };

export function FormattedResearchText({ text, className = "" }: Props) {
  const blocks = useMemo(() => parseBlocks(text), [text]);
  if (!blocks.length) return null;

  return (
    <article className={`ox-formatted-prose ${className}`.trim()}>
      {blocks.map((b, i) => {
        if (b.type === "h2") return <h3 key={i} className="ox-prose-h2">{b.text}</h3>;
        if (b.type === "h3") return <h4 key={i} className="ox-prose-h3">{b.text}</h4>;
        if (b.type === "li") return <li key={i} className="ox-prose-li">{b.text}</li>;
        return <p key={i} className="ox-prose-p">{b.text}</p>;
      })}
    </article>
  );
}
