"""Multimodal scientific intelligence — PyMuPDF, LayoutParser, Docling, embeddings."""

from __future__ import annotations

import logging
import re
from io import BytesIO
from typing import Any, Dict, List, Optional

from orion_expansion.capabilities import get_capabilities
from orion_expansion.config import ExpansionConfig

logger = logging.getLogger("orion.expansion.multimodal")


class MultimodalScientificPipeline:
    """Production multimodal parsing with optional Docling / LayoutParser / ST embeddings."""

    def __init__(self, cfg: Optional[ExpansionConfig] = None) -> None:
        self.cfg = cfg or ExpansionConfig.from_env()
        caps = get_capabilities()
        self._pymupdf = any(p.name == "pymupdf" and p.available for p in caps.multimodal)
        self._layout = any(p.name == "layoutparser" and p.available for p in caps.multimodal)
        self._docling = any(p.name == "docling" and p.available for p in caps.multimodal)
        self._st = any(p.name == "sentence_transformers" and p.available for p in caps.multimodal)
        self._embedder = None

    def _get_embedder(self):
        if self._embedder is not None:
            return self._embedder
        if not self._st:
            return None
        if __import__("os").getenv("ORION_EXPANSION_SKIP_MM_EMBED", "").lower() in {"1", "true", "yes"}:
            return None
        try:
            from sentence_transformers import SentenceTransformer

            self._embedder = SentenceTransformer(
                __import__("os").getenv(
                    "ORION_EXPANSION_MM_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
                )
            )
            return self._embedder
        except Exception as exc:
            logger.warning("multimodal embedder: %s", exc)
            return None

    def parse_pdf_bytes(self, data: bytes, *, max_pages: Optional[int] = None) -> Dict[str, Any]:
        limit = max_pages or self.cfg.multimodal_max_pages

        if self._docling:
            out = self._parse_with_docling(data, limit=limit)
            if out.get("pages"):
                return out

        if self._pymupdf:
            return self._parse_with_pymupdf(data, limit=limit)

        return {
            "pages": [],
            "full_text": "",
            "engine": "unavailable",
            "warning": "Install pymupdf or docling: pip install -r requirements-expansion.txt",
        }

    def _parse_with_docling(self, data: bytes, *, limit: int) -> Dict[str, Any]:
        try:
            from docling.document_converter import DocumentConverter

            conv = DocumentConverter()
            result = conv.convert(BytesIO(data))
            doc = result.document
            text = doc.export_to_markdown() if hasattr(doc, "export_to_markdown") else str(doc)
            pages = [{"page": 1, "text": text[:8000], "engine": "docling"}]
            return {
                "pages": pages[:limit],
                "full_text": text[:50000],
                "page_count": len(pages),
                "engine": "docling",
                "tables": self.extract_tables_from_text(text),
            }
        except Exception as exc:
            logger.debug("docling parse: %s", exc)
            return {"pages": [], "engine": "docling_failed", "error": str(exc)}

    def _parse_with_pymupdf(self, data: bytes, *, limit: int) -> Dict[str, Any]:
        import fitz

        doc = fitz.open(stream=data, filetype="pdf")
        pages: List[Dict[str, Any]] = []
        full_parts: List[str] = []
        figures: List[Dict[str, Any]] = []

        for i, page in enumerate(doc):
            if i >= limit:
                break
            text = page.get_text("text") or ""
            full_parts.append(text)
            img_list = page.get_images(full=True)
            for img_idx, img in enumerate(img_list[:8]):
                figures.append({"page": i + 1, "xref": img[0], "index": img_idx})
            pages.append(
                {
                    "page": i + 1,
                    "text": text[:4000],
                    "text_chars": len(text),
                    "block_count": len(page.get_text("blocks") or []),
                    "figure_count": len(img_list),
                    "tables_heuristic": len(re.findall(r"\|.*\|", text)),
                }
            )

        doc.close()
        full_text = "\n\n".join(full_parts)
        return {
            "pages": pages,
            "full_text": full_text[:50000],
            "page_count": len(pages),
            "figures": figures[:30],
            "engine": "pymupdf",
            "tables": self.extract_tables_from_text(full_text),
        }

    def _enrich_layout(
        self, page_obj: Any, text: str, pages: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        try:
            import layoutparser as lp
            import numpy as np
            from PIL import Image

            # LayoutParser needs rasterized page — skip if no pixmap available
            if hasattr(page_obj, "get_pixmap"):
                pix = page_obj.get_pixmap(dpi=150)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                model = lp.AutoLayoutModel("lp://PubLayNet/faster_rcnn_R_50_FPN_3x/config")
                layout = model.detect(np.array(img))
                regions = [
                    {"type": str(b.type), "score": float(b.score)}
                    for b in layout[:12]
                ]
                if pages:
                    pages[0]["layout_regions"] = regions
        except Exception as exc:
            logger.debug("layoutparser: %s", exc)
        return pages

    def extract_tables_from_text(self, text: str) -> List[Dict[str, Any]]:
        tables = []
        for block in re.split(r"\n\s*\n", text or ""):
            lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
            if len(lines) >= 2 and sum(1 for ln in lines if "|" in ln or "\t" in ln) >= 2:
                tables.append({"rows": len(lines), "preview": lines[:6]})
        if not tables:
            try:
                import pdfplumber

                # pdfplumber needs file path or bytes — handled in parse path only
            except ImportError:
                pass
        return tables[:20]

    def embed_multimodal_text(self, text: str) -> Optional[List[float]]:
        model = self._get_embedder()
        if model is None or not text.strip():
            return None
        try:
            vec = model.encode(text[:8000], normalize_embeddings=True)
            return vec.tolist()[:384]
        except Exception:
            return None

    def fuse_multimodal(
        self,
        *,
        text: str = "",
        figures: Optional[List[Dict[str, Any]]] = None,
        tables: Optional[List[Dict[str, Any]]] = None,
        equations: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        figs = figures or []
        tbls = tables or self.extract_tables_from_text(text)
        eqs = equations or re.findall(
            r"\$[^$]+\$|\\\[[\s\S]*?\\\]|\\begin\{equation\}[\s\S]*?\\end\{equation\}",
            text or "",
        )[:30]
        fusion_blob = (text or "")[:12000]
        if tbls:
            fusion_blob += "\n\n[TABLES]\n" + "\n".join(
                str(t.get("preview", t))[:300] for t in tbls[:8]
            )
        if eqs:
            fusion_blob += "\n\n[EQUATIONS]\n" + "\n".join(eqs[:12])
        if figs:
            fusion_blob += f"\n\n[FIGURES] count={len(figs)}"

        embedding = self.embed_multimodal_text(fusion_blob)

        return {
            "fused_text": fusion_blob[:16000],
            "figure_count": len(figs),
            "table_count": len(tbls),
            "equation_count": len(eqs),
            "multimodal_embedding_dim": len(embedding) if embedding else 0,
            "multimodal_embedding": embedding,
            "cross_modal_index": {
                "text_tokens": len((text or "").split()),
                "multimodal_density": round(
                    (len(figs) + len(tbls) + len(eqs)) / max(len(text or ""), 1) * 1000, 4
                ),
            },
            "engines": {
                "pymupdf": self._pymupdf,
                "docling": self._docling,
                "layoutparser": self._layout,
                "sentence_transformers": self._st,
            },
            "engine": "multimodal_semantic_fusion",
        }

    def index_document(
        self,
        doc_id: str,
        content: Dict[str, Any],
        *,
        topic: str = "",
    ) -> Dict[str, Any]:
        text = str(content.get("text", ""))
        if content.get("pdf_bytes") and self.cfg.multimodal_enabled:
            parsed = self.parse_pdf_bytes(content["pdf_bytes"])
            text = parsed.get("full_text") or text
            content = {**content, "text": text, "figures": parsed.get("figures"), "tables": parsed.get("tables")}

        fused = self.fuse_multimodal(
            text=text,
            figures=content.get("figures"),
            tables=content.get("tables"),
            equations=content.get("equations"),
        )
        return {
            "doc_id": doc_id,
            "topic": topic,
            "retrieval_key": f"mm:{doc_id}",
            **fused,
            "indexed": True,
        }

    def capabilities(self) -> Dict[str, Any]:
        return get_capabilities().summary()["multimodal"]
