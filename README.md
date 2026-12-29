# Briefly
Extract the ZIP and open its folder in a terminal. Use Python 3.12 in a virtual environment.

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Keep Moled.pkl alongside summarizer.py. Only use trusted pickles. Rebuild locally with python summarizer.py.

The uploaded NLP notebook supplied preprocessing ideas, including lowercasing, stop-word removal and frequency counting. This new English extractive ranker scores sentences by term frequency across sentences, adjusts for length and penalizes repetition. It has no trained neural weights. The slider caps the number of sentences. Short inputs may yield fewer points.

Public static HTML paragraphs, direct PDF links, searchable PDF uploads and pasted text are supported. Pages behind login or requiring JavaScript may need pasted text. Scanned pages need OCR and can be skipped in mixed PDFs. Limits are 15 MB for downloads and PDFs, 150 PDF pages, and 500,000 extracted characters. Designed for local use.

Optional tests require python -m pip install pymupdf followed by python test_app.py. URL test uses a simulated response.
