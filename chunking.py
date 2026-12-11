def chunk_pages(pages, tokenizer, doc, size=400, overlap=60):
    """Create focused chunks without crossing PDF page boundaries."""
    chunks = []

    for page, text in pages:
        if not text.strip():
            continue

        encoded = tokenizer(
            text,
            add_special_tokens=False,
            return_offsets_mapping=True
        )

        offsets = encoded["offset_mapping"]

        for start in range(0, len(offsets), size - overlap):
            window = offsets[start:start + size]

            if not window:
                break

            chunk_text = text[window[0][0]:window[-1][1]].strip()

            if chunk_text:
                chunks.append({
                    "doc": doc,
                    "page": page,
                    "text": chunk_text
                })

            if start + size >= len(offsets):
                break

    return chunks
