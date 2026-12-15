"""Kanji example sentences for the Kanji Flashcards app.

Layers:
    domain          pure rules about words, samples and ruby (furigana) markup; no file access
    infrastructure  where the data lives and how it is read and checked on disk
    application     the jobs run on the data: combine, split, export JSON, fill ruby, reports
    authoring       the example builder that writes the samples of each JLPT level
"""
