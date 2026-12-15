from dataclasses import dataclass


@dataclass(frozen=True)
class RubyTagCheckResult:
    """Where a sample sits: the word's JMdict sequence number and the sample's index."""
    kanji_word_seq_number: str
    sample_location: int
