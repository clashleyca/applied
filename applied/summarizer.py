"""Static philosophical quotes."""

import random

QUOTES = [
    '"The only way to do great work is to love what you do." - Steve Jobs',
    '"Success is not final, failure is not fatal: it is the courage to continue that counts." - Winston Churchill',
    '"In the middle of difficulty lies opportunity." - Albert Einstein',
    '"The future belongs to those who believe in the beauty of their dreams." - Eleanor Roosevelt',
    '"It does not matter how slowly you go as long as you do not stop." - Confucius',
    '"The best time to plant a tree was 20 years ago. The second best time is now." - Chinese Proverb',
    '"What we fear doing most is usually what we most need to do." - Tim Ferriss',
    '"The obstacle is the way." - Marcus Aurelius',
    '"We are what we repeatedly do. Excellence, then, is not an act, but a habit." - Aristotle',
    '"He who has a why to live can bear almost any how." - Friedrich Nietzsche',
    '"The unexamined life is not worth living." - Socrates',
    '"Luck is what happens when preparation meets opportunity." - Seneca',
    '"No man is free who is not master of himself." - Epictetus',
    '"The only true wisdom is in knowing you know nothing." - Socrates',
    '"Begin at once to live, and count each separate day as a separate life." - Seneca',
]


def get_philosophical_quote() -> str:
    """Get a random philosophical quote."""
    return random.choice(QUOTES)
