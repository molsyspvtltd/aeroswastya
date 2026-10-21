"""
PDF Processing for Medical Document Extraction
Adapted from Molsys Summarizer for AeroHealth Sentinel
"""
import os
import re
import math
import fitz  # PyMuPDF
from typing import List, Iterable
from dataclasses import dataclass
from collections import Counter


@dataclass
class PageContent:
    """Represents a single page of text extracted from PDF"""
    page_number: int
    text: str


@dataclass
class TextChunk:
    """Represents a chunk of text split from full document"""
    index: int
    text: str


class PDFProcessor:
    """
    Processes PDF medical documents and extracts clean text.

    Features:
    - Extracts text using PyMuPDF
    - Removes headers/footers automatically
    - Normalizes text formatting
    - Chunks text for LLM processing
    """

    def __init__(self, target_tokens: int = 15000):
        """
        Initialize PDF processor.

        Args:
            target_tokens: Target tokens per chunk for LLM (default 15000)
        """
        self.target_tokens = target_tokens
        self.target_words = int(self.target_tokens / 1.3)  # Rough token-to-word ratio
        self.header_footer_threshold = 0.6  # 60% of pages must have line to be header/footer

    def process_pdf(self, filepath: str) -> List[TextChunk]:
        """
        Main entry point: Extract and chunk PDF text.

        Args:
            filepath: Path to PDF file

        Returns:
            List of text chunks ready for LLM processing
        """
        pages = self.extract_pages(filepath)
        cleaned_pages = self.clean_pages(pages)
        if not cleaned_pages:
            return []
        full_text = "\n\n".join(page.text for page in cleaned_pages)
        return self.chunk_text(full_text)

    def extract_pages(self, filepath: str) -> List[PageContent]:
        """Extract text from PDF pages using PyMuPDF."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"PDF file not found: {filepath}")

        try:
            return self._extract_with_pymupdf(filepath)
        except Exception as e:
            raise ValueError(f"Failed to extract PDF text: {str(e)}")

    def _extract_with_pymupdf(self, filepath: str) -> List[PageContent]:
        """Extract text blocks from PDF using PyMuPDF."""
        doc = fitz.open(filepath)
        pages = []

        for index in range(doc.page_count):
            page = doc.load_page(index)
            blocks = page.get_text("blocks", sort=True)
            block_texts = [block[4].strip() for block in blocks if block[4] and block[4].strip()]

            if block_texts:
                pages.append(PageContent(
                    page_number=index + 1,
                    text="\n\n".join(block_texts)
                ))

        if not pages:
            raise ValueError("No text extracted from PDF")

        return pages

    def clean_pages(self, pages: Iterable[PageContent]) -> List[PageContent]:
        """Remove headers, footers, and normalize text."""
        page_list = [
            PageContent(p.page_number, self._normalize_text(p.text))
            for p in pages
        ]

        # Detect repeated lines (likely headers/footers)
        repeated_lines = self._detect_repeated_lines(page_list)

        # Remove repeated lines from each page
        cleaned_pages = []
        for page in page_list:
            lines = [line for line in page.text.splitlines() if line.strip()]
            kept_lines = [
                line for line in lines
                if self._canonical_line(line) not in repeated_lines
            ]
            rebuilt = self._rebuild_text(kept_lines)

            if rebuilt.strip():
                cleaned_pages.append(PageContent(page.page_number, rebuilt.strip()))

        return cleaned_pages

    def _normalize_text(self, text: str) -> str:
        """Normalize whitespace and remove special characters."""
        # Remove soft hyphens and non-breaking spaces
        text = text.replace("­", "").replace(" ", " ")
        text = text.replace(" ", " ").replace(" ", " ")

        # Normalize line breaks
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Join hyphenated words split across lines
        text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

        # Normalize spaces
        text = re.sub(r"[ \t]+", " ", text)

        # Reduce excessive line breaks
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def _detect_repeated_lines(self, pages: List[PageContent]) -> set[str]:
        """Detect headers/footers by finding lines repeated across pages."""
        if len(pages) < 2:
            return set()

        line_counter = Counter()
        threshold = max(2, math.ceil(len(pages) * self.header_footer_threshold))

        for page in pages:
            lines = [line.strip() for line in page.text.splitlines() if line.strip()]
            # Check first 3 and last 3 lines (typical header/footer locations)
            candidate_lines = lines[:3] + lines[-3:]

            for line in candidate_lines:
                canonical = self._canonical_line(line)
                if canonical:
                    line_counter[canonical] += 1

        # Lines appearing in threshold% of pages are considered headers/footers
        return {line for line, count in line_counter.items() if count >= threshold}

    def _canonical_line(self, line: str) -> str:
        """Create canonical form of line for comparison."""
        compact = re.sub(r"\s+", " ", line).strip().lower()
        # Remove page numbers
        compact = re.sub(r"\bpage \d+\b", "", compact)
        # Remove standalone numbers
        compact = re.sub(r"^\d+$", "", compact)
        return compact.strip(" -|")

    def _rebuild_text(self, lines: List[str]) -> str:
        """Rebuild text from lines, intelligently joining paragraphs."""
        paragraphs = []
        current_parts = []

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if current_parts:
                    paragraphs.append(" ".join(current_parts).strip())
                    current_parts = []
                continue

            # Check if line starts a new block (heading, list item, table row)
            if self._starts_new_block(stripped):
                if current_parts:
                    paragraphs.append(" ".join(current_parts).strip())
                    current_parts = []
                paragraphs.append(stripped)
                continue

            # Join with previous line if appropriate
            if current_parts and self._should_join(current_parts[-1], stripped):
                current_parts.append(stripped)
            else:
                if current_parts:
                    paragraphs.append(" ".join(current_parts).strip())
                current_parts = [stripped]

        if current_parts:
            paragraphs.append(" ".join(current_parts).strip())

        return "\n\n".join(
            re.sub(r"\s+", " ", p).strip() for p in paragraphs if p.strip()
        )

    def _starts_new_block(self, line: str) -> bool:
        """Check if line starts a new block (list item, heading, table)."""
        # List items
        if re.match(r"^[-*•]\s+", line) or re.match(r"^\d+[\).\s]", line):
            return True
        # Headings or table rows
        return self._looks_like_heading(line) or self._looks_like_table_row(line)

    def _should_join(self, previous: str, current: str) -> bool:
        """Determine if current line should join previous line."""
        if self._looks_like_table_row(previous) or self._looks_like_table_row(current):
            return False
        if self._looks_like_heading(current):
            return False
        if re.search(r"[:.;!?)]$", previous):
            return False
        return True

    def _looks_like_heading(self, line: str) -> bool:
        """Check if line looks like a heading."""
        words = line.split()
        if not words or len(words) > 14:
            return False

        alpha_words = [w for w in words if any(c.isalpha() for c in w)]
        if not alpha_words:
            return False

        # Most words start with capital or ends with colon
        return (
            sum(w[:1].isupper() for w in alpha_words) / len(alpha_words) > 0.8
        ) or line.endswith(":")

    def _looks_like_table_row(self, line: str) -> bool:
        """Check if line looks like a table row (medical lab results)."""
        # Check for multiple spaces or tabs (standard table formatting)
        parts = re.split(r"\s{2,}|\t", line)
        if len(parts) >= 3:
            return True

        # Medical lab results pattern: "Hemoglobin 14.5 g/dL"
        tokens = line.split()
        if len(tokens) >= 3:
            digit_tokens = sum(any(c.isdigit() for c in t) for t in tokens)
            # At least 2 parts contain numbers (value + unit/range)
            return digit_tokens >= 2

        return False

    def chunk_text(self, text: str) -> List[TextChunk]:
        """
        Split text into chunks suitable for LLM processing.

        Args:
            text: Full cleaned text

        Returns:
            List of text chunks
        """
        # Split by double line breaks (paragraphs)
        blocks = [b.strip() for b in re.split(r'\n\s*\n', text) if b.strip()]

        # Further split large blocks by sentences
        refined_blocks = []
        for block in blocks:
            if len(block.split()) > self.target_words:
                sentences = re.split(r'(?<=[.!?])\s+', block)
                refined_blocks.extend([s.strip() for s in sentences if s.strip()])
            else:
                refined_blocks.append(block)

        # Combine blocks into chunks of target size
        chunks = []
        current_text, current_words, chunk_index = "", 0, 1

        for block in refined_blocks:
            block_words = len(block.split())

            if current_text and (current_words + block_words > self.target_words):
                # Current chunk is full, save it
                chunks.append(TextChunk(index=chunk_index, text=current_text.strip()))
                chunk_index += 1
                current_text, current_words = block, block_words
            else:
                # Add block to current chunk
                current_text = current_text + "\n\n" + block if current_text else block
                current_words += block_words

        # Save final chunk
        if current_text:
            chunks.append(TextChunk(index=chunk_index, text=current_text.strip()))

        return chunks
